// Exact same-chart lift and addition-only quadratic row navigation.
// Tested finite width; no claim of improved general factoring complexity.
#include <algorithm>
#include <atomic>
#include <memory>
#include <thread>
#include <tuple>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <string>
#include <utility>
#include "discriminant_phase_wheel.hpp"
#include "residue_chart_orbits.hpp"
#if defined(CHECK_CHART) || defined(CHECK_WHEEL)
#include <gmpxx.h>
#endif
#ifndef SUPPORT_STEPS
#define SUPPORT_STEPS 16
#endif
static_assert(SUPPORT_STEPS>=1&&SUPPORT_STEPS<=256);
using namespace std;
using U=uint64_t;using I=int64_t;using Z=__int128_t;using W=__uint128_t;
#if defined(CHECK_CHART) || defined(CHECK_WHEEL)
static mpz_class audit_int(Z z){
 W t=z<0?W(-z):W(z);U parts[2]={U(t),U(t>>64)};
 mpz_class r;mpz_import(r.get_mpz_t(),2,-1,sizeof(U),0,0,parts);if(z<0)r=-r;return r;
}
#endif
static W parse(const string&s){W n=0;for(char c:s){assert(c>='0'&&c<='9');assert(n<=((W(1)<<125)-1-(c-'0'))/10);n=n*10+c-'0';}return n;}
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
  I k=d/n,r=d-k*n;
  if(r>0&&r>=n-r)++k;
  else if(r<0&&-r>n+r)--k;
  if(!k){assert(Z(2)*d>=-Z(n)&&Z(2)*d<=n);return {a,b};}
  b={b.x-k*a.x,b.y-k*a.y};
 }
}
// The linear isomorphism (x,y)->(x-y,w(x+y)) preserves the
// original integer lattice under unimodular row operations.
#if defined(SUPPORT_CLIP) && !defined(REFLECTED)
#error "Support clipping requires symmetric reflection"
#endif
#if defined(REFLECTED) && defined(CURVE_EXACT)
#error "Exact one-branch clipping must not be combined with reflection"
#endif
#ifndef TANGENT_WEIGHT
#define TANGENT_WEIGHT 4
#endif
static Z tangent_dot(V a,V b){
 return Z(a.x-a.y)*(b.x-b.y)+Z(TANGENT_WEIGHT*TANGENT_WEIGHT)*(a.x+a.y)*(b.x+b.y);
}
static pair<V,V> tangent_basis(U s,U beta){
#if TANGENT_WEIGHT <= 4
 if(s<=720000000ULL){
 // For s <= 720000000 and w <= 4, both initial squared
 // transformed norms are <= (w^2+1)*s^2 < 2^63. Reduction cannot increase them.
 constexpr I w=TANGENT_WEIGHT;
 V a{1-I(beta),w*(1+I(beta))},b{-I(s),w*I(s)};
 auto back=[](V v){assert(v.y%w==0);I t=v.y/w;assert((t-v.x)%2==0);return V{(t+v.x)/2,(t-v.x)/2};};
 for(;;){
  I n=dot(a,a),bn=dot(b,b);
  if(bn<n){swap(a,b);n=bn;}
  I d=dot(a,b),k=d/n,r=d-k*n;
  // nearest integer, ties toward positive infinity
  if(r>0&&r>=n-r)++k;
  else if(r<0&&-r>n+r)--k;
  if(!k)return {back(a),back(b)};
  b={b.x-k*a.x,b.y-k*a.y};
 }
 }
#endif
 V a{1,I(beta)},b{0,I(s)};
 for(;;){
  Z n=tangent_dot(a,a),bn=tangent_dot(b,b);
  if(bn<n){swap(a,b);n=bn;}
  Z d=tangent_dot(a,b);
  I k=floorq(2*d+n,2*n);
  if(!k)return {a,b};
  b={b.x-k*a.x,b.y-k*a.y};
 }
}
static bool bounded(V a,U s){
 return abs(a.x)<=I(s)&&abs(a.y)<=I(s);
}
static bool square_lane(Z D){
 if(D<0)return false;
 static const U mask=[](){U m=0;for(U i=0;i<64;++i)m|=1ULL<<(i*i%64);return m;}();
 return mask>>(U(D)&63)&1;
}
#ifndef CACHE_LOG
#define CACHE_LOG 25
#endif
struct Frame{V v;Z lo,hi;};
struct FrameCache{
 struct Slot{atomic<U> key{0};I x,y;Z lo,hi;};
 static constexpr U size=1ULL<<CACHE_LOG,mask=size-1,busy=1ULL<<63;
 unique_ptr<Slot[]> slots{new Slot[size]};
 static U mix(U x){x^=x>>30;x*=0xbf58476d1ce4e5b9ULL;x^=x>>27;x*=0x94d049bb133111ebULL;return x^(x>>31);}
 template<class Build> Frame get(U beta,Build build,U&hits,U&overflow){
  U wanted=beta+1,h=mix(beta)&mask;
  for(unsigned j=0;j<64;++j){
   Slot&sl=slots[(h+j)&mask];U tag=sl.key.load(memory_order_acquire);
   if(tag==(wanted|busy)){do{tag=sl.key.load(memory_order_acquire);}while(tag==(wanted|busy));}
   if(tag==wanted){++hits;return {{sl.x,sl.y},sl.lo,sl.hi};}
   if(!tag){
    U expected=0;if(!sl.key.compare_exchange_strong(expected,wanted|busy,memory_order_acq_rel)){--j;continue;}
    Frame f=build();sl.x=f.v.x;sl.y=f.v.y;sl.lo=f.lo;sl.hi=f.hi;sl.key.store(wanted,memory_order_release);return f;
   }
  }
  ++overflow;return build();
 }
};
struct Solver{
 W N;U s,lo,hi,qlo,qhi;U visited=0,rows=0,roots=0,sol=0,blocks=0,wheel_hits=0,fallbacks=0,empty_blocks=0,phase_empty_charts=0,phase_hits=0,support_trimmed=0,support_empty=0,short_dir=0,groups=0,basis_builds=0,orbit_members=0,projected_groups=0,projection_fallback=0,unique_progressions=0,duplicate_progressions=0,cache_hits=0,cache_overflow=0;FrameCache* cache=nullptr;U ivN=0;disc_wheel::PhaseWheel wheel{Z(s)*s};
 U ss64=0,n2=0,ns=0,Slo=0,Shi=0,qlf=0,qhf=0,rl=0,rh=0;I Dlo=0,Dhi=0,nquot=0;U canonical=0;
 static constexpr U SCALE=1ULL<<24;
 struct Knot{U slope,intercept;};
 std::array<Knot,SUPPORT_STEPS+1> support{};
 void prepare_support(){
  for(unsigned i=0;i<=SUPPORT_STEPS;++i){
   U t=U(W(Dhi)*i/SUPPORT_STEPS);
   W z=4*N+W(t)*t;U si=sqrtz(z);if(W(si)*si<z)++si;
   support[i]={U(W(t)*SCALE/si),U(4*N/si)};
  }
  std::sort(support.begin(),support.end(),[](Knot a,Knot b){return a.slope<b.slope;});
 }
 Z support_lower(U a,U b)const{
  assert(a);
  U want=b*SCALE;
  auto it=lower_bound(support.begin(),support.end(),want,[&](const Knot&k,U w){return a*k.slope<w;});
  auto eval=[&](const Knot&k){
   Z loss=Z(want)-Z(a)*k.slope;
   return Z(a)*k.intercept-(loss>0?(loss*Dhi+SCALE-1)/SCALE:0);
  };
  Z low=-(Z(1)<<126);
  if(it!=support.end())low=eval(*it);
  if(it!=support.begin())low=max(low,eval(*prev(it)));
  return low;
 }
 pair<I,I> support_clip(V u,V v,U a,U b,U alpha,pair<I,I> r)const{
  if(r.first>r.second)return r;
  I sign=det(u,v)>0?1:-1,aa=sign*v.y,bb=-sign*v.x;
  Z cc=-Z(aa)*a-Z(bb)*(Z(b)+Z(s)*alpha);
  I ac=aa+bb,bc=bb-aa;if(!ac)return r;
  Z lower=support_lower(abs(ac),abs(bc));
  if(ac>0)r.first=max(r.first,ceilq(lower+2*cc,2*Z(ss64)));
  else r.second=min(r.second,floorq(-lower+2*cc,2*Z(ss64)));
  return r;
 }

