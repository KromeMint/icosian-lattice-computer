// Exact lifted diamond relation collector, standalone reference implementation.
// C++17 + GMP. Sieve is heuristic work selection; all recovered relations are exact.
#include <gmpxx.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <atomic>
#include <thread>
#include <mutex>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include <immintrin.h>
#include <deque>
#include <cassert>
#include <fstream>
#include "parity_live_closure.hpp"
using namespace std;
using U=uint64_t;using I=int64_t;using Z=mpz_class;
using Clock=chrono::steady_clock;
static U mul(U a,U b,U m){if(m<=UINT32_MAX)return a*b%m;return (__uint128_t)a*b%m;}
static U pw(U a,U b,U m){U c=1;for(;b;b>>=1,a=mul(a,a,m))if(b&1)c=mul(c,a,m);return c;}
static U rt(U n,U p){ // prime p, known residue
 if(p==2||!n)return n;
 if(p%4==3)return pw(n,(p+1)/4,p);
 U q=p-1,s=0;while(!(q&1))q>>=1,++s;
 U z=2;while(pw(z,(p-1)/2,p)!=p-1)++z;
 U c=pw(z,q,p),x=pw(n,(q+1)/2,p),t=pw(n,q,p),m=s;
 while(t!=1){U i=1,v=mul(t,t,p);while(v!=1)v=mul(v,v,p),++i;
 U b=pw(c,1ULL<<(m-i-1),p);x=mul(x,b,p);c=mul(b,b,p);t=mul(t,c,p);m=i;}
 return x;
}
// Cofactor arithmetic in a 64-bit modular plane. For odd n<2^63.
struct Mont {
 U n,ni,one;
 explicit Mont(U n):n(n){ni=1;for(int j=0;j<6;++j)ni*=2-n*ni;ni=0-ni;one=U((__uint128_t(1)<<64)%n);}
 U red(__uint128_t t)const{U u=U((t+__uint128_t(U(t)*ni)*n)>>64);return u>=n?u-n:u;}
 U enc(U x)const{return U((__uint128_t(x%n)<<64)%n);}
 U m(U a,U b)const{return red(__uint128_t(a)*b);}
 U add(U a,U b)const{U c=a+b;return c>=n?c-n:c;}
 U power(U a,U e)const{U r=one;for(;e;e>>=1,a=m(a,a))if(e&1)r=m(r,a);return r;}
};
static bool prime(U n){
 if(n<2)return false;for(U p:{2,3,5,7,11,13,17,19,23,29,31,37})if(n%p==0)return n==p;
 if(n>=1ULL<<63)return false;U d=n-1,s=0;while(!(d&1))d>>=1,++s;Mont M(n);
 for(U a:{2ULL,325ULL,9375ULL,28178ULL,450775ULL,9780504ULL,1795265022ULL}){if(a%n==0)continue;U x=M.power(M.enc(a),d);if(x==M.one||x==n-M.one)continue;bool ok=false;for(U i=1;i<s;++i){x=M.m(x,x);if(x==n-M.one){ok=true;break;}}if(!ok)return false;}return true;
}
static U rho(U n){if(!(n&1))return 2;for(U p:{3,5,7,11,13,17,19,23,29,31})if(n%p==0)return p;
 if(n>=1ULL<<63)return 0;Mont M(n);
 for(U c=1;c<=3;++c){U y=M.enc(2+c),r=1,g=1,x=0,ys=0,q=M.one,cc=M.enc(c);auto f=[&](U z){return M.add(M.m(z,z),cc);};
 while(g==1&&r<=8192){x=y;for(U i=0;i<r;++i)y=f(y);for(U k=0;k<r&&g==1;k+=64){ys=y;for(U j=0;j<min(U(64),r-k);++j){y=f(y);q=M.m(q,x>y?x-y:y-x);}g=gcd(q,n);}r*=2;}
 if(g==n){for(U i=0;i<64;++i){ys=f(ys);g=gcd(x>ys?x-ys:ys-x,n);if(g>1)break;}}
 if(g>1&&g<n)return g;
 }return 0;}
