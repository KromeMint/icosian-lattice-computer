// Prime-order affine point walk. Fixed 30 routes, two moving point/tag states.
// No table of visited points. A failed collision is not a solved logarithm.
#include <gmpxx.h>
#include <cassert>
#include <chrono>
#include <iostream>
#include <random>
#include <array>
#include <cstdint>
#include <cmath>
#include <vector>
#include <algorithm>
using U=uint64_t;using W=__uint128_t;
struct Point{mpz_class x,y;bool inf=true;};
static bool same(const Point&a,const Point&b){return a.inf?b.inf:!b.inf&&a.x==b.x&&a.y==b.y;}
struct Curve{
 mpz_class p,A,n,d,l,x,y;
 Curve(mpz_class pp,mpz_class a):p(pp),A(a){}
 bool on(const Point&P){return P.inf||(P.y*P.y-P.x*P.x*P.x-A*P.x-1)%p==0;}
 void add(Point&R,const Point&Q){
  if(Q.inf)return;
  if(R.inf){R=Q;return;}
  if(R.x==Q.x){
   if(R.y!=Q.y||R.y==0){R.inf=true;return;}
   mpz_mul(n.get_mpz_t(),R.x.get_mpz_t(),R.x.get_mpz_t());
   n*=3;n+=A;d=2*R.y;
  }else{n=Q.y-R.y;d=Q.x-R.x;}
  mpz_mod(d.get_mpz_t(),d.get_mpz_t(),p.get_mpz_t());
  int inv=mpz_invert(l.get_mpz_t(),d.get_mpz_t(),p.get_mpz_t());assert(inv);
  l*=n;mpz_mod(l.get_mpz_t(),l.get_mpz_t(),p.get_mpz_t());
  x=l*l-R.x-Q.x;mpz_mod(x.get_mpz_t(),x.get_mpz_t(),p.get_mpz_t());
  y=l*(R.x-x)-R.y;mpz_mod(y.get_mpz_t(),y.get_mpz_t(),p.get_mpz_t());
  mpz_swap(R.x.get_mpz_t(),x.get_mpz_t());mpz_swap(R.y.get_mpz_t(),y.get_mpz_t());R.inf=false;
 }
 Point mul(U k,const Point&P){Point Q;for(int i=63;i>=0;--i){add(Q,Q);if((k>>i)&1)add(Q,P);}return Q;}
 Point mul_big(const mpz_class& k,const Point&P){Point Q;for(int i=int(mpz_sizeinbase(k.get_mpz_t(),2))-1;i>=0;--i){add(Q,Q);if(mpz_tstbit(k.get_mpz_t(),i))add(Q,P);}return Q;}
 Point combine(U a,const Point&G,U b,const Point&H){Point P=mul(a,G),Q=mul(b,H);add(P,Q);return P;}
};
struct State{Point x;U a,b;};
static U plusmod(U a,U b,U r){U x=a+b;return x>=r?x-r:x;}
#ifndef BOUNDED_WALK
int main(int argc,char**argv){
 if(argc!=10)return 2;
 Curve E{mpz_class(argv[1]),mpz_class(argv[2])};U r=std::stoull(argv[3]);assert(r>=3&&r<(1ULL<<63));
 Point G{mpz_class(argv[4]),mpz_class(argv[5]),false},H{mpz_class(argv[6]),mpz_class(argv[7]),false};
 U seed=std::stoull(argv[8]),limit=std::stoull(argv[9]);
 assert(E.on(G)&&E.on(H)&&!G.inf&&E.mul(r,G).inf&&E.mul(r,H).inf);
 std::mt19937_64 rng(seed);std::uniform_int_distribution<U> draw(0,r-1);
 U steps=0,attempts=0,solution=0;bool found=false;
 auto start=std::chrono::steady_clock::now();
 while(steps<limit){
  ++attempts;std::array<State,30> route;
  for(auto&d:route){d.a=draw(rng);d.b=draw(rng);d.x=E.combine(d.a,G,d.b,H);}
  auto move=[&](State&S){
   unsigned lane=S.x.inf?0:(S.x.x.get_ui()^(S.x.y.get_ui()<<1))%30;
   const auto&v=route[lane];E.add(S.x,v.x);S.a=plusmod(S.a,v.a,r);S.b=plusmod(S.b,v.b,r);
  };
  State S;S.a=draw(rng);S.b=draw(rng);S.x=E.combine(S.a,G,S.b,H);
  State T=S;move(T);++steps;U power=1,lam=1;
  while(!same(S.x,T.x)&&steps<limit){
   if(lam==power){S=T;power*=2;lam=0;}
   move(T);++steps;++lam;
#ifdef CHECK_WALK
   if(steps%1007==0){assert(E.on(T.x));assert(same(T.x,E.combine(T.a,G,T.b,H)));}
#endif
  }
  if(!same(S.x,T.x))break;
  U den=(T.b+r-S.b)%r,num=(S.a+r-T.a)%r;
  if(den){
   mpz_class a=den,m=r,iv;int ok=mpz_invert(iv.get_mpz_t(),a.get_mpz_t(),m.get_mpz_t());assert(ok);
   solution=U(W(num)*iv.get_ui()%r);
   assert(same(E.mul(solution,G),H));found=true;break;
  }
 }
 std::cout<<(found?"FOUND ":"UNKNOWN ")<<solution<<" steps "<<steps<<" attempts "<<attempts<<" retained 30 sec "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"\n";
}

