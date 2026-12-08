// Wide N-only prime-scale projection, s-radix two-limb lifted roots.
// N and box setup use 256-bit; inner geometry remains signed128.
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
#include <gmpxx.h>
#include "discriminant_phase_wheel.hpp"
using namespace std;
using U=uint64_t;using I=int64_t;using Z=__int128_t;using W=__uint128_t;
using WW=mpz_class;
static WW wide(W n){U limbs[2]={U(n),U(n>>64)};WW r;mpz_import(r.get_mpz_t(),2,-1,sizeof(U),0,0,limbs);return r;}
static W narrow(const WW&n){assert(n>=0&&mpz_sizeinbase(n.get_mpz_t(),2)<=128);U limbs[2]={0,0};size_t count=0;mpz_export(limbs,&count,-1,sizeof(U),0,0,n.get_mpz_t());return W(limbs[0])+(W(limbs[1])<<64);}
static string dec(W n){return wide(n).get_str();}
static WW signedwide(Z n){return n<0?-wide(W(-n)):wide(W(n));}
static W sqrt256(WW n){WW r;mpz_sqrt(r.get_mpz_t(),n.get_mpz_t());assert(r*r<=n&&(r+1)*(r+1)>n);return narrow(r);}
#ifndef DIRECTION_RINGS
#define DIRECTION_RINGS 1
#endif
static_assert(DIRECTION_RINGS>=1&&DIRECTION_RINGS<=64);
static Z metric(I x,I y){return Z(x-y)*(x-y)+16*Z(x+y)*(x+y);}

