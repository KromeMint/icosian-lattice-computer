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
static I dot(V a,V b){return a.x*b.x+a.y*b.y;}
static I det(V a,V b){return a.x*b.y-a.y*b.x;}
static I f64(I a,I b){assert(b>0);I q=a/b;if(a%b<0)--q;return q;}
static I c64(I a,I b){return -f64(-a,b);}
static pair<V,V> basis(U s,U beta){
 V a{1,I(beta)},b{0,I(s)};
 for(;;){
  if(dot(b,b)<dot(a,a))swap(a,b);
  I n=dot(a,a),d=dot(a,b);
  I k=f64(2*d+n,2*n);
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
 U ss64=0,n2=0,ns=0,Slo=0,Shi=0,Dlo=0,Dhi=0,qlf=0,qhf=0,rl=0,rh=0;I nquot=0;
 bool chart(U a,U iv){
  U b=ns*iv%s;
  I cm=I(n2)-I(a*b);assert(cm%I(s)==0);if(cm<0)cm+=ss64;
  U alpha=U(cm/s)*iv%s,beta=(s-b*iv%s)%s;
#ifdef CHECK_CHART
  assert(iv==inv(a,s));
  assert(alpha==W((Z(N)-Z(a)*b)/s%s)*iv%s);
#endif
  auto [u,v]=basis(s,beta);
  I xl=c64(I(lo)-I(a),s),xh=f64(I(hi)-I(a),s),
    yl=c64(I(qlo)-I(b),s),yh=f64(I(qhi)-I(b),s);
  if(xl>xh||yl>yh)return false;
  auto range=[&](V u,V v){
   I d=det(u,v),sg=d>0?1:-1;assert(d==I(s)||d==-I(s));
   I ca=sg*v.y,cb=-sg*v.x;
   I mn=ca*(ca>0?xl:xh)+cb*((cb>0?yl:yh)-I(alpha));
   I mx=ca*(ca>0?xh:xl)+cb*((cb>0?yh:yl)-I(alpha));
   return pair<I,I>{c64(mn,s),f64(mx,s)};
  };
  auto geom=[&](V u,V v){
    auto box=range(u,v);
    I sign=det(u,v)>0?1:-1,aa=sign*v.y,bb=-sign*v.x;
    Z cc=-Z(aa)*a-Z(bb)*(Z(b)+Z(s)*alpha);
    // 2*s^2*k=(aa+bb)*(p+q)+(bb-aa)*(q-p)+2*cc.
    I ac=aa+bb,bc=bb-aa;
    Z mn=Z(ac)*(ac>0?Slo:Shi)+Z(bc)*(bc>0?Dlo:Dhi)+2*cc;
    Z mx=Z(ac)*(ac>0?Shi:Slo)+Z(bc)*(bc>0?Dhi:Dlo)+2*cc;
    pair<I,I> d{ceilq(mn,2*Z(ss64)),floorq(mx,2*Z(ss64))};
    box.first=max(box.first,d.first);box.second=min(box.second,d.second);
#ifdef CURVE_EXACT
    if(box.first<=box.second){
      I kl=INT64_MAX,kh=INT64_MIN;
      auto eval=[&](U p,U q,U rem){
        Z base=Z(aa)*p+Z(bb)*q+cc;
        I k=floorq(base,ss64);
        Z frac=(base-Z(k)*ss64)*p+Z(bb)*rem,den=Z(ss64)*p;
        I carry=frac<0?-1:frac>=den?1:0;
        I floor=k+carry,ceil=floor+(frac!=Z(carry)*den);
        kl=min(kl,ceil);kh=max(kh,floor);
      };
      eval(lo,qlf,rl);eval(hi,qhf,rh);
      if((aa>0&&bb>0)||(aa<0&&bb<0)){
        U va=aa>0?aa:-aa,vb=bb>0?bb:-bb;
        if(2*vb>=va&&vb<=va){
          W p2=(N/va)*vb+((N%va)*vb)/va;
          U pc=sqrtz(p2);
          for(U p:{pc,pc+1})if(lo<p&&p<hi)eval(p,U(N/p),U(N%p));
        }
      }
      box.first=max(box.first,kl);box.second=min(box.second,kh);
    }
#endif
    return box;
  };
  auto r=geom(u,v),t=geom(v,u);
  if(t.second-t.first<r.second-r.first){swap(u,v);r=t;}
  if(r.first>r.second)return false;
  const Z ss=ss64;
  I x0=r.first*u.x,y0=I(alpha)+r.first*u.y;
  I A=v.x*v.y;
  I lin=I(a)*v.y+I(b)*v.x;assert(lin%I(s)==0);
  I cc=I(a)*y0+I(b)*x0+(I(a*b)-I(n2))/I(s);assert(cc%I(s)==0);
  Z B=lin/I(s)+x0*v.y+y0*v.x,C=x0*y0+cc/I(s)-nquot;
  Z db=I(u.x)*v.y+I(u.y)*v.x;
  I dl=I(a)*u.y+I(b)*u.x;assert(dl%I(s)==0);
  Z dc=dl/I(s)+x0*u.y+y0*u.x+u.x*u.y;
  Z ddc=2*Z(u.x)*u.y,D=B*B-4*Z(A)*C,dD=2*B*db+db*db-4*Z(A)*dc,ddD=2*db*db-4*Z(A)*ddc;
#ifdef CHECK_CHART
  Z P=Z(a)+Z(s)*x0,Q=Z(b)+Z(s)*y0;
  assert(B==(P*v.y+Q*v.x)/s&&C==(P*Q-Z(N))/ss&&dc==(P*u.y+Q*u.x)/s+Z(u.x)*u.y);
#endif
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
  U count=U(r.second-r.first)+1;
#ifndef CHECK_WHEEL
  if(count<=12){
   for(I k=r.first;k<=r.second;++k){
    ++rows;
    if(square_lane(D)){++roots;U z=sqrtz(W(D));if(W(z)*z==W(D)&&(accept(k,-B+Z(z),2*A)||(z&&accept(k,-B-Z(z),2*A))))return true;}
    B+=db;D+=dD;dD+=ddD;
   }
   return false;
  }
#endif
  auto cursor=wheel.seed(D,dD);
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
    Z ck=(p*q-Z(N))/ss;assert(bk==(p*v.y+q*v.x)/s&&dk==bk*bk-4*Z(A)*ck);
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
  ss64=s*s;n2=U(N%ss64);ns=n2%s;nquot=I(N/ss64);
  Slo=sqrtz(4*N);if(W(Slo)*Slo<4*N)++Slo;
  Shi=lo+qhi;Dlo=qlo-hi;Dhi=qhi-lo;
  qlf=qhi;rl=N%lo;qhf=N/hi;rh=N%hi;
  vector<U> ps;U v=s;for(U p=2;p*p<=v;++p)if(v%p==0){ps.push_back(p);do v/=p;while(v%p==0);}if(v>1)ps.push_back(v);
  constexpr U CHUNK=4096;
  vector<unsigned char> unit(CHUNK);vector<pair<U,U>> pairs;pairs.reserve(CHUNK);
  for(U start=1;start<s;start+=CHUNK){
   U len=min(CHUNK,s-start);fill(unit.begin(),unit.begin()+len,1);
   for(U p:ps)for(U j=(p-start%p)%p;j<len;j+=p)unit[j]=0;
   pairs.clear();U prod=1;
   for(U j=0;j<len;++j)if(unit[j]){
    U a=start+j;
#ifdef CHECK_CHART
    assert(gcd(a,s)==1);
#endif
    pairs.push_back({a,prod});prod=prod*a%s;
   }
   U iv=inv(prod,s);
   for(size_t i=pairs.size();i-->0;){auto&r=pairs[i];U prev=iv*r.second%s;iv=iv*r.first%s;r.second=prev;}
   assert(iv==1);
   for(auto [a,r]:pairs){++visited;if(chart(a,r))return sol;}
  }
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
