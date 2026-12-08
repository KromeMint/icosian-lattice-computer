// Golden norm-one conic phase closure: exact paired seed, scalar trace only
// for the sign-invariant collision readout. Four h30 arms, 128-entry gcd batch.
#include <gmpxx.h>
#include <array>
#include <vector>
#include <iostream>
#include <cassert>
#include <chrono>
using U=uint64_t;using Z=mpz_class;
struct Pair{Z a,b;};
struct R{Z N;U muls=0;Z mod(const Z&x){Z u;mpz_mod(u.get_mpz_t(),x.get_mpz_t(),N.get_mpz_t());return u;}Z gcd(const Z&x){Z u;mpz_gcd(u.get_mpz_t(),x.get_mpz_t(),N.get_mpz_t());return u;}
 Pair prod(const Pair&x,const Pair&y){++muls;Z a=x.a*y.a,b=x.b*y.b;return {mod(a+b),mod((x.a+x.b)*(y.a+y.b)-a)};}
 Pair power(Pair x,U k){Pair y{1,0};for(;k;k>>=1,x=prod(x,x))if(k&1)y=prod(y,x);return y;}
 Z tr(const Pair&x){return mod(2*x.a+x.b);}Z norm(const Pair&x){return mod(x.a*x.a+x.a*x.b-x.b*x.b);}
 Z trace(const Z&t,U k){Z a=2,b=t;for(int i=63-__builtin_clzll(k|1);i>=0;--i){Z c=mod(a*b-t);if(k>>i&1){a=c;b=mod(b*b-2);}else{b=c;a=mod(a*a-2);}}return a;}
};
struct W{Z d;U m,j,pl,pr;};
int main(int argc,char**argv){if(argc!=4)return 2;R r{Z(argv[1])};U B1=std::stoull(argv[2]),B2=std::stoull(argv[3]);assert(r.N>5&&r.N%2==1&&B1>=30&&B2>=B1&&B2<=50000000);auto start=std::chrono::steady_clock::now();std::vector<bool> prime(B2+1,true);prime[0]=prime[1]=false;for(U i=2;i*i<=B2;++i)if(prime[i])for(U j=i*i;j<=B2;j+=i)prime[j]=false;Pair g{1,1};U s1=0,rows=0,arms=0,checks=0;
 auto inspect=[&](const char*stage,const W&w){++checks;Z f=r.gcd(w.d);if(f>1&&f<r.N){std::cout<<"FACTOR "<<f<<" stage "<<stage<<" a "<<g.a<<" b "<<g.b<<" d "<<w.d<<" m "<<w.m<<" j "<<w.j<<" pl "<<w.pl<<" pr "<<w.pr<<" s1 "<<s1<<" rows "<<rows<<" arms "<<arms<<" checks "<<checks<<" muls "<<r.muls<<" sec "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"\n";return 1;}return f==r.N?-1:0;};
 auto unknown=[&](){std::cout<<"UNKNOWN 0 s1 "<<s1<<" rows "<<rows<<" arms "<<arms<<" checks "<<checks<<" muls "<<r.muls<<" sec "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"\n";};
 for(U p=2;p<=B1;++p)if(prime[p]){U k=p;while(k<=B1/p)k*=p;g=r.power(g,k);assert(r.norm(g)==1);++s1;int a=inspect("stage1",{r.mod(r.tr(g)-2),k,0,p,0});if(a==1)return 0;if(a<0){unknown();return 0;}}
 Z t=r.tr(g),td=r.trace(t,30);constexpr std::array<U,4> js{1,7,11,13};std::array<Z,4> baby;for(U i=0;i<4;++i)baby[i]=r.trace(t,js[i]);U first=(B1+15)/30,last=(B2+15)/30;Z prev=r.trace(td,first-1),cur=r.trace(td,first),acc=1;std::vector<W> batch;batch.reserve(128);
 auto flush=[&](){if(batch.empty())return false;++checks;if(r.gcd(acc)>1)for(auto&w:batch)if(inspect("stage2",w)==1)return true;batch.clear();acc=1;return false;};
 for(U m=first;m<=last;++m){++rows;for(U i=0;i<4;++i){U j=js[i],l=30*m-j,h=30*m+j,pl=l>B1&&l<=B2&&prime[l]?l:0,pr=h>B1&&h<=B2&&prime[h]?h:0;if(!pl&&!pr)continue;Z d=r.mod(cur-baby[i]);acc=r.mod(acc*d);batch.push_back({d,m,j,pl,pr});++arms;if(batch.size()==128&&flush())return 0;}Z next=r.mod(td*cur-prev);prev=cur;cur=next;}
 if(!flush())unknown();
}