static U sqrti(W n){U r=U(sqrt((long double)n));while(W(r)*r>n)--r;while(r<UINT64_MAX&&W(r+1)*(r+1)<=n)++r;return r;}
static WW parse(const string&s){WW n=0;for(char c:s){assert(c>='0'&&c<='9');assert(n<=((WW(1)<<136)-1-(c-'0'))/10);n=n*10+c-'0';}return n;}
static Z floorz(Z a,Z b){assert(b>0);Z q=a/b;if(a%b<0)--q;return q;}
static Z ceilz(Z a,Z b){return -floorz(-a,b);}
static W modz(Z a,W m){Z r=a%Z(m);return W(r<0?r+Z(m):r);}
// (a0+s*a1)(b0+s*b1) mod s^2; carry is part of the exact digit product.
static W mul2(W a,W b,U s,W ss){
 if(ss<=UINT64_MAX)return W(a)*b%U(ss);
 U a0=a%s,a1=a/s,b0=b%s,b1=b/s;W t=W(a0)*b0;
 return t%s+W(s)*((t/s+W(a0)*b1+W(a1)*b0)%s);
}
static W inv2(W a,W s){Z r=s,v=a,x=0,y=1;while(v){Z k=r/v,t=r-k*v;r=v;v=t;t=x-k*y;x=y;y=t;}assert(r==1);return modz(x,s);}
static U mul(U a,U b,U m){return U(W(a)*b%m);}
static U powm(U a,U k,U m){U r=1;for(;k;k>>=1,a=mul(a,a,m))if(k&1)r=mul(r,a,m);return r;}
static U inv(U a,U s){I r=s,v=a,x=0,y=1;while(v){I k=r/v,t=r-k*v;r=v;v=t;t=x-k*y;x=y;y=t;}assert(r==1);return U(modz(x,s));}
static bool prime(U s){if(s<2)return false;if(!(s&1))return s==2;for(U p=3;p*p<=s;p+=2)if(s%p==0)return false;return true;}
struct Root{W r;unsigned e;};
struct RootTable{
 U s;W ss;U g;W gi;U odd,twos,c;I vmax;
 vector<Root> table;
 RootTable(U s,I vmax):s(s),ss(W(s)*s),vmax(vmax),table(2*vmax+1){
  for(g=2;powm(g,(s-1)/2,s)!=s-1;++g){}
  gi=inv2(g,ss);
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
 Root normalize(W n)const{
  assert(n%s);unsigned e=powm(n%s,(s-1)/2,s)==1?0:1;
  W t=e?mul2(n,gi,s,ss):n;
  U r=sqrtp(t%s);
  Z diff=Z(t)-Z(r)*r;assert(diff%s==0);
  U k=mul(modz(diff/s,s),inv((2*r)%s,s),s);
  W h=r+W(s)*k;assert(mul2(h,h,s,ss)==t);
  return {h,e};
 }
 Root at(I t)const{assert(t&&abs(t)<=vmax);return table[t+vmax];}
};
struct Stats{
 U visited=0,primitive=0,compatible=0,progressions=0,rows=0,blocks=0,roots=0,empty_blocks=0,empty_directions=0,nonshort=0;W sol=0;
};
struct Solver{
 WW N;U s;W ss,n2,nq,lo,hi,Shi,T;
 U bound,ymax;
 RootTable rt;
 Root neg;
 vector<W> yroots;
 vector<unsigned> ypar;
 static constexpr U Q=1ULL<<24;
 array<pair<U,W>,17> knots{};
 Solver(WW N,U s):N(N),s(s),ss(W(s)*s),n2(narrow(N%wide(ss))),nq(narrow(N/wide(ss))),bound((924*s+99)/100),ymax(sqrti(W(17)*bound/64)),rt(s,ymax),neg(rt.normalize(modz(-Z(n2),ss))),yroots(ymax+1),ypar(ymax+1){
  assert(N>9&&N<(WW(1)<<136)&&s<=(1ULL<<34)&&s>=32&&prime(s));
  assert(gcd(U(WW(N%s).get_ui()),s)==1);
  lo=sqrt256(N/2);if(2*wide(lo)*wide(lo)<N)++lo;hi=narrow(N/wide(lo));assert(hi<ss&&s<lo);
  Shi=lo+hi;T=hi-lo;
  for(unsigned i=0;i<knots.size();++i){W t=T*i/16;WW d=4*N+wide(t)*wide(t);W si=sqrt256(d);if(wide(si)*wide(si)<d)++si;knots[i]={U(t*Q/si),narrow(4*N/wide(si))};}
  sort(knots.begin(),knots.end());
  for(U y=1;y<=ymax;++y){Root r=rt.at(y);W t=mul2(mul2(2*neg.r%ss,r.r,s,ss),neg.e+r.e?rt.g:1,s,ss);yroots[y]=t;ypar[y]=(neg.e+r.e)&1;}
 }
 Z support(U a,U b)const{
  U want=b*Q;
  auto it=lower_bound(knots.begin(),knots.end(),want,[&](auto k,U w){return a*k.first<w;});
  auto f=[&](auto k){Z loss=Z(want)-Z(a)*k.first;return Z(a)*Z(k.second)-(loss>0?(loss*Z(T)+Q-1)/Q:0);};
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
  W jr=mul2(yroots[y],rx.r,s,ss);assert(jr&&jr<ss);
#ifdef CHECK_DIRECTION
  assert(modz(Z(mul2(jr,jr,s,ss))+4*Z(n2)*x*y,ss)==0);
  assert(mul2(yroots[y],rx.r,s,ss)==narrow(wide(yroots[y])*wide(rx.r)%wide(ss)));
#endif
  Z A=Z(x)*y;
  U ac=y-x,bc=y+x;
  Z mn=Z(y)*Z(lo)-Z(x)*Z(x>0?hi:lo);
  Z mx=Z(y)*Z(hi)-Z(x)*Z(x>0?lo:hi);
  if(ac){mn=max(mn,ceilz(support(ac,bc),2));mx=min(mx,floorz(Z(ac)*Z(Shi)+Z(bc)*Z(T),2));}
  else{mn=max(mn,ceilz(-Z(bc)*Z(T),2));mx=min(mx,floorz(Z(bc)*Z(T),2));}
  if(mn>mx)return false;
  bool had=false;
  for(W r:{jr,ss-jr}){
   Z k0=ceilz(mn-Z(r),Z(ss)),k1=floorz(mx-Z(r),Z(ss));
   if(k0>k1)continue;
   ++st.progressions;
   Z J=Z(r)+Z(ss)*k0,h=floorz(J,s),rem=J-h*s;
   Z tail=2*h*rem*s+rem*rem+4*Z(n2)*A;assert(tail%Z(ss)==0);
   Z D=h*h+4*Z(nq)*A+tail/Z(ss),dD=2*J+Z(ss);
   U count=U(k1-k0+1);
#ifdef CHECK_DIRECTION
   for(U k:{U(0),count-1}){Z jx=J+Z(ss)*k,dk=D+Z(k)*dD+Z(ss)*k*(Z(k)-1);assert(signedwide(dk)*wide(ss)==signedwide(jx)*signedwide(jx)+4*N*signedwide(A));}
#endif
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
      if(p<Z(lo)||p>Z(hi)||q<Z(lo)||q>Z(hi))continue;
      if(wide(W(p))*wide(W(q))==N){st.sol=W(min(p,q));st.rows+=offset+bit+1;return true;}
     }
    }
   }
   st.rows+=count;
  }
  if(!had)++st.empty_directions;
  return false;
 }
 W run(unsigned worker,unsigned workers,Stats& st,atomic<bool>&found){
  disc_wheel::PhaseWheel wheel{Z(ss)};
  // Norm shells: fixed N-only short-first traversal. Avoid scanning the
  // inner ellipse a second time by emitting the two remaining x intervals.
  U inner=0;
  for(unsigned ring=1;ring<=DIRECTION_RINGS;++ring){
   U outer=U(W(bound)*ring/DIRECTION_RINGS);
   I ym=I(sqrti(W(17)*outer/64));
   I first=1+worker;
#ifdef AUDIT_DIRECTIONS
   if(const char*off=getenv("AUDIT_Y_START")){first=stoll(off)+worker;assert(first>=1&&first<=ym);}
#endif
#ifdef REVERSE_Y
   for(I y=ym-worker;y>=1;y-=workers){
#else
   for(I y=first;y<=ym;y+=workers){
#endif
    if(found.load(memory_order_relaxed))return 0;
    U rad=sqrti(W(17)*outer-64*W(y)*y);
    I xl=max(-y,I(ceilz(-Z(rad)-15*Z(y),17))),xh=min(y,I(floorz(Z(rad)-15*Z(y),17)));
    I il=xh+1,ih=xh;
    if(W(17)*inner>=64*W(y)*y){
     U rr=sqrti(W(17)*inner-64*W(y)*y);
     il=max(xl,I(ceilz(-Z(rr)-15*Z(y),17)));ih=min(xh,I(floorz(Z(rr)-15*Z(y),17)));
     if(il>ih)il=xh+1,ih=xh;
    }
    for(auto interval:{pair<I,I>{xl,min(xh,il-1)},pair<I,I>{max(xl,ih+1),xh}}){
#ifdef AUDIT_DIRECTIONS
     if(const char*off=getenv("AUDIT_X_START")){if(y==first)interval.first=max(interval.first,I(stoll(off)));}
#endif
     for(I x=interval.first;x<=interval.second;++x){
#ifdef AUDIT_DIRECTIONS
     if(st.visited>=AUDIT_DIRECTIONS)return 0;
#endif
     if(direction(x,y,st,wheel)){found.store(true,memory_order_relaxed);return st.sol;}
     }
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
 WW N=parse(argv[1]);U s=stoull(argv[2]);assert(s<=(1ULL<<34)&&s>=32&&prime(s));
 U g=gcd(U(WW(N%s).get_ui()),s);if(g>1){cout<<"FACTOR "<<g<<"\n";return 0;}
 Solver sv{N,s};auto setup=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 unsigned threads=argc==4?stoul(argv[3]):1;assert(threads>0&&threads<=64);
 vector<Stats> results(threads);vector<thread> pool;atomic<bool> found{false};
 for(unsigned i=0;i<threads;++i)pool.emplace_back([&,i]{sv.run(i,threads,results[i],found);});
 for(auto&t:pool)t.join();
 Stats r;for(auto&t:results){r.visited+=t.visited;r.primitive+=t.primitive;r.compatible+=t.compatible;r.progressions+=t.progressions;r.rows+=t.rows;r.blocks+=t.blocks;r.roots+=t.roots;r.empty_blocks+=t.empty_blocks;r.empty_directions+=t.empty_directions;r.nonshort+=t.nonshort;}
 W p=0;for(auto&t:results)if(t.sol){assert(!p||p==t.sol);p=t.sol;}
 cout<<(p?"FACTOR ":"UNKNOWN ")<<dec(p)<<" sec "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" setup "<<setup<<" directions "<<r.visited<<" primitive "<<r.primitive<<" compatible "<<r.compatible<<" progressions "<<r.progressions<<" rows "<<r.rows<<" roots "<<r.roots<<" blocks "<<r.blocks<<" empty_blocks "<<r.empty_blocks<<" empty_directions "<<r.empty_directions<<" bound "<<sv.bound<<" ymax "<<sv.ymax<<" nonshort "<<r.nonshort<<"\n";
}
