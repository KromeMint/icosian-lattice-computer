// Exact same-chart lift and addition-only quadratic row navigation.
// Tested finite width; no claim of improved general factoring complexity.
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <utility>
#include "discriminant_wheel.hpp"
using namespace std;
using U=uint64_t;using I=int64_t;using Z=__int128_t;using W=__uint128_t;
static W parse(const string&s){W n=0;for(char c:s){assert(c>='0'&&c<='9');n=n*10+c-'0';}return n;}
static U sqrtz(W n){U r=U(sqrt((long double)n));while(W(r)*r>n)--r;while(r<UINT64_MAX&&W(r+1)*(r+1)<=n)++r;return r;}
static I floorq(Z a,Z b){assert(b>0);Z q=a/b;if(a%b<0)--q;assert(q>=INT64_MIN&&q<=INT64_MAX);return I(q);}
static I ceilq(Z a,Z b){return -floorq(-a,b);}
static U inv(U a,U s){I r=s,v=a,x=0,y=1;while(v){I k=r/v,t=r-k*v;r=v;v=t;t=x-k*y;x=y;y=t;}assert(r==1);return (x%I(s)+s)%s;}
struct V{I x,y;};
static Z dot(V a,V b){return Z(a.x)*b.x+Z(a.y)*b.y;}
static Z det(V a,V b){return Z(a.x)*b.y-Z(a.y)*b.x;}
static pair<V,V> basis(U s,U beta){
 V a{1,I(beta)},b{0,I(s)};
 for(;;){
  if(dot(b,b)<dot(a,a))swap(a,b);
  Z n=dot(a,a),d=dot(a,b);
  I k=floorq(2*d+n,2*n);
  if(!k){assert(2*d>=-n&&2*d<=n);return {a,b};}
  b={b.x-k*a.x,b.y-k*a.y};
 }
}
static bool square_lane(Z D){
 if(D<0)return false;
 static const U mask=[](){U m=0;for(U i=0;i<64;++i)m|=1ULL<<(i*i%64);return m;}();
 return mask>>(U(D)&63)&1;
}
struct Solver{
 W N;U s,lo,hi,qlo,qhi;U visited=0,rows=0,roots=0,sol=0,blocks=0,wheel_hits=0;disc_wheel::Wheel wheel{Z(s)*s};
 bool chart(U a){
  U iv=inv(a,s),b=W(N%s)*iv%s;
  Z c=(Z(N)-Z(a)*b)/s;assert((Z(N)-Z(a)*b)%s==0);
  U alpha=W(c%s)*iv%s,beta=(s-U(W(b)*iv%s))%s;
  auto [u,v]=basis(s,beta);
  I xl=ceilq(Z(lo)-a,s),xh=floorq(Z(hi)-a,s),
    yl=ceilq(Z(qlo)-b,s),yh=floorq(Z(qhi)-b,s);
  if(xl>xh||yl>yh)return false;
  // Exact inverse bounds of the affine box, using its four corners.
  auto range=[&](V u,V v){
   Z d=det(u,v);assert(d==Z(s)||d==-Z(s));Z mn=0,mx=0;bool first=true;
   for(I x:{xl,xh})for(I y:{yl,yh}){
    Z k=det({x,y-I(alpha)},v)*(d>0?1:-1);
    if(first){mn=mx=k;first=false;}else{mn=min(mn,k);mx=max(mx,k);}
   }
   return pair<I,I>{ceilq(mn,s),floorq(mx,s)};
  };
  auto r=range(u,v),t=range(v,u);
  if(t.second-t.first<r.second-r.first){swap(u,v);r=t;}
  if(r.first>r.second)return false;
  const Z ss=Z(s)*s;
  Z P=Z(a)+Z(s)*r.first*u.x,Q=Z(b)+Z(s)*(Z(alpha)+Z(r.first)*u.y);
  Z A=Z(v.x)*v.y;
  Z bnum=P*v.y+Q*v.x,cnum=P*Q-Z(N);
  assert(bnum%s==0&&cnum%ss==0);
  Z B=bnum/s,C=cnum/ss;
  Z db=Z(u.x)*v.y+Z(u.y)*v.x;
  Z dc=(P*u.y+Q*u.x)/s+Z(u.x)*u.y;
  assert((P*u.y+Q*u.x)%s==0);
  Z ddc=2*Z(u.x)*u.y,D=B*B-4*A*C,dD=2*B*db+db*db-4*A*dc,ddD=2*db*db-4*A*ddc;
  auto accept=[&](I k,Z numerator,Z denom){
   assert(denom);if(numerator%denom)return false;Z j=numerator/denom;
   Z x=Z(k)*u.x+j*v.x,y=Z(alpha)+Z(k)*u.y+j*v.y;
   if(x<xl||x>xh||y<yl||y>yh)return false;
   Z p=Z(a)+Z(s)*x,q=Z(b)+Z(s)*y;
   if(p>0&&p<=q&&W(p)*W(q)==N){sol=U(p);return true;}return false;
  };
  assert(ddD==2*ss);
  if(!A){
   // Exactly linear row; no discriminant filter is required.
   for(I k=r.first;k<=r.second;++k){++rows;if(B&&accept(k,-C,B))return true;B+=db;C+=dc;dc+=ddc;}
   return false;
  }
  auto cursor=wheel.seed(D,dD);
  U count=U(r.second-r.first)+1;
  for(U offset=0;offset<count;offset+=64){
   ++blocks;U len=min<U>(64,count-offset),mask=wheel.mask(cursor);
   if(len<64)mask&=(U(1)<<len)-1;
#ifdef CHECK_WHEEL
   for(U j=0;j<len;++j){Z k=offset+j,dd=D+k*dD+ss*k*(k-1);assert(bool(mask>>j&1)==wheel.test(dd));}
#endif
   while(mask){
    U bit=__builtin_ctzll(mask);mask&=mask-1;++wheel_hits;
    Z k=offset+bit,dk=D+k*dD+ss*k*(k-1);
    if(dk<0)continue;
    Z bk=B+k*db;
#ifdef CHECK_WHEEL
    Z p=Z(a)+Z(s)*(Z(r.first)+k)*u.x,q=Z(b)+Z(s)*(Z(alpha)+(Z(r.first)+k)*u.y);
    Z ck=(p*q-Z(N))/ss;assert(bk==(p*v.y+q*v.x)/s&&dk==bk*bk-4*A*ck);
#endif
    ++roots;U z=sqrtz(W(dk));
    if(W(z)*z==W(dk)&&(accept(r.first+I(k),-bk+Z(z),2*A)||(z&&accept(r.first+I(k),-bk-Z(z),2*A)))){
      rows+=offset+bit+1;return true;
    }
   }
  }
  rows+=count;
  return false;
 }
 U run(){
  assert(N<(W(1)<<116)&&s<(1ULL<<29));
  U g=gcd(U(N%s),s);if(g>1)return g;
  hi=sqrtz(N);lo=sqrtz(N/2);if(W(2)*lo*lo<N)++lo;
  qlo=U((N+hi-1)/hi);qhi=U(N/lo);
  assert(W(s)*s>qhi&&s<lo);
  for(U a=1;a<s;++a)if(gcd(a,s)==1){++visited;if(chart(a))return sol;}
  return 0;
 }
};
int main(int argc,char**argv){
 if(argc!=3)return 2;
 auto start=chrono::steady_clock::now();
 Solver v{parse(argv[1]),stoull(argv[2])};
 U p=v.run();
 cout<<(p?"FACTOR ":"UNKNOWN ")<<p<<" sec "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" charts "<<v.visited<<" rows "<<v.rows<<" roots "<<v.roots<<" blocks "<<v.blocks<<" wheel_hits "<<v.wheel_hits<<"\n";
}
