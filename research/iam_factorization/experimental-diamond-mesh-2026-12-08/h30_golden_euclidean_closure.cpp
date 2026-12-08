// Composite-ring x-only closure; four sign-paired h30 arms; N-only.
// GNU MP exact modular arithmetic. No factor, point order, or target tick input.
#include <gmpxx.h>
#include <array>
#include <vector>
#include <iostream>
#include <random>
#include <numeric>
#include <chrono>
#include <cassert>
#include <string>
#include <set>
using Z=mpz_class;using U=uint64_t;
#ifndef CLOCK_PERIOD
#define CLOCK_PERIOD 30
#endif
static constexpr U D=CLOCK_PERIOD;
static_assert(D==30||D==210||D==2310||D==30030);
#ifndef POWER_LIFT
#define POWER_LIFT 1
#endif
static_assert(POWER_LIFT==1||POWER_LIFT==2);
#ifndef LIFT_SHIFT
#define LIFT_SHIFT 0
#endif
static_assert(LIFT_SHIFT==0||LIFT_SHIFT==1);
static U lift(U k){return POWER_LIFT==1?k:k*k+LIFT_SHIFT;}
struct E{Z a,b;}; struct P{E x,z;};
struct Ring{
 Z n;bool golden; U muls=0;
 Z mod(const Z&x){Z y;mpz_mod(y.get_mpz_t(),x.get_mpz_t(),n.get_mpz_t());return y;}
 E el(long a,long b=0){return {mod(Z(a)),golden?mod(Z(b)):Z(0)};}
 E add(const E&x,const E&y){return {mod(x.a+y.a),golden?mod(x.b+y.b):Z(0)};}
 E sub(const E&x,const E&y){return {mod(x.a-y.a),golden?mod(x.b-y.b):Z(0)};}
 E mul(const E&x,const E&y){++muls;if(!golden)return {mod(x.a*y.a),0};Z a=x.a*y.a,b=x.b*y.b;return {mod(a+b),mod((x.a+x.b)*(y.a+y.b)-a)};}
 E sq(const E&x){++muls;if(!golden)return {mod(x.a*x.a),0};Z a=x.a*x.a,b=x.b*x.b;return {mod(a+b),mod(x.b*(2*x.a+x.b))};}
 E inv(const E&x){Z d=norm(x),k;assert(mpz_invert(k.get_mpz_t(),d.get_mpz_t(),n.get_mpz_t()));return golden?E{mod(k*(x.a+x.b)),mod(-k*x.b)}:E{k,0};}
 bool equal(const E&x,const E&y){return x.a==y.a&&x.b==y.b;}
 E cube(const E&x){return mul(sq(x),x);}
 Z norm(const E&x){return golden?mod(x.a*x.a+x.a*x.b-x.b*x.b):x.a;}
 Z gcd(const Z&v){Z x;mpz_gcd(x.get_mpz_t(),v.get_mpz_t(),n.get_mpz_t());return x;}
 Z factor(const E&x){Z d=gcd(norm(x));if(d==n&&golden){Z a=gcd(x.a);if(a>1&&a<n)return a;Z b=gcd(x.b);if(b>1&&b<n)return b;}return d;}
};
struct Curve{
 Ring&r;E A,C;P seed;bool normalized=false;U dops=0,aops=0,chains=0,fallback=0;
 P dbl(const P&p){++dops;auto a=r.sq(r.add(p.x,p.z)),b=r.sq(r.sub(p.x,p.z)),e=r.sub(a,b);if(normalized)return {r.mul(a,b),r.mul(e,r.add(b,r.mul(A,e)))};return {r.mul(C,r.mul(a,b)),r.mul(e,r.add(r.mul(C,b),r.mul(A,e)))};}
 P add(const P&p,const P&q,const P&diff){++aops;auto a=r.mul(r.sub(p.x,p.z),r.add(q.x,q.z)),b=r.mul(r.add(p.x,p.z),r.sub(q.x,q.z));return {r.mul(diff.z,r.sq(r.add(a,b))),r.mul(diff.x,r.sq(r.sub(a,b)))};}
 P binary(U k,const P&p){if(!k)return {r.el(1),r.el(0)};if(k==1)return p;P a=p,b=dbl(p);for(int i=62-__builtin_clzll(k);i>=0;--i){if(i==0)return k&1?add(a,b,p):dbl(a);if(k>>i&1){a=add(a,b,p);b=dbl(b);}else{b=add(a,b,p);a=dbl(a);}}return a;}
 // Differential Euclidean chain: d*A+e*B=k*P, C=A-B, up to x sign.
 // Start from the neighbouring 2P,P with r0 approximately k/phi.
 static std::pair<U,U> golden_split(U k){U r0=(k*1134903170ULL+918155951ULL)/1836311903ULL;return {k-r0,2*r0-k};}
 static U chaincost(U d,U e){U cost=1;while(d!=e){if(cost>128)return cost;if(d<e)std::swap(d,e);if(d>4*e&&!(d&1)){d/=2;cost+=2;}else if(d>4*e&&(d&1)&&(e&1)){d=(d-e)/2;cost+=2;}else{d-=e;++cost;}}return cost+1+2*(63-__builtin_clzll(d));}
 P times(U k,const P&p){if(k<5||k>50000000)return binary(k,p);auto [d,e]=golden_split(k);if(!d||!e||chaincost(d,e)>=U(2*(63-__builtin_clzll(k))-1)){++fallback;return binary(k,p);}
 #ifdef BINARY_ONLY
 ++fallback;return binary(k,p);
 #else
 ++chains;P a=dbl(p),b=p,c=p;
 while(d!=e){if(d<e){std::swap(d,e);std::swap(a,b);}
  if(d>4*e&&!(d&1)){P z=add(a,c,b);a=dbl(a);c=z;d/=2;}
  else if(d>4*e&&(d&1)&&(e&1)){P z=add(a,b,c);a=dbl(a);b=z;d=(d-e)/2;}
  else{P z=add(a,b,c);c=b;b=z;d-=e;}
 }
 P z=add(a,b,c);return binary(d,z);
 #endif
 }
};
struct Witness{E d;U m,j,pl,pr;};
static std::vector<bool> sieve(U b){std::vector<bool> p(b+1,true);p[0]=p[1]=false;for(U i=2;i*i<=b;++i)if(p[i])for(U j=i*i;j<=b;j+=i)p[j]=false;return p;}
int main(int argc,char**argv){if(argc!=7)return 2;Z N(argv[1]);U B1=std::stoull(argv[2]),B2=std::stoull(argv[3]),nc=std::stoull(argv[4]),key=std::stoull(argv[5]);std::string mode=argv[6];assert(N>5&&N%2==1&&B1>=30&&B1>=D/2&&B2>=B1&&B2<=50000000&&nc>0);assert(mode=="rational"||mode=="golden"||mode=="mixed"||mode=="fib-rational"||mode=="fib-golden"||mode=="fib-mixed");bool fib=mode.rfind("fib-",0)==0;std::string lane=fib?mode.substr(4):mode;auto primes=sieve(B2);std::mt19937_64 rng(key);auto start=std::chrono::steady_clock::now();
 // Native family: independent seeds every 10 curves, exact Fibonacci propagation
 // in the composite residue algebra. Rational lane is the trace, not the norm.
 std::set<std::pair<Z,Z>> canonical;U skipped=0;
 Z fa=0,fb=0;for(U id=0;id<nc;++id){bool golden=lane=="golden"||(lane=="mixed"&&(id&1));Ring r{N,golden};Z ua=6+rng()%1000000000,ub=1+rng()%1000000000;if(fib){if(id%10==0){fa=ua;fb=ub;}else{Z t=fa+fb;fa=fb;fb=t;}ua=golden?fa:2*fa+fb;ub=golden?fb:Z(0);}E sig={r.mod(ua),golden?r.mod(ub):Z(0)},u=r.sub(r.sq(sig),r.el(5)),v=r.mul(r.el(4),sig),u3=r.cube(u),v3=r.cube(v);E A=r.mul(r.cube(r.sub(v,u)),r.add(r.mul(r.el(3),u),v)),C=r.mul(r.el(16),r.mul(u3,v));Curve e{r,A,C,{u3,v3}};U cnt=0,rows=0,arms=0,checks=0;
 auto report=[&](const char*stage,const Witness&w,const Z&d){double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();std::cout<<"FACTOR "<<d<<" D "<<D<<" power "<<POWER_LIFT<<" shift "<<LIFT_SHIFT<<" stage "<<stage<<" curve "<<id<<" golden "<<golden<<" sigma_a "<<ua<<" sigma_b "<<(golden?ub:Z(0))<<" m "<<w.m<<" j "<<w.j<<" pl "<<w.pl<<" pr "<<w.pr<<" a "<<w.d.a<<" b "<<w.d.b<<" norm "<<r.norm(w.d)<<" s1 "<<cnt<<" rows "<<rows<<" arms "<<arms<<" checks "<<checks<<" muls "<<r.muls<<" doubles "<<e.dops<<" adds "<<e.aops<<" chains "<<e.chains<<" fallback "<<e.fallback<<" sec "<<sec<<std::endl;};
 auto inspect=[&](const char*stage,const Witness&w){++checks;Z d=r.factor(w.d);if(d>1&&d<N){report(stage,w,d);return 1;}return d==N?-1:0;};
 bool bad=false;
 // A/C=(A_mont+2)/4. Check discriminant and initial x and curve fiber.
 E Am=r.sub(r.mul(r.el(4),A),r.mul(r.el(2),C));
 E fiber=r.mul(u3,r.add(r.mul(C,r.sq(u3)),r.add(r.mul(Am,r.mul(u3,v3)),r.mul(C,r.sq(v3)))));
 for(E t:{C,A,r.sub(A,C),u,v,fiber}){int z=inspect("setup",{t,0,0,0,0});if(z==1)return 0;if(z<0){bad=true;break;}}
 if(bad)continue;
 #ifdef DEDUP_CURVES
 // Only proven whole-modulus equivalence is removed. No factor data.
 E t=r.mul(u,r.inv(v));E nt=r.sub(r.el(0),t);auto key=std::min(std::make_pair(t.a,t.b),std::make_pair(nt.a,nt.b));
 if(golden){E ct{r.mod(t.a+t.b),r.mod(-t.b)};E nct=r.sub(r.el(0),ct);key=std::min(key,std::min(std::make_pair(ct.a,ct.b),std::make_pair(nct.a,nct.b)));}
 if(!canonical.insert(key).second){++skipped;std::cerr<<"CURVE_SKIP "<<id<<" duplicate "<<skipped<<std::endl;continue;}
 #endif
 e.A=r.mul(A,r.inv(C));e.C=r.el(1);e.normalized=true;
 #ifdef CHECK_CHAIN
 for(U k=1;k<=1000;++k){P aa=e.times(k,e.seed),bb=e.binary(k,e.seed);auto dd=r.sub(r.mul(aa.x,bb.z),r.mul(bb.x,aa.z));assert(dd.a==0&&dd.b==0);}
 e.dops=e.aops=e.chains=e.fallback=0;
 #endif
 P q=e.seed;
 for(U p=2;p<=B1;++p)if(primes[p]){U k=p;while(k<=B1/p)k*=p;q=e.times(k,q);++cnt;int z=inspect("stage1",{q.z,k,0,p,0});if(z==1)return 0;if(z<0){bad=true;break;}}
 if(bad)continue;
 #ifdef POSTHOC_PROBE
 std::cout<<"PROBE sigma_a "<<ua<<" sigma_b "<<(golden?ub:Z(0))<<" X "<<q.x.a<<" Z "<<q.z.a<<" Xb "<<q.x.b<<" Zb "<<q.z.b<<std::endl;return 0;
 #endif
 std::vector<U> js;for(U j=1;j<D/2;++j)if(std::gcd(j,D)==1)js.push_back(j);std::vector<P> babies;for(U j:js)babies.push_back(e.times(lift(j),q));P step=e.times(D,q);int z=inspect("step",{step.z,D,0,0,0});if(z==1)return 0;if(z<0)continue;
 U first=(B1+D/2)/D,last=(B2+D/2)/D;assert(first>=1);P prev,cur; if(POWER_LIFT==1){prev=e.times(first-1,step);cur=e.times(first,step);}else cur=e.times(lift(first*D),q);std::vector<Witness> batch;batch.reserve(128);E acc=r.el(1);
 auto flush=[&](){if(batch.empty())return false;++checks;Z g=r.factor(acc);if(g>1)for(const auto&w:batch)if(inspect("stage2",w)==1)return true;batch.clear();acc=r.el(1);return false;};
 for(U m=first;m<=last;++m){++rows;for(U i=0;i<js.size();++i){U j=js[i],l=m*D-j,h=m*D+j;U pl=l>B1&&l<=B2&&primes[l]?l:0,pr=h>B1&&h<=B2&&primes[h]?h:0;if(!pl&&!pr)continue;E d=r.sub(r.mul(cur.x,babies[i].z),r.mul(babies[i].x,cur.z));++arms;batch.push_back({d,m,j,pl,pr});acc=r.mul(acc,d);if(batch.size()==128&&flush())return 0;}
 if(m<last){if(POWER_LIFT==1){P next=m==1?e.dbl(cur):e.add(cur,step,prev);prev=cur;cur=next;}else cur=e.times(lift((m+1)*D),q);}}
 if(flush())return 0;
 std::cerr<<"CURVE "<<id<<" golden "<<golden<<" s1 "<<cnt<<" rows "<<rows<<" arms "<<arms<<" checks "<<checks<<" muls "<<r.muls<<" doubles "<<e.dops<<" adds "<<e.aops<<" chains "<<e.chains<<" fallback "<<e.fallback<<" sec "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<std::endl;
 }
 std::cout<<"UNKNOWN 0 duplicates "<<skipped<<" sec "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<std::endl;
}