 bool chart(U a,U iv,const pair<V,V>* transported=nullptr){
  U b=ns*iv%s;
#ifdef REFLECTED
  if(a>b)return false;
#endif
  ++canonical;
  I cm=I(n2)-I(a*b);assert(cm%I(s)==0);if(cm<0)cm+=ss64;
  U alpha=U(cm/s)*iv%s,beta=(s-b*iv%s)%s;
#ifdef CHECK_CHART
  assert(iv==inv(a,s));
  assert(alpha==W((Z(N)-Z(a)*b)/s%s)*iv%s);
#endif
  V u,v;
  if(transported){tie(u,v)=*transported;
#ifdef CHECK_CHART
   assert((Z(b)*u.x+Z(a)*u.y)%s==0&&(Z(b)*v.x+Z(a)*v.y)%s==0);
   assert(abs(det(u,v))==I(s));
#endif
  }else{++basis_builds;
#if TANGENT_WEIGHT > 1
   tie(u,v)=tangent_basis(s,beta);
#else
   tie(u,v)=basis(s,beta);
#endif
  }
  if(!bounded(u,s)||!bounded(v,s)){tie(u,v)=basis(s,beta);++fallbacks;++basis_builds;}
#ifdef REFLECTED
  I xl=c64(I(lo)-I(a),s),xh=f64(I(qhi)-I(a),s),
    yl=c64(I(lo)-I(b),s),yh=f64(I(qhi)-I(b),s);
#else
  I xl=c64(I(lo)-I(a),s),xh=f64(I(hi)-I(a),s),
    yl=c64(I(qlo)-I(b),s),yh=f64(I(qhi)-I(b),s);
#endif
  if(xl>xh||yl>yh)return false;
  auto range=[&](V u,V v){
   I d=det(u,v),sg=d>0?1:-1;assert(d==I(s)||d==-I(s));
   I ca=sg*v.y,cb=-sg*v.x;
   Z mn=Z(ca)*(ca>0?xl:xh)+Z(cb)*((cb>0?yl:yh)-I(alpha));
   Z mx=Z(ca)*(ca>0?xh:xl)+Z(cb)*((cb>0?yh:yl)-I(alpha));
   return pair<I,I>{ceilq(mn,s),floorq(mx,s)};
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
  auto orientation=[&](){
    auto r=geom(u,v),t=geom(v,u);
    if(t.second-t.first<r.second-r.first){swap(u,v);r=t;}
    // Short row direction bounds the discriminant independently of the
    // arbitrary affine origin. Weighted reduction may choose a long v;
    // switch axes, or use the Euclidean pair, rather than discard a chart.
    auto shortv=[&](V w){return U(abs(w.x))+U(abs(w.y))<=s/2;};
    if(!shortv(v)){
      ++short_dir;
      if(!shortv(u)){tie(u,v)=basis(s,beta);++basis_builds;}
      if(!shortv(v))swap(u,v);
      assert(shortv(v));r=geom(u,v);
    }
    return r;
  };
  auto r=orientation();
  if(r.first>r.second)return false;
#ifdef SUPPORT_CLIP
  U oldcount=U(r.second-r.first)+1;
  r=support_clip(u,v,a,b,alpha,r);
  support_trimmed+=oldcount-(r.first>r.second?0:U(r.second-r.first)+1);
  if(r.first>r.second){++support_empty;return false;}
#endif
  // Fixed-width certificate: row origins at both ends of the clipped interval.
  auto safe=[&](I k){
    Z x=Z(k)*u.x,y=Z(alpha)+Z(k)*u.y;
    return -2*Z(s)<=x&&x<=2*Z(s)&&-3*Z(s)<=y&&y<=3*Z(s);
  };
  if(!safe(r.first)||!safe(r.second)){
    tie(u,v)=basis(s,beta);++fallbacks;++basis_builds;r=orientation();
#ifdef SUPPORT_CLIP
    r=support_clip(u,v,a,b,alpha,r);
#endif
    if(r.first>r.second)return false;
    assert(safe(r.first)&&safe(r.second));
  }
  const Z ss=ss64;
  Z x0=Z(r.first)*u.x,y0=Z(alpha)+Z(r.first)*u.y;
  Z A=Z(v.x)*v.y;
  Z lin=Z(a)*v.y+Z(b)*v.x;assert(lin%I(s)==0);
  Z cc=Z(a)*y0+Z(b)*x0+(Z(a)*b-n2)/s;assert(cc%I(s)==0);
  Z B=lin/I(s)+x0*v.y+y0*v.x,C=x0*y0+cc/I(s)-nquot;
  Z db=Z(u.x)*v.y+Z(u.y)*v.x;
  Z dl=Z(a)*u.y+Z(b)*u.x;assert(dl%I(s)==0);
  Z dc=dl/I(s)+x0*u.y+y0*u.x+Z(u.x)*u.y;
  Z ddc=2*Z(u.x)*u.y;
  // The determinant projection J=P*v.y-Q*v.x is invariant along j.
  // Decompose J=s*h+rem and N=s^2*nquot+n2 BEFORE squaring.
  // A short row direction guarantees the partial products fit signed 128.
  Z J=Z(a)*v.y-Z(b)*v.x+Z(s)*(x0*v.y-y0*v.x);
  Z h=J/s,rem=J%s;if(rem<0){--h;rem+=s;}
  Z tail=2*h*rem*s+rem*rem+4*Z(n2)*A;assert(tail%ss==0);
  Z D=h*h+4*Z(nquot)*A+tail/ss;
  Z dD=2*(det(u,v)>0?J:-J)+ss,ddD=2*ss;
#ifdef CHECK_CHART
  mpz_class P=a+audit_int(s)*audit_int(x0),Q=b+audit_int(s)*audit_int(y0);
  assert(audit_int(B)==(P*v.y+Q*v.x)/s&&audit_int(C)==(P*Q-audit_int(N))/audit_int(ss));
  assert(audit_int(D)==audit_int(B)*audit_int(B)-4*audit_int(A)*audit_int(C));
  assert(audit_int(dD)==2*audit_int(B)*audit_int(db)+audit_int(db)*audit_int(db)-4*audit_int(A)*audit_int(dc));
#endif
  auto accept=[&](I k,Z numerator,Z denom){
   assert(denom);if(numerator%denom)return false;Z j=numerator/denom;
   Z x=Z(k)*u.x+j*v.x,y=Z(alpha)+Z(k)*u.y+j*v.y;
   if(x<xl||x>xh||y<yl||y>yh)return false;
   Z p=Z(a)+Z(s)*x,q=Z(b)+Z(s)*y;
   if(p>0&&q>0&&W(p)*W(q)==N){sol=U(min(p,q));return true;}return false;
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
  bool compatible=false;
  for(U offset=0;offset<count;offset+=64){
   ++blocks;U len=min<U>(64,count-offset),mask=wheel.mask(cursor);
   if(len<64)mask&=(U(1)<<len)-1;
   if(!mask)++empty_blocks;else compatible=true;
#ifdef CHECK_WHEEL
   for(U j=0;j<len;++j){Z k=offset+j,dd=D+k*dD+ss*k*(k-1);assert(bool(mask>>j&1)==wheel.test(dd));}
#endif
   while(mask){
    U bit=__builtin_ctzll(mask);mask&=mask-1;++wheel_hits;
    Z k=offset+bit,dk=D+k*dD+ss*k*(k-1);
    if(dk<0)continue;
    Z bk=B+k*db;
#ifdef CHECK_WHEEL
    mpz_class p=a+audit_int(s)*(audit_int(r.first)+audit_int(k))*u.x,q=b+audit_int(s)*(audit_int(alpha)+(audit_int(r.first)+audit_int(k))*u.y);
    mpz_class ck=(p*q-audit_int(N))/audit_int(ss);
    assert(audit_int(bk)==(p*v.y+q*v.x)/s&&audit_int(dk)==audit_int(bk)*audit_int(bk)-4*audit_int(A)*ck);
#endif
    ++roots;U z=sqrtz(W(dk));
    if(W(z)*z==W(dk)&&(accept(r.first+I(k),-bk+Z(z),2*A)||(z&&accept(r.first+I(k),-bk-Z(z),2*A)))){
      rows+=offset+bit+1;return true;
    }
   }
  }
  rows+=count;
  if(!compatible)++phase_empty_charts;
  return false;
 }
 // J projection depends only on the row direction, not on a chart origin.
 pair<Z,Z> projection_wide(V&v)const{
  if(v.y-v.x<0){v.x=-v.x;v.y=-v.y;}
  U ac=U(v.y-v.x),bc=U(abs(v.y+v.x));
  Z mn=Z(v.y)*(v.y>0?lo:qhi)-Z(v.x)*(v.x>0?qhi:lo);
  Z mx=Z(v.y)*(v.y>0?qhi:lo)-Z(v.x)*(v.x>0?lo:qhi);
  auto fl=[](Z n,Z d){Z q=n/d;if(n%d<0)--q;return q;};
  auto ce=[&](Z n,Z d){return -fl(-n,d);};
  if(ac){mn=max(mn,ce(support_lower(ac,bc),2));mx=min(mx,fl(Z(ac)*Shi+Z(bc)*Dhi,2));}
  else{mn=max(mn,ce(-Z(bc)*Dhi,2));mx=min(mx,fl(Z(bc)*Dhi,2));}
  return {mn,mx};
 }
 bool project_group(U a,U b,U iv,const chart_orbits::Orbits&orbits,pair<V,V> uv){
  V u=uv.first,v=uv.second;
  auto shortv=[&](V w){return w.x&&w.y&&U(abs(w.x))+U(abs(w.y))<=s/2;};
  if(!shortv(u)&&!shortv(v))return false;
  auto r=projection_wide(v),t=projection_wide(u);
  if(!shortv(v)||(shortv(u)&&t.second-t.first<r.second-r.first)){v=u;r=t;}
  assert(shortv(v));++projected_groups;
  if(r.first>r.second)return false;
  const Z ss=ss64,A=Z(v.x)*v.y;
  auto modss=[&](Z z){Z t=z%ss;if(t<0)t+=ss;return U(t);};
  // Convert *all* square-unity chart translates into J phase residues.
  // No orientation-dependent alpha or basis is carried into the scan.
  vector<U> residues;residues.reserve(orbits.all.size());
  for(U z:orbits.all){
   U aa=z*a%s,bb=z*b%s,inv_a=z*iv%s;
   I cm=I(n2)-I(aa*bb);assert(cm%I(s)==0);if(cm<0)cm+=ss64;
   U alpha=U(cm/s)*inv_a%s;
   U jr=modss(Z(aa)*v.y-Z(bb)*v.x-Z(s)*alpha*v.x);
#ifdef CHECK_CHART
   assert((Z(aa)*v.y+Z(bb)*v.x)%s==0);
   mpz_class j=audit_int(jr);
   assert((j*j+4*audit_int(N)*audit_int(A))%audit_int(ss)==0);
#endif
   residues.push_back(jr);
  }
  sort(residues.begin(),residues.end());
  auto last=unique(residues.begin(),residues.end());duplicate_progressions+=residues.end()-last;residues.erase(last,residues.end());
  for(U jr:residues)if(scan_frame(v,r,jr))return true;
  return false;
 }
 bool scan_frame(V v,pair<Z,Z> r,U jr){
  const Z ss=ss64,A=Z(v.x)*v.y;
   I k0=ceilq(r.first-jr,ss),k1=floorq(r.second-jr,ss);if(k0>k1)return false;
   ++unique_progressions;
   Z J=Z(jr)+Z(k0)*ss,h=J/s,rm=J%s;if(rm<0){--h;rm+=s;}
   Z tail=2*h*rm*s+rm*rm+4*Z(n2)*A;assert(tail%ss==0);
   Z D=h*h+4*Z(nquot)*A+tail/ss,dD=2*J+ss;
   U count=U(k1-k0+1);
   auto cursor=wheel.seed(D,dD);
   bool compatible=false;
   for(U off=0;off<count;off+=64){
    ++blocks;U len=min<U>(64,count-off),mask=wheel.mask(cursor);
    if(len<64)mask&=(U(1)<<len)-1;
    if(!mask)++empty_blocks;else compatible=true;
#ifdef CHECK_WHEEL
    for(U j=0;j<len;++j){Z k=off+j,d=D+k*dD+ss*k*(k-1);assert(bool(mask>>j&1)==wheel.test(d));}
#endif
    while(mask){
     U bit=__builtin_ctzll(mask);mask&=mask-1;++wheel_hits;
     Z k=off+bit,dk=D+k*dD+ss*k*(k-1);if(dk<0)continue;
     Z j=J+ss*k;
#ifdef CHECK_WHEEL
     assert(audit_int(dk)*audit_int(ss)==audit_int(j)*audit_int(j)+4*audit_int(N)*audit_int(A));
#endif
     ++roots;U z=sqrtz(W(dk));if(W(z)*z!=W(dk))continue;
     for(Z zz:{Z(z),-Z(z)}){
      Z pn=j+Z(s)*zz,qn=Z(s)*zz-j;
      if(pn%(2*v.y)||qn%(2*v.x))continue;
      Z p=pn/(2*v.y),q=qn/(2*v.x);
      if(p<lo||p>qhi||q<lo||q>qhi)continue;
      if(W(p)*W(q)==N){sol=U(min(p,q));rows+=off+bit+1;return true;}
     }
    }
   }
   rows+=count;if(!compatible)++phase_empty_charts;
  return false;
 }
 Frame build_frame(U beta){
  ++basis_builds;
  auto [u,v]=tangent_basis(s,beta);
  if(!bounded(u,s)||!bounded(v,s)){tie(u,v)=basis(s,beta);++basis_builds;++fallbacks;}
  auto shortv=[&](V w){return w.x&&w.y&&U(abs(w.x))+U(abs(w.y))<=s/2;};
  if(!shortv(u)&&!shortv(v))return {{0,0},0,-1};
#ifdef FAST_ORIENTATION
  // Cheap conservative width comparison; any admissible direction is exact.
  auto width=[&](V w){return Z(abs(w.y-w.x))*(Shi-Slo)+2*Z(abs(w.y+w.x))*Dhi;};
  if(!shortv(v)||(shortv(u)&&width(u)<width(v)))v=u;
  auto r=projection_wide(v);
#else
  auto r=projection_wide(v),t=projection_wide(u);
  if(!shortv(v)||(shortv(u)&&t.second-t.first<r.second-r.first)){v=u;r=t;}
#endif
  return {v,r.first,r.second};
 }
 bool project_one(U a,U iv){
  U b=ns*iv%s;if(a>b)return false;
  U beta=(s-b*iv%s)%s,beta_inv=(s-(a*a%s)*ivN%s)%s;
  U key=min(beta,beta_inv);
  auto build=[&](){return build_frame(key);};
  Frame f=cache?cache->get(key,build,cache_hits,cache_overflow):build();
  if(!f.v.x||!f.v.y){++projection_fallback;return chart(a,iv);}
  ++canonical;
  if(f.lo>f.hi)return false;
  if(key!=beta){iv=a*ivN%s;swap(a,b);}
  I cm=I(n2)-I(a*b);assert(cm%I(s)==0);if(cm<0)cm+=ss64;
  U alpha=U(cm/s)*iv%s;
  V v=f.v;
#ifdef FAST_RESIDUE
  I j0=I(a)*v.y-I(b)*v.x,q=j0/I(s),rem=j0%I(s);if(rem<0){--q;rem+=s;}
  I top=(q-I(alpha)*v.x)%I(s);if(top<0)top+=s;
  U jr=U(top)*s+U(rem);
#else
  Z jr=Z(a)*v.y-Z(b)*v.x-Z(s)*alpha*v.x; jr%=Z(ss64);if(jr<0)jr+=ss64;
#endif
#ifdef CHECK_CHART
  assert((Z(a)*v.y+Z(b)*v.x)%s==0);
  mpz_class j=audit_int(jr);
  assert((j*j+4*audit_int(N)*v.x*v.y)%audit_int(ss64)==0);
#endif
  return scan_frame(v,{f.lo,f.hi},U(jr));
 }
 U run(unsigned worker=0,unsigned workers=1,atomic<U>*found=nullptr){
  assert(N>9&&N<(W(1)<<125)&&s<=3000000000ULL&&s>=32);
  hi=sqrtz(N);lo=sqrtz(N/2);if(W(2)*lo*lo<N)++lo;
  qlo=U((N+hi-1)/hi);qhi=U(N/lo);
  assert(W(s)*s>qhi&&s<lo);
  U g=gcd(U(N%s),s);if(g>1)return g;
  ss64=s*s;n2=U(N%ss64);ns=n2%s;nquot=I(N/ss64);ivN=inv(ns,s);
  Slo=sqrtz(4*N);if(W(Slo)*Slo<4*N)++Slo;
  Shi=lo+qhi;Dlo=qlo-hi;Dhi=qhi-lo;
#ifdef REFLECTED
  Dlo=-Dhi;
#ifdef SUPPORT_CLIP
  prepare_support();
#endif
#endif
  qlf=qhi;rl=N%lo;qhf=N/hi;rh=N%hi;
#ifdef ORBIT_TRANSPORT
  chart_orbits::Orbits orbits{s};U ivN=inv(ns,s);
  vector<chart_orbits::Orbits::Member> members;members.reserve(orbits.all.size());
#endif
  vector<U> ps;U v=s;for(U p=2;p*p<=v;++p)if(v%p==0){ps.push_back(p);do v/=p;while(v%p==0);}if(v>1)ps.push_back(v);
  constexpr U CHUNK=4096;
  vector<unsigned char> unit(CHUNK);vector<pair<U,U>> pairs;pairs.reserve(CHUNK);
  U base_start=1;
#ifdef AUDIT_CHARTS
  if(const char* e=getenv("AUDIT_OFFSET")){base_start=stoull(e);assert(base_start>0&&base_start<s);}
#endif
  for(U start=base_start+worker*CHUNK;start<s;start+=workers*CHUNK){
   if(found&&found->load(memory_order_relaxed))return 0;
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
   for(auto [a,r]:pairs){
#ifdef AUDIT_CHARTS
    if(visited>=AUDIT_CHARTS)return 0;
#endif
    ++visited;
#ifdef ORBIT_TRANSPORT
    U b=ns*r%s;
    if(!orbits.representative(a,b))continue;
    ++groups;
    orbits.members(a,b,r,a*ivN%s,members);
    U beta=(s-b*r%s)%s;
    pair<V,V> uv=tangent_basis(s,beta);++basis_builds;
    if(!bounded(uv.first,s)||!bounded(uv.second,s)){uv=basis(s,beta);++basis_builds;++fallbacks;}
#ifdef PROJECT_ORBITS
    if((uv.first.x&&uv.first.y&&U(abs(uv.first.x))+U(abs(uv.first.y))<=s/2)||(uv.second.x&&uv.second.y&&U(abs(uv.second.x))+U(abs(uv.second.y))<=s/2)){
     canonical+=members.size();orbit_members+=members.size();
     if(project_group(a,b,r,orbits,uv))return sol;
     continue;
    }
    ++projection_fallback;
#endif
    for(auto c:members){
     auto pair=uv;
     if(c.swap_axes){swap(pair.first.x,pair.first.y);swap(pair.second.x,pair.second.y);}
     ++orbit_members;
     if(chart(c.a,c.iv,&pair))return sol;
    }
#else
    if(project_one(a,r))return sol;
#endif
   }
  }
  return 0;
 }
};
int main(int argc,char**argv){
 if(argc!=3&&argc!=4)return 2;
 auto start=chrono::steady_clock::now();
 Solver v{parse(argv[1]),stoull(argv[2])};
 unsigned threads=argc==4?stoul(argv[3]):1;assert(threads>0&&threads<=64);
 unique_ptr<FrameCache> shared;
#ifdef USE_CACHE
 shared=make_unique<FrameCache>();v.cache=shared.get();
#endif
 U p=0;
 if(threads==1)p=v.run();
 else{
  atomic<U> found{0};vector<thread> pool;
  vector<Solver> sv;sv.reserve(threads);
  for(unsigned i=0;i<threads;++i){sv.push_back(Solver{v.N,v.s});sv.back().cache=shared.get();}
  for(unsigned i=0;i<threads;++i)pool.emplace_back([&,i]{
    U p=sv[i].run(i,threads,&found);if(p)found.store(p,memory_order_relaxed);
  });
  for(auto &t:pool)t.join();
  p=found.load();
  for(auto &r:sv){v.visited+=r.visited;v.rows+=r.rows;v.roots+=r.roots;v.blocks+=r.blocks;v.wheel_hits+=r.wheel_hits;v.fallbacks+=r.fallbacks;v.canonical+=r.canonical;v.empty_blocks+=r.empty_blocks;v.phase_empty_charts+=r.phase_empty_charts;v.support_trimmed+=r.support_trimmed;v.support_empty+=r.support_empty;v.short_dir+=r.short_dir;v.groups+=r.groups;v.basis_builds+=r.basis_builds;v.orbit_members+=r.orbit_members;v.projected_groups+=r.projected_groups;v.projection_fallback+=r.projection_fallback;v.unique_progressions+=r.unique_progressions;v.duplicate_progressions+=r.duplicate_progressions;v.cache_hits+=r.cache_hits;v.cache_overflow+=r.cache_overflow;}
 }
 cout<<(p?"FACTOR ":"UNKNOWN ")<<p<<" sec "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" charts "<<v.visited<<" rows "<<v.rows<<" roots "<<v.roots<<" blocks "<<v.blocks<<" wheel_hits "<<v.wheel_hits<<" fallbacks "<<v.fallbacks<<" canonical "<<v.canonical<<" empty_blocks "<<v.empty_blocks<<" phase_empty_charts "<<v.phase_empty_charts<<" support_trimmed "<<v.support_trimmed<<" support_empty "<<v.support_empty<<" short_dir "<<v.short_dir<<" groups "<<v.groups<<" basis_builds "<<v.basis_builds<<" orbit_members "<<v.orbit_members<<" projected_groups "<<v.projected_groups<<" projection_fallback "<<v.projection_fallback<<" unique_progressions "<<v.unique_progressions<<" duplicate_progressions "<<v.duplicate_progressions<<" cache_hits "<<v.cache_hits<<" cache_overflow "<<v.cache_overflow<<" cache_bytes "<<(shared?FrameCache::size*sizeof(FrameCache::Slot):0)<<"\n";
}