#else
// Positive-step bounded search on a prime-order subgroup, one stored endpoint.
static U ceilroot(U n){U r=U(std::sqrt((long double)n));while(W(r)*r<n)++r;while(r&&W(r-1)*(r-1)>=n)--r;return r;}
int main(int argc,char**argv){
 if(argc!=11)return 2;
 Curve E{mpz_class(argv[1]),mpz_class(argv[2])};mpz_class order(argv[3]);
 Point G{mpz_class(argv[4]),mpz_class(argv[5]),false},H{mpz_class(argv[6]),mpz_class(argv[7]),false};
 U hi=std::stoull(argv[8]),seed=std::stoull(argv[9]),limit=std::stoull(argv[10]);
 assert(hi>0&&hi<(1ULL<<60)&&mpz_class(hi)<order&&E.on(G)&&E.on(H)&&E.mul_big(order,G).inf&&E.mul_big(order,H).inf);
 U root=ceilroot(hi)+1,work=0,solution=0,attempts=0;bool found=false;
 std::mt19937_64 rng(seed);auto start=std::chrono::steady_clock::now();
 for(;attempts<5&&work<limit;){
  ++attempts;std::vector<U> f{1,2};while(f.back()<root)f.push_back(f[f.size()-1]+f[f.size()-2]);
  size_t lo=f.size()>7?f.size()-7:0;std::uniform_int_distribution<size_t> draw(lo,f.size()-1);
  std::array<U,30> sizes;for(unsigned i=0;i<29;++i)sizes[i]=f[draw(rng)]+f[draw(rng)];sizes[29]=1;std::shuffle(sizes.begin(),sizes.end(),rng);
  std::array<Point,30> routes;U total=0,maxstep=0;
  for(unsigned i=0;i<30;++i){routes[i]=E.mul(sizes[i],G);total+=sizes[i];maxstep=std::max(maxstep,sizes[i]);}
  U mean=std::max<U>(1,total/30),count=std::max<U>(64,(3*hi+mean-1)/mean);
  Point T=E.mul(hi,G);U td=0;
  auto move=[&](Point&P,U&distance){unsigned lane=P.inf?0:(P.x.get_ui()^(P.y.get_ui()<<1))%30;E.add(P,routes[lane]);distance+=sizes[lane];};
  if(count>limit-work)break;
  for(U i=0;i<count;++i){move(T,td);++work;}
  assert(same(T,E.mul(hi+td,G))&&mpz_class(hi+td+maxstep)<order);
  Point V=H;U wd=0;
  while(wd<=hi+td&&work<limit){
   if(same(V,T)){U j=hi+td-wd;if(j<=hi&&same(E.mul(j,G),H)){solution=j;found=true;}break;}
   move(V,wd);++work;
  }
  if(found)break;
 }
 std::cout<<(found?"FOUND ":"UNKNOWN ")<<solution<<" steps "<<work<<" attempts "<<attempts<<" retained 30 sec "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"\n";
}
#endif
