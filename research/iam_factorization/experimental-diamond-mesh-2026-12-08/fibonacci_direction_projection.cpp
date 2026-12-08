// N-only prime-scale direction projection, no chart basis construction.
#include <algorithm>
#include <atomic>
#include <thread>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
#include "discriminant_phase_wheel.hpp"
using namespace std;
using U=uint64_t;using I=int64_t;using Z=__int128_t;using W=__uint128_t;
#ifndef DIRECTION_RINGS
#define DIRECTION_RINGS 1
#endif
static_assert(DIRECTION_RINGS>=1&&DIRECTION_RINGS<=64);
static Z metric(I x,I y){return Z(x-y)*(x-y)+16*Z(x+y)*(x+y);}

static U sqrti(W n){U r=U(sqrt((long double)n));while(W(r)*r>n)--r;while(r<UINT64_MAX&&W(r+1)*(r+1)<=n)++r;return r;}
static W parse(const string&s){W n=0;for(char c:s){assert(c>='0'&&c<='9');assert(n<=((W(1)<<125)-1-(c-'0'))/10);n=n*10+c-'0';}return n;}
static Z floorz(Z a,Z b){assert(b>0);Z q=a/b;if(a%b<0)--q;return q;}
static Z ceilz(Z a,Z b){return -floorz(-a,b);}
static U modz(Z a,U m){Z r=a%m;return U(r<0?r+m:r);}
static U mul(U a,U b,U m){return U(W(a)*b%m);}
static U powm(U a,U k,U m){U r=1;for(;k;k>>=1,a=mul(a,a,m))if(k&1)r=mul(r,a,m);return r;}
static U inv(U a,U s){I r=s,v=a,x=0,y=1;while(v){I k=r/v,t=r-k*v;r=v;v=t;t=x-k*y;x=y;y=t;}assert(r==1);return (x%I(s)+s)%s;}
static bool prime(U s){if(s<2)return false;if(!(s&1))return s==2;for(U p=3;p*p<=s;p+=2)if(s%p==0)return false;return true;}
struct Root{U r;unsigned e;};
struct RootTable{
 U s,ss,g,gi,odd,twos,c;I vmax;
 vector<Root> table;
 RootTable(U s,I vmax):s(s),ss(s*s),vmax(vmax),table(2*vmax+1){
  for(g=2;powm(g,(s-1)/2,s)!=s-1;++g){}
  gi=inv(g,ss);
  odd=s-1;twos=0;while(!(odd&1)){odd>>=1;++twos;}c=powm(g,odd,s);
  for(I i=-vmax;i<=vmax;++i)if(i)table[i+vmax]=normalize(modz(i,ss));
 }
 U sqrtp(U n)const{
  U q=odd,m=twos,z=c,x=powm(n,(q+1)/2,s),b=powm(n,q,s);
  while(b!=1){U j=0,t=b;while(t!=1&&j<m){t=mul(t,t,s);++j;}assert(j<m);
   U d=z;for(U k=0;k<m-j-1;++k)d=mul(d,d,s);
   x=mul(x,d,s);z=mul(d,d,s);b=mul(b,z,s);m=j;
  }
  assert(mul(x,x,s)==n);return x;
 }
 Root normalize(U n)const{
  assert(n%s);unsigned e=powm(n%s,(s-1)/2,s)==1?0:1;
  U t=e?mul(n,gi,ss):n;
  U r=sqrtp(t%s);
  Z diff=Z(t)-Z(r)*r;assert(diff%s==0);
  U k=mul(modz(diff/s,s),inv((2*r)%s,s),s);
  U h=r+s*k;assert(mul(h,h,ss)==t);
  return {h,e};
 }
 Root at(I t)const{assert(t&&abs(t)<=vmax);return table[t+vmax];}
};
struct Stats{
 U visited=0,primitive=0,compatible=0,progressions=0,rows=0,blocks=0,roots=0,empty_blocks=0,empty_directions=0,sol=0,nonshort=0;
};
struct Solver{
 W N;U s,ss,n2,nq,lo,hi,Slo,Shi,T;
 U bound,ymax;
 RootTable rt;
 Root neg;
 vector<U> yroots;
 vector<unsigned> ypar;
 static constexpr U Q=1ULL<<24;
 array<pair<U,U>,17> knots{};
 Solver(W N,U s):N(N),s(s),ss(s*s),n2(N%ss),nq(N/ss),bound((924*s+99)/100),ymax(sqrti(W(17)*bound/64)),rt(s,ymax),neg(rt.normalize(modz(-Z(n2),ss))),yroots(ymax+1),ypar(ymax+1){
  assert(N>9&&N<(W(1)<<125)&&s<=3000000000ULL&&s>=32&&prime(s));
  assert(gcd(U(N%s),s)==1);
  lo=sqrti(N/2);if(W(2)*lo*lo<N)++lo;hi=N/lo;assert(hi<ss&&s<lo);
  Slo=sqrti(4*N);if(W(Slo)*Slo<4*N)++Slo;Shi=lo+hi;T=hi-lo;
  for(unsigned i=0;i<knots.size();++i){U t=U(W(T)*i/16);W d=4*N+W(t)*t;U si=sqrti(d);if(W(si)*si<d)++si;knots[i]={U(W(t)*Q/si),U(4*N/si)};}
  sort(knots.begin(),knots.end());
  for(U y=1;y<=ymax;++y){Root r=rt.at(y);U t=mul(mul(2*neg.r%ss,r.r,ss),neg.e+r.e?rt.g:1,ss);yroots[y]=t;ypar[y]=(neg.e+r.e)&1;}
 }
 Z support(U a,U b)const{
  U want=b*Q;
  auto it=lower_bound(knots.begin(),knots.end(),want,[&](auto k,U w){return a*k.first<w;});
  auto f=[&](auto k){Z loss=Z(want)-Z(a)*k.first;return Z(a)*k.second-(loss>0?(loss*T+Q-1)/Q:0);};
  Z L=-(Z(1)<<126);if(it!=knots.end())L=f(*it);if(it!=knots.begin())L=max(L,f(*prev(it)));return L;
 }
 bool direction(I x,I y,Stats& st,disc_wheel::PhaseWheel& wheel){
  ++st.visited;
  if(!x||gcd(U(abs(x)),U(y))!=1)return false;
  ++st.primitive;
#ifdef SHORTEST_ONLY
  // A reduced shortest representative always exists. Above det(TL),
  // test the nearest determinant-s companion of this primitive direction.
  Z n=metric(x,y);
  if(n>Z(8)*s){
   I R=abs(x),S=y,a=1,b=0,c=0,d=1;
   while(S){I q=R/S,t=R-q*S;R=S;S=t;t=a-q*c;a=c;c=t;t=b-q*d;b=d;d=t;}
   assert(R==1);if(x<0)a=-a;
   I ux=-I(s)*b,uy=I(s)*a;
   Z dp=Z(x-y)*(ux-uy)+16*Z(x+y)*(ux+uy);
   Z k=floorz(2*dp+n,2*n);
   ux-=I(k*x);uy-=I(k*y);
   assert(Z(x)*uy-Z(y)*ux==s);
   if(metric(ux,uy)<n){++st.nonshort;return false;}
  }
#endif
  Root rx=rt.at(x);
  if(rx.e!=ypar[y])return false;
  ++st.compatible;
  U jr=mul(yroots[y],rx.r,ss);assert(jr&&jr<ss);
#ifdef CHECK_DIRECTION
  assert(modz(Z(jr)*jr+4*Z(n2)*x*y,ss)==0);
#endif
  Z A=Z(x)*y;
  U ac=y-x,bc=y+x;
  Z mn=Z(y)*lo-Z(x)*(x>0?hi:lo);
  Z mx=Z(y)*hi-Z(x)*(x>0?lo:hi);
  if(ac){mn=max(mn,ceilz(support(ac,bc),2));mx=min(mx,floorz(Z(ac)*Shi+Z(bc)*T,2));}
  else{mn=max(mn,ceilz(-Z(bc)*T,2));mx=min(mx,floorz(Z(bc)*T,2));}
  if(mn>mx)return false;
  bool had=false;
  for(U r:{jr,ss-jr}){
   Z k0=ceilz(mn-Z(r),ss),k1=floorz(mx-Z(r),ss);
   if(k0>k1)continue;
   ++st.progressions;
   Z J=Z(r)+ss*k0,h=floorz(J,s),rem=J-h*s;
   Z tail=2*h*rem*s+rem*rem+4*Z(n2)*A;assert(tail%ss==0);
   Z D=h*h+4*Z(nq)*A+tail/ss,dD=2*J+ss;
   U count=U(k1-k0+1);
   auto cursor=wheel.seed(D,dD);
   for(U offset=0;offset<count;offset+=64){
    ++st.blocks;U len=min<U>(64,count-offset),mask=wheel.mask(cursor);
    if(len<64)mask&=(U(1)<<len)-1;
    if(!mask)++st.empty_blocks;else had=true;
#ifdef CHECK_DIRECTION
    for(U j=0;j<len;++j){Z k=offset+j,dd=D+k*dD+Z(ss)*k*(k-1);assert(bool(mask>>j&1)==wheel.test(dd));}
#endif
    while(mask){
     U bit=__builtin_ctzll(mask);mask&=mask-1;
     Z k=offset+bit,dk=D+k*dD+Z(ss)*k*(k-1);
     if(dk<0)continue;
     ++st.roots;U z=sqrti(W(dk));if(W(z)*z!=W(dk))continue;
     Z jx=J+Z(ss)*k;
     for(Z zz:{Z(z),-Z(z)}){
      Z a=jx+Z(s)*zz,b=Z(s)*zz-jx;
      if(a%(2*y)||b%(2*x))continue;
      Z p=a/(2*y),q=b/(2*x);
      if(p<lo||p>hi||q<lo||q>hi)continue;
      if(W(p)*W(q)==N){st.sol=U(min(p,q));st.rows+=offset+bit+1;return true;}
     }
    }
   }
   st.rows+=count;
  }
  if(!had)++st.empty_directions;
  return false;
 }
 U run(unsigned worker,unsigned workers,Stats& st,atomic<U>&found){
  disc_wheel::PhaseWheel wheel{Z(ss)};
  // Norm shells: fixed N-only short-first traversal. Avoid scanning the
  // inner ellipse a second time by emitting the two remaining x intervals.
  U inner=0;
  for(unsigned ring=1;ring<=DIRECTION_RINGS;++ring){
   U outer=U(W(bound)*ring/DIRECTION_RINGS);
   I ym=I(sqrti(W(17)*outer/64));
   for(I y=1+worker;y<=ym;y+=workers){
    if(found.load(memory_order_relaxed))return 0;
    U rad=sqrti(W(17)*outer-64*W(y)*y);
    I xl=max(-y,I(ceilz(-Z(rad)-15*Z(y),17))),xh=min(y,I(floorz(Z(rad)-15*Z(y),17)));
    I il=xh+1,ih=xh;
    if(W(17)*inner>=64*W(y)*y){
     U rr=sqrti(W(17)*inner-64*W(y)*y);
     il=max(xl,I(ceilz(-Z(rr)-15*Z(y),17)));ih=min(xh,I(floorz(Z(rr)-15*Z(y),17)));
     if(il>ih)il=xh+1,ih=xh;
    }
    for(auto interval:{pair<I,I>{xl,min(xh,il-1)},pair<I,I>{max(xl,ih+1),xh}})for(I x=interval.first;x<=interval.second;++x){
#ifdef AUDIT_DIRECTIONS
     if(st.visited>=AUDIT_DIRECTIONS)return 0;
#endif
     if(direction(x,y,st,wheel)){found.store(st.sol,memory_order_relaxed);return st.sol;}
    }
   }
   inner=outer;
  }
  return 0;
 }
};
int main(int argc,char**argv){
 if(argc!=3&&argc!=4)return 2;
 auto start=chrono::steady_clock::now();
 W N=parse(argv[1]);U s=stoull(argv[2]);assert(s<=3000000000ULL&&s>=32&&prime(s));
 U g=gcd(U(N%s),s);if(g>1){cout<<"FACTOR "<<g<<"\n";return 0;}
 Solver sv{N,s};auto setup=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 unsigned threads=argc==4?stoul(argv[3]):1;assert(threads>0&&threads<=64);
 vector<Stats> results(threads);vector<thread> pool;atomic<U> found{0};
 for(unsigned i=0;i<threads;++i)pool.emplace_back([&,i]{sv.run(i,threads,results[i],found);});
 for(auto&t:pool)t.join();
 Stats r;for(auto&t:results){r.visited+=t.visited;r.primitive+=t.primitive;r.compatible+=t.compatible;r.progressions+=t.progressions;r.rows+=t.rows;r.blocks+=t.blocks;r.roots+=t.roots;r.empty_blocks+=t.empty_blocks;r.empty_directions+=t.empty_directions;r.nonshort+=t.nonshort;}
 U p=found.load();
 cout<<(p?"FACTOR ":"UNKNOWN ")<<p<<" sec "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" setup "<<setup<<" directions "<<r.visited<<" primitive "<<r.primitive<<" compatible "<<r.compatible<<" progressions "<<r.progressions<<" rows "<<r.rows<<" roots "<<r.roots<<" blocks "<<r.blocks<<" empty_blocks "<<r.empty_blocks<<" empty_directions "<<r.empty_directions<<" bound "<<sv.bound<<" ymax "<<sv.ymax<<" nonshort "<<r.nonshort<<"\n";
}