static U mod(const Z&x,U p){return mpz_fdiv_ui(x.get_mpz_t(),p);}
static U invmod(U a,U p){I r=p,s=a,x=0,y=1;while(s){I q=r/s,t=r-q*s;r=s;s=t;t=x-q*y;x=y;y=t;}return (x%I(p)+p)%p;}
static Z iz(U n){return Z((unsigned long)n);}
// Native dual rectangle family: indexed seed products and their additive step.
struct Rectangle {Z x,y,z; void lift(){Z a=x-y+z,b=y-2*x,c=x;x=move(a);y=move(b);z=move(c);} Z defect()const{return y*y-4*x*z;}};
struct RectFamily {
 Rectangle origin,step;
 RectFamily(const Z&N,const Z&k,const Z&a,const Z&b):origin{k,2*b-2*k,N-2*b+k},step{0,2*a,-2*a}{}
 void lift(){origin.lift();step.lift();}
 Z constant()const{return origin.defect();}
 Z linear()const{return 2*origin.y*step.y-4*(origin.x*step.z+step.x*origin.z);}
 Z quadratic()const{return step.defect();}
};
#ifndef BUCKET_PRIME
#define BUCKET_PRIME 32768
#endif
#ifndef BUCKET_LOG
#define BUCKET_LOG 9
#endif
static_assert(BUCKET_PRIME>31,"bucket split must follow the small-prime score tile");
static_assert(BUCKET_LOG>=8&&BUCKET_LOG<=20,"fused buckets must contain full 256-position blocks");
struct ScoreEvent {int period,phase;unsigned weight;};
struct CandidateBits {
 vector<U> words;vector<unsigned> base;
 CandidateBits(int n):words((n+63)/64),base((n+63)/64){}
 void add(int j,unsigned i){auto &w=words[j>>6];if(!w)base[j>>6]=i;w|=1ULL<<(j&63);}
 int index(int j)const{U w=words[j>>6],b=1ULL<<(j&63);if(!(w&b))return -1;return base[j>>6]+__builtin_popcountll(w&(b-1));}
};
static uint32_t score_mask(const unsigned short*s,int cut){
 if(cut<=0)return UINT32_MAX;if(cut>65535)return 0;
#if defined(__AVX512BW__)
 auto v=_mm512_loadu_si512((const void*)s);
 return uint32_t(_mm512_cmp_epu16_mask(v,_mm512_set1_epi16(short(cut)),_MM_CMPINT_GE));
#elif defined(__AVX2__)
 uint32_t z=0;
 for(int k=0;k<2;++k){auto a=_mm256_loadu_si256((const __m256i*)(s+16*k));auto b=_mm256_set1_epi16(short(cut));auto v=_mm256_cmpeq_epi16(_mm256_max_epu16(a,b),a);uint32_t mask=_mm256_movemask_epi8(v);for(int i=0;i<16;++i)z|=((mask>>(2*i))&1u)<<(16*k+i);}
 return z;
#else
 uint32_t z=0;for(int k=0;k<32;++k)if(s[k]>=cut)z|=1u<<k;return z;
#endif
}
struct FB {unsigned p,r,l;bool eligible=true;};
struct Rel {Z x;vector<pair<int,int>> e;U a=1,b=1;};
struct Vertex {U key;int parent,edge,dsu,size;};
struct Basis {vector<U> vec,comb;};
// A signed integer enclosure for Q(x)=A*x*x+2*b*x+C in a chart.
// Coefficients are rounded DOWN at a common binary scale. For |x|<=M,
// error in units of 2^shift is at most M*M+M+1; the extra 4096
// conservatively covers binary64 evaluation error at this scale.
struct BlockBound {
 I a,b,c,err,vertex; int shift;
 BlockBound(const Z&A,const Z&B,const Z&C,int M) {
  int mb=64-__builtin_clzll(U(M));
  int bits=max({int(mpz_sizeinbase(A.get_mpz_t(),2))+2*mb,
                int(mpz_sizeinbase(B.get_mpz_t(),2))+mb,
                int(mpz_sizeinbase(C.get_mpz_t(),2))});
  shift=max(0,bits-56);
  auto scaled=[&](const Z&v){Z z;mpz_fdiv_q_2exp(z.get_mpz_t(),v.get_mpz_t(),shift);return I(z.get_si());};
  a=scaled(A);b=scaled(B);c=scaled(C);
  err=I(M)*M+M+1+4096;
  vertex=0;if(a>0){I n=-b,d=2*a;vertex=n/d;if(n<0&&n%d)--vertex;}
 }
 I eval(I x)const{return (a*x+b)*x+c;}
 int lower_log(I lo,I hi)const{
  I l=eval(lo),r=eval(hi),mn=min(l,r),mx=max(l,r);
  if(a>0){if(lo<=vertex&&vertex<=hi)mn=min(mn,eval(vertex));if(lo<=vertex+1&&vertex+1<=hi)mn=min(mn,eval(vertex+1));}
  I lower=max({I(0),mn-err,-mx-err});
  return lower?shift+63-__builtin_clzll(U(lower)):-10000;
 }
};
struct Solver {
 Z N,K;int mult,B,M,nb,LPscale,polymax,doubleLP,method,threads;U L;int tile_period=1;size_t next_batch=0,last_batch=0,used_count=0;vector<unsigned char> used_columns;vector<vector<int>> closed_parity;
 vector<FB> fb;vector<Rel> rel;vector<vector<int>> closed;vector<Basis> basis;
 unordered_map<U,int> vid;vector<Vertex> vertices;
 unordered_multimap<U,int> kernel_seen;unordered_set<string> family_seen;atomic<U> wedge_index{0};
 U accepted=0,duplicates=0,kernel_hits=0,family_duplicates=0,standard_families=0,wedge_families=0,standard_accepted=0,wedge_accepted=0;
 Clock::time_point start=Clock::now();Z found=0;atomic<int> np{0};atomic<bool> stop{false};mutex mesh_lock;double stages[4]={};U candidates=0, smooth=0, single=0, dbl=0, cycles=0, dependencies=0;
 Solver(Z n,int k,int b,int m,int lp,int pp,int dl,int meth,int th):N(n),K(n*k),mult(k),B(b),M(m),LPscale(lp),polymax(pp),doubleLP(dl),method(meth),threads(th),L(U(b)*lp){}
 double seconds(){return chrono::duration<double>(Clock::now()-start).count();}
 bool factor(const Z&d){if(d>1&&d<N&&mpz_divisible_p(N.get_mpz_t(),d.get_mpz_t())){found=d;stop.store(true);return true;}return false;}
 void init(){
  Z d;mpz_gcd_ui(d.get_mpz_t(),N.get_mpz_t(),mult);if(factor(d))return;
  vector<bool> sieve(B+1,true);for(int p=2;p<=B;++p)if(sieve[p]){
   if(I(p)*p<=B)for(int j=p*p;j<=B;j+=p)sieve[j]=false;
   U z=mod(K,p);if(!z){if(factor(iz(p)))return;fb.push_back({unsigned(p),0,unsigned(lround(16*log2(p)))});}
   else if(p==2||pw(z,(p-1)/2,p)==1)fb.push_back({unsigned(p),unsigned(rt(z,p)),unsigned(lround(16*log2(p))),true});
   else if(method==2||method==3)fb.push_back({unsigned(p),0,unsigned(lround(16*log2(p))),false});
  }
  nb=fb.size()+1;used_columns.resize(nb);vertex(1);
  vector<int> periods;for(auto f:fb)if(f.p<=31){for(U v=f.p;v<=8192;v*=f.p){periods.push_back(v);if(f.p>23)break;}}
  sort(periods.begin(),periods.end());for(int v:periods){U l=U(tile_period)/gcd(tile_period,v)*v;if(l<=8192&&l<=U(2*M))tile_period=l;}
  cerr<<"SCORE_TILE "<<tile_period<<"\n";
 }
 int vertex(U p){auto it=vid.find(p);if(it!=vid.end())return it->second;int j=vertices.size();vid[p]=j;vertices.push_back({p,-1,-1,j,1});return j;}
 int root(int v){return vertices[v].dsu==v?v:vertices[v].dsu=root(vertices[v].dsu);}
 // Root the smaller tree at its edge attachment, so path discovery stays exact.
 void reroot(int v,int parent,int edge){while(v>=0){auto &z=vertices[v];int q=z.parent,k=z.edge;z.parent=parent;z.edge=edge;parent=v;edge=k;v=q;}}
 // Fold every signed prime exponent, including residual-prime endpoints,
 // before testing equality of normalized modular roots. 0 is the sign lane.
 vector<pair<U,int>> valuation(const Rel&r){
   vector<pair<U,int>> a;for(auto [i,e]:r.e)a.push_back({i?fb[i-1].p:0,e});
   if(r.a!=1)a.push_back({r.a,1});if(r.b!=1)a.push_back({r.b,1});sort(a.begin(),a.end());
   vector<pair<U,int>> out;for(auto [p,e]:a){if(!out.empty()&&out.back().first==p)out.back().second+=e;else out.push_back({p,e});}return out;
 }
 string kernel(const vector<pair<U,int>>&v){string k;for(auto [p,e]:v)if(e&1)for(int j=0;j<8;++j)k.push_back(char(p>>(8*j)));return k;}
 Z squarepart(const vector<pair<U,int>>&v){Z q=1;for(auto [p,e]:v)if(p&&e>=2){Z a;mpz_ui_pow_ui(a.get_mpz_t(),p,e/2);q=q*a%N;}return q;}
 static U mix(U x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
 U kernel_hash(const Rel&r){U h=0;for(auto [i,e]:r.e)if(e&1)h^=mix(i?fb[i-1].p:0);if(r.a!=1)h^=mix(r.a);if(r.b!=1)h^=mix(r.b);return h;}
 bool add_unique(Rel r,bool wedge){
   ++accepted;if(wedge)++wedge_accepted;else ++standard_accepted;
   U hash=kernel_hash(r);auto hit=kernel_seen.equal_range(hash);
   if(hit.first!=hit.second){auto val=valuation(r);auto k=kernel(val);
     for(auto it=hit.first;it!=hit.second;++it){const auto&prev=rel[it->second];auto oldval=valuation(prev);
       // Hash is only a lookup accelerator; exact parity comparison is mandatory.
       if(kernel(oldval)!=k)continue;++kernel_hits;Z q=squarepart(val),t=squarepart(oldval),g;
       mpz_gcd(g.get_mpz_t(),q.get_mpz_t(),N.get_mpz_t());if(factor(g))return true;bool unitq=g==1;
       mpz_gcd(g.get_mpz_t(),t.get_mpz_t(),N.get_mpz_t());if(factor(g))return true;bool unitt=g==1;
       Z X=r.x*t%N,Y=prev.x*q%N;if((X*X-Y*Y)%N!=0)abort();
       mpz_gcd(g.get_mpz_t(),X.get_mpz_t(),N.get_mpz_t());if(factor(g))return true;bool unitx=g==1;
       mpz_gcd(g.get_mpz_t(),Y.get_mpz_t(),N.get_mpz_t());if(factor(g))return true;bool unity=g==1;
       if(unitq&&unitt&&unitx&&unity&&(X==Y||(X+Y)%N==0)){++duplicates;return false;}
       Z z=X-Y;mpz_gcd(g.get_mpz_t(),z.get_mpz_t(),N.get_mpz_t());if(!factor(g)){z=X+Y;mpz_gcd(g.get_mpz_t(),z.get_mpz_t(),N.get_mpz_t());factor(g);}
       if(found!=0){cout<<"WITNESS "<<X<<" "<<Y<<" "<<found<<" "<<closed.size()<<" "<<dependencies<<"\n";return true;}
       // Nonunit exceptional case: retain the relation and its exact key, then test later hits.
     }
   }
   kernel_seen.emplace(hash,rel.size());return add(move(r));
 }
 bool add(Rel r){
   if(r.a==1&&r.b==1){++smooth;int id=rel.size();rel.push_back(move(r));return closure({id});}
   if(r.a==r.b){++cycles;int id=rel.size();rel.push_back(move(r));return closure({id});}
   if(r.a==1||r.b==1)++single;else ++dbl;
   int u=vertex(r.a),v=vertex(r.b),ru=root(u),rv=root(v);
   int id=rel.size();rel.push_back(move(r));
   if(ru!=rv){if(vertices[ru].size>vertices[rv].size){swap(u,v);swap(ru,rv);}
    reroot(u,v,id);vertices[ru].dsu=rv;vertices[rv].size+=vertices[ru].size;return false;}
   ++cycles;vector<int> row{id};unordered_map<int,int> path;
   for(int w=u;w>=0;w=vertices[w].parent)path[w]=row.size(),row.push_back(vertices[w].edge);
   int w=v;vector<int> tail;while(!path.count(w)){tail.push_back(vertices[w].edge);w=vertices[w].parent;}
   row.resize(path[w]);row.insert(row.end(),tail.begin(),tail.end());return closure(move(row));
 }
 bool dependency(const vector<U>&comb){
   ++dependencies;vector<int> e(nb);unordered_map<U,int> extra;Z X=1,Y=1;
   for(size_t k=0;k<comb.size();++k)for(U c=comb[k];c;c&=c-1){int i=k*64+__builtin_ctzll(c);if(i>=int(closed.size()))abort();
    for(int j:closed[i]){auto&r=rel[j];X=X*r.x%N;for(auto [v,t]:r.e)e[v]+=t;if(r.a!=1)++extra[r.a];if(r.b!=1)++extra[r.b];}}
   for(int i=0;i<nb;++i){if(e[i]&1)abort();if(i&&e[i]){Z b=iz(fb[i-1].p),z;mpz_powm_ui(z.get_mpz_t(),b.get_mpz_t(),e[i]/2,N.get_mpz_t());Y=Y*z%N;}}
   for(auto [p,k]:extra){if(k&1)abort();Z b=iz(p),z;mpz_powm_ui(z.get_mpz_t(),b.get_mpz_t(),k/2,N.get_mpz_t());Y=Y*z%N;}
   if((X*X-Y*Y)%N!=0)abort();
   Z g,z=X-Y;mpz_gcd(g.get_mpz_t(),z.get_mpz_t(),N.get_mpz_t());if(!factor(g)){z=X+Y;mpz_gcd(g.get_mpz_t(),z.get_mpz_t(),N.get_mpz_t());if(!factor(g))return false;}
   cout<<"WITNESS "<<X<<" "<<Y<<" "<<g<<" "<<closed.size()<<" "<<dependencies<<"\n";return true;
 }
 // Exact sparse elimination: a column of degree d forces one pivot
 // selection bit to equal the XOR of the other d-1 bits.
 // A provenance DAG records each replacement. Back-propagation is over GF(2).
 bool solve_batch(){
   auto begin=Clock::now();size_t n0=closed.size();last_batch=n0;
   assert(closed_parity.size()==n0);
   struct Sparse{vector<int> c;int left=-1,right=-1;bool live=true;};
   vector<Sparse> rows;rows.reserve(n0*2);
   vector<unordered_set<int>> inc(nb);
   for(int i=0;i<int(n0);++i){
    auto v=closed_parity[i];
    for(int j:v)inc[j].insert(i);
    rows.push_back({move(v),-1,-1,true});
   }
   const size_t degmax=5;
   deque<int> queue;vector<char> pending(nb);
   auto schedule=[&](int j){size_t d=inc[j].size();if(d>0&&d<=degmax&&!pending[j]){pending[j]=1;queue.push_back(j);}};
   for(int j=0;j<nb;++j)schedule(j);
   auto erase=[&](int id){if(!rows[id].live)abort();rows[id].live=false;for(int j:rows[id].c){if(inc[j].erase(id)!=1)abort();schedule(j);}};
   auto append=[&](int a,int b){
    vector<int> c;c.reserve(rows[a].c.size()+rows[b].c.size());
    set_symmetric_difference(rows[a].c.begin(),rows[a].c.end(),rows[b].c.begin(),rows[b].c.end(),back_inserter(c));
    int id=rows.size();rows.push_back({move(c),a,b,true});
    for(int j:rows[id].c){inc[j].insert(id);schedule(j);}return id;
   };
   size_t eliminated=0,forced=0,merges=0;
   while(!queue.empty()){
    int j=queue.front();queue.pop_front();pending[j]=0;
    size_t d=inc[j].size();if(!d||d>degmax)continue;
    vector<int> which(inc[j].begin(),inc[j].end());sort(which.begin(),which.end());
    int pivot=*min_element(which.begin(),which.end(),[&](int a,int b){return rows[a].c.size()<rows[b].c.size();});
    // Cap fill from degree 3 pivots; degree 1/2 always exact.
    if(d>=3&&(d-2)*rows[pivot].c.size()>48)continue;
    if(d==1){erase(pivot);++forced;++eliminated;continue;}
    for(int id:which)if(id!=pivot){erase(id);append(id,pivot);++merges;}
    erase(pivot);++eliminated;
    if(!inc[j].empty())abort();
   }
   vector<int> cmap(nb,-1),core;int nc=0;
   for(int j=0;j<nb;++j)if(!inc[j].empty())cmap[j]=nc++;
   size_t nnz=0;
   for(int i=0;i<int(rows.size());++i)if(rows[i].live){core.push_back(i);nnz+=rows[i].c.size();}
   cerr<<"SPARSE_CORE "<<n0<<" "<<nb<<" -> "<<core.size()<<" "<<nc<<" nnz "<<nnz<<" forced "<<forced<<" merges "<<merges<<" sparse_s "<<chrono::duration<double>(Clock::now()-begin).count()<<"\n";
   auto recover=[&](const vector<U>&comb){
    vector<unsigned char> parity(rows.size());for(size_t k=0;k<comb.size();++k)for(U c=comb[k];c;c&=c-1){size_t i=k*64+__builtin_ctzll(c);if(i>=core.size())abort();parity[core[i]]^=1;}
    vector<U> orig((n0+63)/64);
    for(size_t i=rows.size();i-->0;)if(parity[i]){
     if(i<n0)orig[i/64]^=1ULL<<(i%64);
     else{int a=rows[i].left,b=rows[i].right;if(a<0||b<0||size_t(a)>=i||size_t(b)>=i)abort();parity[a]^=1;parity[b]^=1;}
    }
    return dependency(orig);
   };
   vector<vector<int>> projected;projected.reserve(core.size());
   for(int id:core){
     vector<int> v;v.reserve(rows[id].c.size());
     for(int col:rows[id].c){int k=cmap[col];if(k<0)abort();v.push_back(k);}
     projected.push_back(move(v));
   }
   if(const char* path=getenv("IAM_CORE_DUMP")){
     ofstream out(path,ios::binary);
     uint32_t dims[2]={uint32_t(projected.size()),uint32_t(nc)};
     out.write(reinterpret_cast<char*>(dims),sizeof dims);
     for(auto &row:projected){
       uint32_t len=row.size();out.write(reinterpret_cast<char*>(&len),sizeof len);
       for(int v:row){uint32_t col=v;out.write(reinterpret_cast<char*>(&col),sizeof col);}
     }
     if(!out)abort();
   }
   if(parity_live::close(projected,nc,recover,true,threads,true)){
     cerr<<"BATCH_TIME "<<chrono::duration<double>(Clock::now()-begin).count()<<"\n";return true;
   }
   cerr<<"BATCH_NO_FACTOR "<<chrono::duration<double>(Clock::now()-begin).count()<<"\n";return false;
 }
 bool closure(vector<int> row){
   vector<int> c;
   for(int j:row)for(auto [v,t]:rel[j].e)if(t&1)c.push_back(v);
   sort(c.begin(),c.end());vector<int> v;
   for(size_t k=0;k<c.size();){size_t l=k+1;while(l<c.size()&&c[l]==c[k])++l;if((l-k)&1){int j=c[k];v.push_back(j);if(!used_columns[j]){used_columns[j]=1;++used_count;}}k=l;}
   closed_parity.push_back(move(v));closed.push_back(move(row));
   // Every row lies in used_count columns. More rows guarantees nonzero kernel.
   if(closed.size()<=used_count||closed.size()<next_batch)return false;
   cerr<<"RANK_TRIGGER "<<closed.size()<<" "<<used_count<<"\n";
   bool found=solve_batch();
   next_batch=closed.size()+max(32,nb/50);
   return found;
 }
 bool collect(const Z&A,const Z&b,U aprime,const vector<int>&af={},const vector<U>&invs={},const Z* familyK=nullptr,const vector<unsigned>* phase1=nullptr,const vector<unsigned>* gaps=nullptr){
   const Z&targetK=familyK?*familyK:K;
   {lock_guard<mutex> guard(mesh_lock);Z rb=A-b;Z canon=min(b,rb);string key=targetK.get_str()+":"+A.get_str()+":"+canon.get_str();
    if(!family_seen.insert(key).second){++family_duplicates;return false;}if(familyK)++wedge_families;else ++standard_families;}
   // (Ax+b)^2-K=A*Q; A=a^2, use x-coordinate normalized by a.
   double elapsed[4]={};auto tm=Clock::now();
   auto lap=[&](int k){auto t=Clock::now();elapsed[k]+=chrono::duration<double>(t-tm).count();tm=t;};
   auto finish=[&](){lock_guard<mutex> guard(mesh_lock);for(int i=0;i<4;++i)stages[i]+=elapsed[i];};
   const int len=2*M;vector<unsigned short> score(len,0);vector<pair<int,int>> roots(fb.size());
   vector<ScoreEvent> ev;bool tiled=false;
   // Root incidence is recorded while scoring, not recomputed after selection.
   // Each packed entry is (factor-base index, position inside a spatial bucket).
   constexpr int bucket_size=1<<BUCKET_LOG,bucket_mask=bucket_size-1;
   const int bins=(len+bucket_size-1)/bucket_size;
   static thread_local vector<vector<uint32_t>> buckets;
   buckets.resize(bins);for(auto &v:buckets)v.clear();
   int split=fb.size();
   if(fb.size()<(1u<<(32-BUCKET_LOG))){
     split=lower_bound(fb.begin(),fb.end(),unsigned(BUCKET_PRIME),[](const FB& f,unsigned p){return f.p<p;})-fb.begin();
   }

#ifdef VERIFY_TILE
   vector<unsigned short> reference(len,0);
#endif
   auto addscore=[&](int p,int j,unsigned weight){
#ifdef VERIFY_TILE
    for(int z=j;z<len;z+=p)reference[z]+=weight;
#endif
    if(!tiled)ev.push_back({p,j,weight});else for(int z=j;z<len;z+=p)score[z]+=weight;
   };
   auto sew=[&](){
    vector<unsigned short> tile(tile_period,0);
    for(auto e:ev)if(tile_period%e.period==0)for(int j=e.phase;j<tile_period;j+=e.period)tile[j]+=e.weight;
    memcpy(score.data(),tile.data(),tile_period*sizeof(unsigned short));
    for(int j=tile_period;j<len;){int n=min(j,len-j);memcpy(score.data()+j,score.data(),n*sizeof(unsigned short));j+=n;}
    tiled=true;
    for(auto e:ev)if(tile_period%e.period!=0)for(int j=e.phase;j<len;j+=e.period)score[j]+=e.weight;
   };
   Z C;
   if(method==4&&!familyK){
     // Compile coefficient from dual geometry, retaining the signed rectangle.
     // Do not enumerate other scale charts: their defect is invariant.
     RectFamily f(N,iz(mult),A,b);Z d=4*A,D=f.constant();C=D/d;
     if(d*C!=D||f.linear()!=d*2*b||f.quadratic()!=d*A)abort();
   }else C=(b*b-targetK)/A;
   if(A*C!=b*b-targetK)abort();Z denom_inv=1,az=iz(aprime);
   if(aprime!=1&&!mpz_invert(denom_inv.get_mpz_t(),az.get_mpz_t(),N.get_mpz_t())){Z g;mpz_gcd(g.get_mpz_t(),az.get_mpz_t(),N.get_mpz_t());lock_guard<mutex> guard(mesh_lock);return factor(g);}
   for(int fi=0;fi<int(fb.size());++fi){auto f=fb[fi];
    U p=f.p,inv=invs.empty()?(mod(A,p)?invmod(mod(A,p),p):0):invs[fi],r1,r2;
    if(p>31&&!tiled)sew();
    if(!familyK&&!f.eligible){roots[fi]={-1,-1};continue;}
    bool all=false;int j1,j2;
    if(phase1&&inv){
      j1=(*phase1)[fi];I z=I(j1)-(*gaps)[fi];j2=z<0?z+p:z;
#ifdef VERIFY_GRAY
      U bm=mod(b,p);
      if(j1!=int((mul((f.r+p-bm)%p,inv,p)+M)%p)||j2!=int((mul((2*p-f.r-bm)%p,inv,p)+M)%p))abort();
#endif
    }else{
      U bm=mod(b,p);
      if(!inv){
        U d=2*bm%p;
        if(d)r1=r2=mul((p-mod(C,p))%p,invmod(d,p),p);
        else if(mod(C,p)){roots[fi]={-1,-1};continue;}
        else{all=true;r1=r2=0;}
      }else{
        U root=f.r;
        if(familyK){U n=mod(targetK,p);if(n&&p!=2&&pw(n,(p-1)/2,p)!=1){roots[fi]={-1,-1};continue;}root=rt(n,p);}
        r1=mul((root+p-bm)%p,inv,p);r2=mul((2*p-root-bm)%p,inv,p);
      }
      j1=(r1+M)%p;j2=(r2+M)%p;
    }
    roots[fi]=all?make_pair(-2,-2):make_pair(j1,j1==j2?-1:j2);
    if(fi>=split){
      assert(tiled);
      auto emit=[&](int j){
        for(int z=j;z<len;z+=p){
          buckets[z>>BUCKET_LOG].push_back((uint32_t(fi)<<BUCKET_LOG)|(z&bucket_mask));
#ifdef VERIFY_TILE
          reference[z]+=f.l;
#endif
        }
      };
      if(all){for(int z=0;z<len;++z){
        buckets[z>>BUCKET_LOG].push_back((uint32_t(fi)<<BUCKET_LOG)|(z&bucket_mask));
#ifdef VERIFY_TILE
        reference[z]+=f.l;
#endif
      }}else{emit(j1);if(j1!=j2)emit(j2);}
    }else if(all)addscore(1,0,f.l);
    else{addscore(p,j1,f.l);if(j1!=j2)addscore(p,j2,f.l);}
    // Exact root lifting for small prime powers, including singular roots.
    if(p<=23){vector<U> rr;if(all){for(U j=0;j<p;++j)rr.push_back(j);}else{rr={U(j1)};if(j2!=j1)rr.push_back(j2);}U pk=p;
     while(pk<=U(len)*2/p){U modl=pk*p,aa=mod(A,modl),bb=mod(2*b,modl),cc=mod(C,modl);vector<U> nxt;
      for(U r:rr)for(U t=0;t<p;++t){U j=r+t*pk,x=(j+modl-M%modl)%modl;if((mul(mul(aa,x,modl),x,modl)+mul(bb,x,modl)+cc)%modl==0){nxt.push_back(j);addscore(modl,j,f.l);}}
      if(nxt.empty()||nxt.size()>64)break;rr=move(nxt);pk=modl;
     }}
   }
   if(!tiled)sew();
   lap(0);double ad=A.get_d(),bd=b.get_d(),cd=C.get_d();double limit=log2(double(L))*(doubleLP?1.85:1.0)+2.3;
   CandidateBits loc(len);vector<int> pos;
#ifdef VERIFY_MASK
   vector<int> direct_loc(len,-1);
#endif
vector<Z> qs;vector<vector<pair<int,int>>> exps;
   BlockBound bound(A,2*b,C,M);
   auto candidate=[&](int j)->bool{
    double x=j-M;double val=abs((ad*x+2*bd)*x+cd);
    U bits;memcpy(&bits,&val,8);
    double logapprox=double(int((bits>>52)&2047)-1023)+double((bits>>44)&255)/256;
    if(val>0&&double(score[j])/16+limit+.10<logapprox)return false;
    Z xz=j-M,xx=A*xz+b,q=(A*xz+2*b)*xz+C;
    if(q==0){Z g;mpz_gcd(g.get_mpz_t(),xx.get_mpz_t(),N.get_mpz_t());{lock_guard<mutex> guard(mesh_lock);if(factor(g))return true;}return false;}
#ifdef VERIFY_MASK
    direct_loc[j]=pos.size();
#endif
    loc.add(j,pos.size());pos.push_back(j);exps.push_back({});if(q<0){q=-q;exps.back().push_back({0,1});}qs.push_back(move(q));return false;
   };
   // Apply a bucket, select candidates, and extract high-prime valuations
   // while its scores and incidences are still hot. Lower-prime extraction
   // may follow: valuations of distinct primes commute exactly.
   auto div=[&](int i,int fi){
     unsigned p=fb[fi].p;
#ifdef VERIFY_ROOT_DIV
     if(!mpz_divisible_ui_p(qs[i].get_mpz_t(),p))abort();
#endif
     int e=1;mpz_divexact_ui(qs[i].get_mpz_t(),qs[i].get_mpz_t(),p);
     while(mpz_divisible_ui_p(qs[i].get_mpz_t(),p)){mpz_divexact_ui(qs[i].get_mpz_t(),qs[i].get_mpz_t(),p);++e;}
     exps[i].push_back({fi+1,e});};
   size_t bucket_start_count=0;
   for(int block=0;block<len;block+=256){
    int k=block>>BUCKET_LOG;
    if((block&bucket_mask)==0){
     bucket_start_count=pos.size();
     for(uint32_t e:buckets[k])score[(k<<BUCKET_LOG)+(e&bucket_mask)]+=fb[e>>BUCKET_LOG].l;
#ifdef VERIFY_TILE
     for(int j=block;j<min(len,block+bucket_size);++j)if(score[j]!=reference[j])abort();
#endif
    }
    const int end=min(len,block+256);
    int cut=max(0,int(floor(16*(bound.lower_log(block-M,end-1-M)-limit-.10))));
    if(!isfinite(ad)||!isfinite(bd)||!isfinite(cd))cut=0;
#ifdef VERIFY_BLOCK
    for(int j=block;j<end;++j)if(score[j]<cut){double x=j-M,val=abs((ad*x+2*bd)*x+cd);U bits;memcpy(&bits,&val,8);double z=double(int((bits>>52)&2047)-1023)+double((bits>>44)&255)/256;if(!(val>0&&double(score[j])/16+limit+.10<z))abort();}
#endif
    int j=block;
    for(;j+32<=end;j+=32){
     uint32_t mask=score_mask(score.data()+j,cut);
#ifdef VERIFY_MASK
     uint32_t direct=0;for(int k=0;k<32;++k)if(score[j+k]>=cut)direct|=1u<<k;if(mask!=direct)abort();
#endif
     while(mask){int k=__builtin_ctz(mask);mask&=mask-1;if(candidate(j+k))return true;}
    }
    for(;j<end;++j)if(score[j]>=cut&&candidate(j))return true;
    if((end==len||(end&bucket_mask)==0)&&pos.size()!=bucket_start_count){
     for(uint32_t e:buckets[k]){
      int x=(k<<BUCKET_LOG)+(e&bucket_mask),i=loc.index(x);
#ifdef VERIFY_MASK
      if(i!=direct_loc[x])abort();
#endif
      if(i>=0)div(i,e>>BUCKET_LOG);
     }
    }
   }
   {lock_guard<mutex> guard(mesh_lock);candidates+=qs.size();}lap(1);
   // Second sieve pass visits only root incidences; exact power division.
   for(int fi=0;fi<split;++fi){auto [r,s]=roots[fi];unsigned p=fb[fi].p;if(r==-1)continue;
    if(r==-2){for(int i=0;i<int(pos.size());++i)div(i,fi);}
    else if(unsigned(len)/p>pos.size()){for(int i=0;i<int(pos.size());++i){int j=unsigned(pos[i])%p;if(j==r||j==s)div(i,fi);}}
    else{auto visit=[&](int j){for(;j<len;j+=p){int i=loc.index(j);
#ifdef VERIFY_MASK
    if(i!=direct_loc[j])abort();
#endif
    if(i>=0)div(i,fi);}};visit(r);if(s>=0)visit(s);}
   }
#ifdef VERIFY_ROOT_DIV
   for(auto &q:qs)for(int fi=split;fi<int(fb.size());++fi)if(mpz_divisible_ui_p(q.get_mpz_t(),fb[fi].p))abort();
#endif
   lap(2);for(int i=0;i<int(qs.size());++i){Z&q=qs[i];U u=1,v=1;
    if(q!=1){if(!q.fits_ulong_p())continue;U z=q.get_ui();if(z<=L){if(!prime(z))continue;u=z;}
      else if(doubleLP&&z<=L*L&&!prime(z)){U d=rho(z);if(!d||d>L||z/d>L||!prime(d)||!prime(z/d))continue;u=d;v=z/d;}else continue;}
    Z x=(A*(pos[i]-M)+b)*denom_inv%N;if(x<0)x+=N;
    // Check every accepted raw relation, independently of sieve scores.
    for(int j:af)exps[i].push_back({j+1,1});Z y=iz(u)*iz(v);for(auto [j,e]:exps[i]){if(!j){if(e&1)y=-y;continue;}Z t;mpz_ui_pow_ui(t.get_mpz_t(),fb[j-1].p,e);y*=t;}
    if((x*x-y)%N!=0)abort();
    bool hit=false;{lock_guard<mutex> guard(mesh_lock);if(!stop.load())hit=add_unique(Rel{move(x),move(exps[i]),u,v},familyK!=nullptr);}
    if(hit||stop.load()){lap(3);finish();return true;}
   }
   lap(3);finish();return false;
 }
 bool wedge_step(){
    U index=wedge_index.fetch_add(1);U r=1,s=2;for(U j=0;j<index%7;++j){U t=r+s;r=s;s=t;}
    U k=index/7;U x0=mul(mod(N,s),invmod(mul(r,r,s),s),s);Z x=iz(x0)+iz(s)*iz(k);if(x==0)return false;
    Z rz=iz(r),sz=iz(s),ss=sz*sz;U ss64=s*s;
    // A mod s^2 = r*x + N/r mod s^2. Different lifts of r mod s give the same residue.
    Z A0=iz((mul(r,mod(x,ss64),ss64)+mul(mod(N,ss64),invmod(r,ss64),ss64))%ss64);
    Z targetK=4*N*x,root;mpz_sqrt(root.get_mpz_t(),targetK.get_mpz_t());Z l=A0-root;mpz_fdiv_q(l.get_mpz_t(),l.get_mpz_t(),ss.get_mpz_t());
    Z b=A0-ss*l;if((b*b-targetK)%ss!=0)abort();
    int num=np.fetch_add(1)+1;if(num>polymax)return true;
    return collect(ss,b,s,{}, {},&targetK);
 }
 void wedge_worker(){while(!stop.load()&&np.load()<polymax){if(wedge_step())return;}}
 void worker(const Z&target,int tid){
   // Smooth A, choose a deterministic bounded family of carrier multipliers
   // and sew the local sign roots into a root modulo A.
   double loga=log(target.get_d());int k=max(2,int(ceil(loga/log(B*.62))));
   k=min(k,10);double mean=exp(loga/k);
   vector<int> pool;for(int i=0;i<int(fb.size());++i)if(fb[i].r && fb[i].p>mean*.45 && fb[i].p<mean*2.2 && fb[i].p>2)pool.push_back(i);
   if(pool.size()<size_t(k+3))return;
   mt19937_64 rng(0x600CE11ULL+0x9e3779b97f4a7c15ULL*tid);int tries=0,standard_tick=0;
   while(!stop.load()&&np.load()<polymax&&tries++<polymax*10){
    vector<int> choices;Z A=1;
    for(int j=0;j<k-1;++j){int f=pool[rng()%pool.size()];if(find(choices.begin(),choices.end(),f)!=choices.end()){--j;continue;}
     choices.push_back(f);A*=fb[f].p;}
    double need=target.get_d()/A.get_d();auto it=lower_bound(pool.begin(),pool.end(),need,[&](int i,double v){return fb[i].p<v;});
    int index=it-pool.begin();index+=int(rng()%9)-4;if(index<0||index>=int(pool.size()))continue;
    int last=pool[index];if(find(choices.begin(),choices.end(),last)!=choices.end())continue;
    choices.push_back(last);A*=fb[last].p;if(A.get_d()<target.get_d()*.65||A.get_d()>target.get_d()*1.6)continue;
    vector<Z> terms;for(int idx:choices){auto f=fb[idx];Z m=A/f.p;U r=mul(f.r,invmod(mod(m,f.p),f.p),f.p);terms.push_back(m*iz(r));}
    vector<U> invs;invs.reserve(fb.size());for(auto f:fb){U a=mod(A,f.p);invs.push_back(a?invmod(a,f.p):0);}
    // Independent sign coordinates, visited exactly once by reflected Gray order.
    // For b_new=b+db-q*A, both local roots shift by -db/A+q modulo p.
    Z b=0;for(auto &term:terms)b+=term;b%=A;if(b<0)b+=A;if(2*b>A)b-=A;
    vector<Z> twice(k-1);for(int j=1;j<k;++j)twice[j-1]=2*terms[j];
    vector<unsigned> phase(fb.size()),gap(fb.size());
    vector<vector<unsigned>> delta(k-1,vector<unsigned>(fb.size()));
    for(int fi=0;fi<int(fb.size());++fi){
     U p=fb[fi].p,inv=invs[fi];if(!inv)continue;
     U bm=mod(b,p);phase[fi]=(mul((fb[fi].r+p-bm)%p,inv,p)+M)%p;
     gap[fi]=mul(2*U(fb[fi].r)%p,inv,p);
     for(int j=0;j<k-1;++j)delta[j][fi]=mul(mod(twice[j],p),inv,p);
    }
    int previous=0;
    for(int index=0;index<(1<<(k-1))&&!stop.load()&&np.load()<polymax;++index){
     if(method==3&&(standard_tick++%8)==0&&!stop.load()&&np.load()<polymax){if(wedge_step())return;}
     int mask=index^(index>>1);
     if(index){
      int bit=__builtin_ctz(unsigned(mask^previous));bool minus=(mask>>bit)&1;
      if(minus)b-=twice[bit];else b+=twice[bit];I q=0;
      while(2*b>A){b-=A;++q;}while(2*b<=-A){b+=A;--q;}
      for(int fi=0;fi<int(fb.size());++fi){
       I p=fb[fi].p;I v=I(phase[fi])+(minus?I(delta[bit][fi]):-I(delta[bit][fi]))+q;
       if(v<0)v+=p;if(v>=p)v-=p;if(v<0)v+=p;if(v>=p)v-=p;
       phase[fi]=unsigned(v);
      }
     }
     previous=mask;
#ifdef VERIFY_GRAY
     Z direct=terms[0];for(int j=1;j<k;++j)if(mask&(1<<(j-1)))direct-=terms[j];else direct+=terms[j];
     direct%=A;if(direct<0)direct+=A;if(2*direct>A)direct-=A;if(direct!=b)abort();
#endif
     int num=np.fetch_add(1)+1;if(num>polymax)return;
     if(collect(A,b,1,choices,invs,nullptr,&phase,&gap))return;
     if(num%100==0){lock_guard<mutex> guard(mesh_lock);cerr<<"PROGRESS "<<num<<" fb "<<nb<<" raw "<<rel.size()<<" closed "<<closed.size()<<" cand "<<candidates<<" s "<<seconds()<<"\n";}
    }
   }
 }
 void run(){
  init();if(found!=0)return;
  if(method==2){vector<thread> ts;for(int i=0;i<threads;++i)ts.emplace_back([&](){wedge_worker();});for(auto&t:ts)t.join();if(found==0&&closed.size()>last_batch)solve_batch();return;}
  Z rootK;mpz_sqrt(rootK.get_mpz_t(),K.get_mpz_t());
  Z target=rootK/M;if(method){vector<thread> ts;for(int i=0;i<threads;++i)ts.emplace_back([&,i](){worker(target,i);});for(auto&t:ts)t.join();if(found==0&&closed.size()>last_batch)solve_batch();return;}
  // For small sizes the lower bound B*2 would make A too large. A is
  // kept outside FB by skipping its prime; Q can still be smooth.
  Z ideal=rootK/M;mpz_sqrt(ideal.get_mpz_t(),ideal.get_mpz_t());target=max(ideal,Z(11));
  for(np=1;np<=polymax;++np){
   mpz_nextprime(target.get_mpz_t(),target.get_mpz_t());if(!target.fits_ulong_p())break;U p=target.get_ui(),n=mod(K,p);
   if(!n){if(factor(target))break;--np;continue;}if(pw(n,(p-1)/2,p)!=1){--np;continue;}
   U r=rt(n,p);Z A=target*target,b=iz(r);Z h=(K-b*b)/target; // exact since r^2=K mod p
   U delta=mul(mod(h,p),pw(2*r%p,p-2,p),p);b+=target*iz(delta);if(2*b>A)b-=A;
   if(collect(A,b,p))break;
   if(np%25==0)cerr<<"PROGRESS "<<np<<" fb "<<nb<<" raw "<<rel.size()<<" closed "<<closed.size()<<" cand "<<candidates<<" s "<<seconds()<<"\n";
  }
  if(found==0&&closed.size()>last_batch)solve_batch();
 }
};
int main(int argc,char**argv){
 if(argc<8||argc>10){cerr<<"usage N multiplier FBbound halfinterval LPscale maxpolys doubleLP\n";return 2;}
 Z N(argv[1]);if(N<9||N%2==0)return 2;int k=atoi(argv[2]),B=atoi(argv[3]),M=atoi(argv[4]),lp=atoi(argv[5]),pp=atoi(argv[6]),dl=atoi(argv[7]);if(k<1||B<10||M<2||M>10000000||lp<1||U(B)*lp>3000000000ULL||pp<1||dl<0||dl>1)return 2;
 int method=argc>=9?atoi(argv[8]):0,threads=argc>=10?atoi(argv[9]):1;if(threads<1||threads>32||method<0||method>4||(!method&&threads!=1))return 2;Solver s(N,k,B,M,lp,pp,dl,method,threads);s.run();
 cerr<<"PROFILE "<<s.stages[0]<<" "<<s.stages[1]<<" "<<s.stages[2]<<" "<<s.stages[3]<<"\n";
 cout<<"RESULT "<<(s.found!=0?"FACTOR":"UNKNOWN")<<" "<<s.found<<" "<<s.seconds()<<" polys "<<min(s.np.load(),pp)<<" fb "<<s.nb<<" raw "<<s.rel.size()<<" smooth "<<s.smooth<<" single "<<s.single<<" double "<<s.dbl<<" cycles "<<s.cycles<<" closed "<<s.closed.size()<<" candidates "<<s.candidates<<" deps "<<s.dependencies<<" accepted "<<s.accepted<<" duplicates "<<s.duplicates<<" kernelhits "<<s.kernel_hits<<" familydups "<<s.family_duplicates<<" stdfamilies "<<s.standard_families<<" wedgefamilies "<<s.wedge_families<<" stdaccepted "<<s.standard_accepted<<" wedgeaccepted "<<s.wedge_accepted<<"\n";
 return 0;
}
