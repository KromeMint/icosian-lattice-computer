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
struct FB {unsigned p,r,l;bool eligible=true;};
struct Rel {Z x;vector<pair<int,int>> e;U a=1,b=1;};
struct Vertex {U key;int parent,edge,dsu,size;};
struct Basis {vector<U> vec,comb;};
struct Solver {
 Z N,K;int mult,B,M,nb,LPscale,polymax,doubleLP,method,threads;U L;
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
  nb=fb.size()+1;basis.resize(nb);vertex(1);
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
 bool closure(vector<int> row){
   int id=closed.size();closed.push_back(move(row));vector<U> vec((nb+63)/64),comb(id/64+1);comb[id/64]=1ULL<<(id%64);
   for(int j:closed.back())for(auto [v,t]:rel[j].e)if(t&1)vec[v/64]^=1ULL<<(v%64);
   // Eliminate large-prime columns first: these are normally sparse.
   // Avoid prematurely filling rows via the densest small-prime columns.
   for(int k=int(vec.size())-1;k>=0;--k)while(vec[k]){int v=k*64+63-__builtin_clzll(vec[k]);auto&b=basis[v];
    if(b.vec.empty()){vec.resize(k+1);b.vec=move(vec);b.comb=move(comb);return false;}
    for(int j=0;j<=k;++j)vec[j]^=b.vec[j];
    for(size_t j=0;j<b.comb.size();++j)comb[j]^=b.comb[j];}
   return dependency(comb);
 }
 bool collect(const Z&A,const Z&b,U aprime,const vector<int>&af={},const vector<U>&invs={},const Z* familyK=nullptr, unsigned ray=1, const Z* center=nullptr, vector<pair<U,U>>* base_roots=nullptr, const vector<pair<U,U>>* ray_roots=nullptr){
   Z scaledK=K*ray*ray; const Z&targetK=familyK?*familyK:scaledK;
   {lock_guard<mutex> guard(mesh_lock);Z rb=A-b;Z canon=min(b,rb);string key=targetK.get_str()+":"+A.get_str()+":"+(ray==1?canon:b).get_str()+":"+to_string(ray);
    if(!family_seen.insert(key).second){++family_duplicates;
      if(base_roots)for(size_t fi=0;fi<fb.size();++fi){U p=fb[fi].p,inv=invs[fi],bm=mod(b,p),r=fb[fi].r;
        if(inv)(*base_roots)[fi]={mul((r+p-bm)%p,inv,p),mul((2*p-r-bm)%p,inv,p)};}
      return false;}if(familyK)++wedge_families;else ++standard_families;}
   // (Ax+b)^2-K=A*Q; A=a^2, use x-coordinate normalized by a.
   double elapsed[4]={};auto tm=Clock::now();
   auto lap=[&](int k){auto t=Clock::now();elapsed[k]+=chrono::duration<double>(t-tm).count();tm=t;};
   auto finish=[&](){lock_guard<mutex> guard(mesh_lock);for(int i=0;i<4;++i)stages[i]+=elapsed[i];};
   const int len=2*M;vector<unsigned short> score(len,0);vector<pair<int,int>> roots(fb.size());
   Z C;
   if(method>=4&&!familyK){
     // Compile coefficient from dual geometry, retaining the signed rectangle.
     // Do not enumerate other scale charts: their defect is invariant.
     RectFamily f(N,iz(mult)*ray*ray,A,b);Z d=4*A,D=f.constant();C=D/d;
     if(d*C!=D||f.linear()!=d*2*b||f.quadratic()!=d*A)abort();
   }else C=(b*b-targetK)/A;
   if(A*C!=b*b-targetK)abort();Z denom_inv=1,az=iz(aprime);
   if(aprime!=1&&!mpz_invert(denom_inv.get_mpz_t(),az.get_mpz_t(),N.get_mpz_t())){Z g;mpz_gcd(g.get_mpz_t(),az.get_mpz_t(),N.get_mpz_t());lock_guard<mutex> guard(mesh_lock);return factor(g);}
   for(int fi=0;fi<int(fb.size());++fi){auto f=fb[fi];
    U p=f.p,inv=invs.empty()?(mod(A,p)?invmod(mod(A,p),p):0):invs[fi],r1,r2;
    if(!familyK&&!f.eligible){roots[fi]={-1,-1};continue;}
    bool all=false;
    if(!inv){
      U bm=mod(b,p),d=2*bm%p;
      if(d)r1=r2=mul((p-mod(C,p))%p,invmod(d,p),p);
      else if(mod(C,p)){roots[fi]={-1,-1};continue;}
      else{all=true;r1=r2=0;}
    }else if(ray_roots){
      r1=(*ray_roots)[fi].first;r2=(*ray_roots)[fi].second;
    }else{
      U bm=mod(b,p),root=U(f.r)*ray%p;
      if(familyK){U n=mod(targetK,p);if(n&&p!=2&&pw(n,(p-1)/2,p)!=1){roots[fi]={-1,-1};continue;}root=rt(n,p);}
      r1=mul((root+p-bm)%p,inv,p);r2=mul((2*p-root-bm)%p,inv,p);
    }
    if(base_roots&&inv)(*base_roots)[fi]={r1,r2};
    int j1=(r1+M)%p,j2=(r2+M)%p;roots[fi]=all?make_pair(-2,-2):make_pair(j1,j1==j2?-1:j2);
    if(all){for(int j=0;j<len;++j)score[j]+=f.l;}
    else{for(int j=j1;j<len;j+=p)score[j]+=f.l;if(j1!=j2)for(int j=j2;j<len;j+=p)score[j]+=f.l;}
    // Exact root lifting for small prime powers, including singular roots.
    if(p<=23){vector<U> rr;if(all){for(U j=0;j<p;++j)rr.push_back(j);}else{rr={U(j1)};if(j2!=j1)rr.push_back(j2);}U pk=p;
     while(pk<=U(len)*2/p){U modl=pk*p,aa=mod(A,modl),bb=mod(2*b,modl),cc=mod(C,modl);vector<U> nxt;
      for(U r:rr)for(U t=0;t<p;++t){U j=r+t*pk,x=(j+modl-M%modl)%modl;if((mul(mul(aa,x,modl),x,modl)+mul(bb,x,modl)+cc)%modl==0){nxt.push_back(j);for(U z=j;z<U(len);z+=modl)score[z]+=f.l;}}
      if(nxt.empty()||nxt.size()>64)break;rr=move(nxt);pk=modl;
     }}
   }
   lap(0);double ad=A.get_d(),bd=b.get_d(),cd=C.get_d();double limit=log2(double(L))*(doubleLP?1.85:1.0)+2.3;
   vector<int> loc(len,-1),pos;vector<Z> qs;vector<vector<pair<int,int>>> exps;
   int center_mod=center?mod(*center,ray):0;
   for(int j=0;j<len;++j){if(ray>1&&gcd(unsigned((j-M)%int(ray)+int(ray)+center_mod),ray)!=1)continue;double x=j-M;double val=abs((ad*x+2*bd)*x+cd);
    U bits;memcpy(&bits,&val,8);
    double logapprox=double(int((bits>>52)&2047)-1023)+double((bits>>44)&255)/256;
    // Conservative upper slack, exact candidate verification below.
    if(val>0&&double(score[j])/16+limit+.10<logapprox)continue;
    Z xz=j-M,xx=A*xz+b,q=(A*xz+2*b)*xz+C;
    if(q==0){Z g;mpz_gcd(g.get_mpz_t(),xx.get_mpz_t(),N.get_mpz_t());{lock_guard<mutex> guard(mesh_lock);if(factor(g))return true;}continue;}
    loc[j]=pos.size();pos.push_back(j);exps.push_back({});if(q<0){q=-q;exps.back().push_back({0,1});}qs.push_back(move(q));
   }
   {lock_guard<mutex> guard(mesh_lock);candidates+=qs.size();}lap(1);
   // Second sieve pass visits only root incidences; exact power division.
   for(int fi=0;fi<int(fb.size());++fi){auto [r,s]=roots[fi];U p=fb[fi].p;if(r==-1)continue;
    auto div=[&](int i){int e=0;while(mpz_divisible_ui_p(qs[i].get_mpz_t(),p)){mpz_divexact_ui(qs[i].get_mpz_t(),qs[i].get_mpz_t(),p);++e;}if(e)exps[i].push_back({fi+1,e});};
    if(r==-2){for(int i=0;i<int(pos.size());++i)div(i);}
    else if(U(len)/p>pos.size()){for(int i=0;i<int(pos.size());++i){int j=unsigned(pos[i])%p;if(j==r||j==s)div(i);}}
    else{auto visit=[&](int j){for(;j<len;j+=p){int i=loc[j];if(i>=0)div(i);}};visit(r);if(s>=0)visit(s);}
   }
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
    for(int mask=0;mask<(1<<(k-1))&&!stop.load()&&np.load()<polymax;++mask){
     if(method==3&&(standard_tick++%8)==0&&!stop.load()&&np.load()<polymax){if(wedge_step())return;}
     Z b=terms[0];for(int j=1;j<k;++j)if(mask&(1<<(j-1)))b-=terms[j];else b+=terms[j];
     b%=A;if(b<0)b+=A;if(2*b>A)b-=A;int num=np.fetch_add(1)+1;if(num>polymax)return;
     if(method==5||method==6){
       // All rays use the same A, CRT seed b, prime base and closure collector.
       // v grows with Fibonacci; the integral strip center is v*m.
       // Mode 6 isolates the translated v=1 window (control).
       Z root;mpz_sqrt(root.get_mpz_t(),K.get_mpz_t());Z m=(root-b)/A;
       vector<pair<U,U>> roots0(fb.size()),roots1(fb.size()),next_roots(fb.size());
       unsigned v0=1,v=1;
       for(unsigned step=0;step<(method==5?4u:1u);++step){
         Z ctr=m*v, bv=(A*m+b)*v;
         if(method==5&&step==0){ctr=0;bv=b;}
         if(step){int nn=np.fetch_add(1)+1;if(nn>polymax)return;}
         if(collect(A,bv,1,choices,invs,nullptr,v,&ctr,step?nullptr:&roots0,step?&roots1:nullptr))return;
         if(method==6||step==3)break;
         if(step==0){
           // Additive Fibonacci root rails: center the two equal v=1 seeds.
           for(size_t fi=0;fi<fb.size();++fi){U p=fb[fi].p,h=mod(m,p);
             auto [r,s]=roots0[fi];roots0[fi]={(r+p-h)%p,(s+p-h)%p};roots1[fi]=roots0[fi];}
         }
         // Subsequent rays use the two previous root pairs; no modular inverse.
         for(size_t fi=0;fi<fb.size();++fi){U p=fb[fi].p;
           U r=roots0[fi].first+roots1[fi].first,s=roots0[fi].second+roots1[fi].second;
           next_roots[fi]={r>=p?r-p:r,s>=p?s-p:s};}
         roots0.swap(roots1);roots1.swap(next_roots);
         unsigned next=v+v0;v0=v;v=next;
       }
     }else if(collect(A,b,1,choices,invs))return;
     if(num%100==0){lock_guard<mutex> guard(mesh_lock);cerr<<"PROGRESS "<<num<<" fb "<<nb<<" raw "<<rel.size()<<" closed "<<closed.size()<<" cand "<<candidates<<" s "<<seconds()<<"\n";}
    }
   }
 }
 void run(){
  init();if(found!=0)return;
  if(method==2){vector<thread> ts;for(int i=0;i<threads;++i)ts.emplace_back([&](){wedge_worker();});for(auto&t:ts)t.join();return;}
  Z rootK;mpz_sqrt(rootK.get_mpz_t(),K.get_mpz_t());
  Z target=rootK/M;if(method){vector<thread> ts;for(int i=0;i<threads;++i)ts.emplace_back([&,i](){worker(target,i);});for(auto&t:ts)t.join();return;}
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
 }
};
int main(int argc,char**argv){
 if(argc<8||argc>10){cerr<<"usage N multiplier FBbound halfinterval LPscale maxpolys doubleLP\n";return 2;}
 Z N(argv[1]);if(N<9||N%2==0)return 2;int k=atoi(argv[2]),B=atoi(argv[3]),M=atoi(argv[4]),lp=atoi(argv[5]),pp=atoi(argv[6]),dl=atoi(argv[7]);if(k<1||B<10||M<2||M>10000000||lp<1||U(B)*lp>3000000000ULL||pp<1||dl<0||dl>1)return 2;
 int method=argc>=9?atoi(argv[8]):0,threads=argc>=10?atoi(argv[9]):1;if(threads<1||threads>32||method<0||method>6||(!method&&threads!=1))return 2;Solver s(N,k,B,M,lp,pp,dl,method,threads);s.run();
 cerr<<"PROFILE "<<s.stages[0]<<" "<<s.stages[1]<<" "<<s.stages[2]<<" "<<s.stages[3]<<"\n";
 cout<<"RESULT "<<(s.found!=0?"FACTOR":"UNKNOWN")<<" "<<s.found<<" "<<s.seconds()<<" polys "<<min(s.np.load(),pp)<<" fb "<<s.nb<<" raw "<<s.rel.size()<<" smooth "<<s.smooth<<" single "<<s.single<<" double "<<s.dbl<<" cycles "<<s.cycles<<" closed "<<s.closed.size()<<" candidates "<<s.candidates<<" deps "<<s.dependencies<<" accepted "<<s.accepted<<" duplicates "<<s.duplicates<<" kernelhits "<<s.kernel_hits<<" familydups "<<s.family_duplicates<<" stdfamilies "<<s.standard_families<<" wedgefamilies "<<s.wedge_families<<" stdaccepted "<<s.standard_accepted<<" wedgeaccepted "<<s.wedge_accepted<<"\n";
 return 0;
}
