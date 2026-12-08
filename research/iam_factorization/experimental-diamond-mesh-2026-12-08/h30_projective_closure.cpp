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
using Z=mpz_class;using U=uint64_t;
#ifndef CLOCK_PERIOD
#define CLOCK_PERIOD 30
#endif
static constexpr U D=CLOCK_PERIOD;
static_assert(D==30||D==210||D==2310);
struct E{Z a,b;}; struct P{E x,z;};
struct Ring{
 Z n;bool golden; U muls=0;
 Z mod(const Z&x){Z y;mpz_mod(y.get_mpz_t(),x.get_mpz_t(),n.get_mpz_t());return y;}
 E el(long a,long b=0){return {mod(Z(a)),golden?mod(Z(b)):Z(0)};}
 E add(const E&x,const E&y){return {mod(x.a+y.a),golden?mod(x.b+y.b):Z(0)};}
 E sub(const E&x,const E&y){return {mod(x.a-y.a),golden?mod(x.b-y.b):Z(0)};}
 E mul(const E&x,const E&y){++muls;if(!golden)return {mod(x.a*y.a),0};Z a=x.a*y.a,b=x.b*y.b;return {mod(a+b),mod((x.a+x.b)*(y.a+y.b)-a)};}
 E sq(const E&x){return mul(x,x);}
 E cube(const E&x){return mul(sq(x),x);}
 Z norm(const E&x){return golden?mod(x.a*x.a+x.a*x.b-x.b*x.b):x.a;}
 Z gcd(const Z&v){Z x;mpz_gcd(x.get_mpz_t(),v.get_mpz_t(),n.get_mpz_t());return x;}
 Z factor(const E&x){Z d=gcd(norm(x));if(d==n&&golden){Z a=gcd(x.a);if(a>1&&a<n)return a;Z b=gcd(x.b);if(b>1&&b<n)return b;}return d;}
};
struct Curve{
 Ring&r;E A,C;P seed;
 P dbl(const P&p){auto a=r.sq(r.add(p.x,p.z)),b=r.sq(r.sub(p.x,p.z)),e=r.sub(a,b);return {r.mul(C,r.mul(a,b)),r.mul(e,r.add(r.mul(C,b),r.mul(A,e)))};}
 P add(const P&p,const P&q,const P&diff){auto a=r.mul(r.sub(p.x,p.z),r.add(q.x,q.z)),b=r.mul(r.add(p.x,p.z),r.sub(q.x,q.z));return {r.mul(diff.z,r.sq(r.add(a,b))),r.mul(diff.x,r.sq(r.sub(a,b)))};}
 P times(U k,const P&p){if(!k)return {r.el(1),r.el(0)};P a=p,b=dbl(p);for(int i=62-__builtin_clzll(k);i>=0;--i){if(k>>i&1){a=add(a,b,p);b=dbl(b);}else{b=add(a,b,p);a=dbl(a);}}return a;}
};
struct Witness{E d;U m,j,pl,pr;};
static std::vector<bool> sieve(U b){std::vector<bool> p(b+1,true);p[0]=p[1]=false;for(U i=2;i*i<=b;++i)if(p[i])for(U j=i*i;j<=b;j+=i)p[j]=false;return p;}
int main(int argc,char**argv){if(argc!=7)return 2;Z N(argv[1]);U B1=std::stoull(argv[2]),B2=std::stoull(argv[3]),nc=std::stoull(argv[4]),key=std::stoull(argv[5]);std::string mode=argv[6];assert(N>5&&N%2==1&&B1>=30&&B1>=D/2&&B2>=B1&&B2<=50000000&&nc>0);assert(mode=="rational"||mode=="golden"||mode=="mixed");auto primes=sieve(B2);std::mt19937_64 rng(key);auto start=std::chrono::steady_clock::now();
 for(U id=0;id<nc;++id){bool golden=mode=="golden"||(mode=="mixed"&&(id&1));Ring r{N,golden};U ua=6+rng()%1000000000,ub=1+rng()%1000000000;E sig=r.el(ua,ub),u=r.sub(r.sq(sig),r.el(5)),v=r.mul(r.el(4),sig),u3=r.cube(u),v3=r.cube(v);E A=r.mul(r.cube(r.sub(v,u)),r.add(r.mul(r.el(3),u),v)),C=r.mul(r.el(16),r.mul(u3,v));Curve e{r,A,C,{u3,v3}};U cnt=0,rows=0,arms=0,checks=0;
 auto report=[&](const char*stage,const Witness&w,const Z&d){double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();std::cout<<"FACTOR "<<d<<" D "<<D<<" stage "<<stage<<" curve "<<id<<" golden "<<golden<<" sigma_a "<<ua<<" sigma_b "<<(golden?ub:0)<<" m "<<w.m<<" j "<<w.j<<" pl "<<w.pl<<" pr "<<w.pr<<" a "<<w.d.a<<" b "<<w.d.b<<" norm "<<r.norm(w.d)<<" s1 "<<cnt<<" rows "<<rows<<" arms "<<arms<<" checks "<<checks<<" muls "<<r.muls<<" sec "<<sec<<std::endl;};
 auto inspect=[&](const char*stage,const Witness&w){++checks;Z d=r.factor(w.d);if(d>1&&d<N){report(stage,w,d);return 1;}return d==N?-1:0;};
 bool bad=false;
 // A/C=(A_mont+2)/4. Check discriminant and initial x and curve fiber.
 E Am=r.sub(r.mul(r.el(4),A),r.mul(r.el(2),C));
 E fiber=r.mul(u3,r.add(r.mul(C,r.sq(u3)),r.add(r.mul(Am,r.mul(u3,v3)),r.mul(C,r.sq(v3)))));
 for(E t:{C,A,r.sub(A,C),u,v,fiber}){int z=inspect("setup",{t,0,0,0,0});if(z==1)return 0;if(z<0){bad=true;break;}}
 if(bad)continue;
 P q=e.seed;
 for(U p=2;p<=B1;++p)if(primes[p]){U k=p;while(k<=B1/p)k*=p;q=e.times(k,q);++cnt;int z=inspect("stage1",{q.z,k,0,p,0});if(z==1)return 0;if(z<0){bad=true;break;}}
 if(bad)continue;
 std::vector<U> js;for(U j=1;j<D/2;++j)if(std::gcd(j,D)==1)js.push_back(j);std::vector<P> babies;for(U j:js)babies.push_back(e.times(j,q));P step=e.times(D,q);int z=inspect("step",{step.z,D,0,0,0});if(z==1)return 0;if(z<0)continue;
 U first=(B1+D/2)/D,last=(B2+D/2)/D;assert(first>=1);P prev=e.times(first-1,step),cur=e.times(first,step);std::vector<Witness> batch;batch.reserve(128);E acc=r.el(1);
 auto flush=[&](){if(batch.empty())return false;++checks;Z g=r.factor(acc);if(g>1)for(const auto&w:batch)if(inspect("stage2",w)==1)return true;batch.clear();acc=r.el(1);return false;};
 for(U m=first;m<=last;++m){++rows;for(U i=0;i<js.size();++i){U j=js[i],l=m*D-j,h=m*D+j;U pl=l>B1&&l<=B2&&primes[l]?l:0,pr=h>B1&&h<=B2&&primes[h]?h:0;if(!pl&&!pr)continue;E d=r.sub(r.mul(cur.x,babies[i].z),r.mul(babies[i].x,cur.z));++arms;batch.push_back({d,m,j,pl,pr});acc=r.mul(acc,d);if(batch.size()==128&&flush())return 0;}
 if(m<last){P next=m==1?e.dbl(cur):e.add(cur,step,prev);prev=cur;cur=next;}}
 if(flush())return 0;
 std::cerr<<"CURVE "<<id<<" golden "<<golden<<" s1 "<<cnt<<" rows "<<rows<<" arms "<<arms<<" checks "<<checks<<" muls "<<r.muls<<" sec "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<std::endl;
 }
 std::cout<<"UNKNOWN 0 sec "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<std::endl;
}
