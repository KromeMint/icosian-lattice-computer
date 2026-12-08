// Exact dual modular residue join between two Fibonacci phase charts.
// Blind input N, balanced p<=q<2p. C++17, GNU unsigned 128-bit integers.
// No floating point in geometry or acceptance.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <limits>
#include <numeric>
#include <string>
#include <vector>
#include <cassert>
using namespace std;
using U=uint64_t; using I=int64_t; using W=__uint128_t;
static W parse(string s){W n=0;for(char c:s){assert(c>='0'&&c<='9');n=n*10+(c-'0');}return n;}
static string show(W n){if(!n)return "0";string s;while(n){s+=char('0'+n%10);n/=10;}reverse(s.begin(),s.end());return s;}
static U root(W n){U l=0,h=UINT64_MAX;while(l<h){U m=l+U((W(h)-l+1)/2);
 if(W(m)*m<=n)l=m;else h=m-1;}return l;}
static U ceildiv(U a,U b){return a/b+(a%b!=0);}
static U mul(U a,U b,U m){return W(a)*b%m;}
static U inverse(U a,U m){I r=m,s=a,x=0,y=1;while(s){I q=r/s,t=r-q*s;r=s;s=t;t=x-q*y;x=y;y=t;}assert(r==1);return (x%I(m)+m)%m;}
struct Point{uint32_t x,y;};
struct Node{uint32_t xl,xh,yl,yh,begin,end,left=UINT32_MAX,right=UINT32_MAX;};
struct Box{U xl,xh,yl,yh;I dx,dy;};
struct Stat{U nodes=0,pruned_box=0,pruned_curve=0,leaf=0,sites=0,queries=0;};
struct Join{
 W N;U s,t,lo,hi,qlo,qhi,si,g,tt;U groups=0,totalpts=0,builtpts=0,maxpts=0,totalnodes=0; vector<Point> pts;vector<Node> tree;Stat st;U found=0;
 static vector<U> factors(U n){
  vector<U> ps;for(U p=2;p*p<=n;++p)if(n%p==0){ps.push_back(p);do{n/=p;}while(n%p==0);}if(n>1)ps.push_back(n);return ps;
 }
 static U count_units(U n,const vector<U>&ps){U z=n;for(U p:ps)z=z/p*(p-1);return z;}
 static vector<Point> group_rows(U m,U k,U g,U c,const vector<U>&ps){
  assert(m%g==0&&c<g&&gcd(c,g)==1&&gcd(m,k)==1);
  U len=m/g;vector<bool> unit(len,true);
  for(U p:ps)if(g%p){U j=mul((p-c%p)%p,inverse(g%p,p),p);for(;j<len;j+=p)unit[j]=false;}
  vector<Point> rows;rows.reserve(len);U prod=1;
  for(U j=0;j<len;++j)if(unit[j]){
   U x=c+g*j;if(!x)continue;
   rows.push_back({uint32_t(x),uint32_t(prod)});prod=mul(prod,x,m);
  }
  U invprod=inverse(prod,m);
  for(size_t i=rows.size();i-->0;){auto &r=rows[i];U v=mul(invprod,r.y,m);invprod=mul(invprod,r.x,m);r.y=mul(k,v,m);}
  assert(invprod==1);
  return rows;
 }
 uint32_t build(uint32_t l,uint32_t h){
  Node n{UINT32_MAX,0,UINT32_MAX,0,l,h};
  for(uint32_t j=l;j<h;++j){auto p=pts[j];n.xl=min(n.xl,p.x);n.xh=max(n.xh,p.x);n.yl=min(n.yl,p.y);n.yh=max(n.yh,p.y);}
  uint32_t pos=tree.size();tree.push_back(n);
  if(h-l>12){
   bool x=n.xh-n.xl>=n.yh-n.yl;uint32_t m=l+(h-l)/2;
   nth_element(pts.begin()+l,pts.begin()+m,pts.begin()+h,[x](Point a,Point b){return x?a.x<b.x:a.y<b.y;});
   uint32_t a=build(l,m),b=build(m,h);tree[pos].left=a;tree[pos].right=b;
  }
  return pos;
 }
 bool search(uint32_t id,const Box &b,U a,U d){
  ++st.nodes;const Node &n=tree[id];
  U xl=max<U>(n.xl,b.xl),xh=min<U>(n.xh,b.xh),yl=max<U>(n.yl,b.yl),yh=min<U>(n.yh,b.yh);
  if(xl>xh||yl>yh){++st.pruned_box;return false;}
  U p0=a+s*U(I(xl)+b.dx),p1=a+s*U(I(xh)+b.dx);
  U q0=d+s*U(I(yl)+b.dy),q1=d+s*U(I(yh)+b.dy);
  if(W(p0)*q0>N||W(p1)*q1<N){++st.pruned_curve;return false;}
  if(n.left!=UINT32_MAX)return search(n.left,b,a,d)||search(n.right,b,a,d);
  ++st.leaf;
  for(uint32_t i=n.begin;i<n.end;++i){
   auto z=pts[i];if(z.x<xl||z.x>xh||z.y<yl||z.y>yh)continue;
   U p=a+s*U(I(z.x)+b.dx),q=d+s*U(I(z.y)+b.dy);
   ++st.sites;
   if(p<=q&&W(p)*q==N){found=p;return true;}
  }
  return false;
 }
 struct Interval{U l,h;I d;};
 vector<Interval> shift(U l,U h,U origin){
  assert(l<=h&&h<tt);U a=(l+origin)%tt,b=(h+origin)%tt;
  if(l+origin>=tt)return {{a,b,I(tt)-I(origin)}};
  if(h+origin<tt)return {{a,b,-I(origin)}};
  return {{a,tt-1,-I(origin)},{0,b,I(tt)-I(origin)}};
 }
 U run(){
  // Only input N and chart moduli. Degenerate gcds are factors.
  U gg=gcd(U(N%s),s);if(gg>1)return gg;
  gg=gcd(U(N%t),t);if(gg>1)return gg;
  lo=root(N/2);if(W(lo)*lo*2<N)++lo;
  hi=root(N);qlo=U((N+hi-1)/hi);qhi=U(N/lo);
  g=gcd(s,t);tt=t/g;assert(W(s)*tt>qhi&&s<t&&s<lo&&tt>1);
  si=inverse((s/g)%tt,tt);
  auto pss=factors(s),pst=factors(t);
  totalpts=count_units(t,pst);
  // Stream each class. No global table of t residues is materialized.
  for(U cl=0;cl<g;++cl){
   if(gcd(cl,g)!=1)continue;
   auto primary=group_rows(s,U(N%s),g,cl,pss);
   pts=group_rows(t,U(N%t),g,cl,pst);
   if(primary.empty()||pts.empty())continue;
   for(auto &z:pts){z.x=mul(z.x/g,si,tt);z.y=mul(z.y/g,si,tt);}
   ++groups;tree.clear();tree.reserve(pts.size()/4+1);build(0,pts.size());totalnodes+=tree.size();builtpts+=pts.size();maxpts=max<U>(maxpts,pts.size());
   for(auto [a,b]:primary){
    U l=ceildiv(lo-a,s),h=(hi-a)/s;
    U lq=ceildiv(qlo-b,s),hq=(qhi-b)/s;
    if(l>h||lq>hq)continue;
    auto X=shift(l,h,mul(a/g,si,tt)),Y=shift(lq,hq,mul(b/g,si,tt));
    for(auto x:X)for(auto y:Y){
     ++st.queries;Box box{x.l,x.h,y.l,y.h,x.d,y.d};
     if(search(0,box,a,b))return found;
    }
   }
  }
  return 0;
 }
};
int main(int argc,char**argv){
 if(argc!=4){cerr<<"usage N s t\n";return 2;}
 W N=parse(argv[1]);U s=stoull(argv[2]),t=stoull(argv[3]);
 assert(N>=9&&N<(W(1)<<120)&&s>1&&s<t&&t<=UINT32_MAX);
 auto start=chrono::steady_clock::now();Join z{N,s,t};U d=z.run();double dt=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 if(d)assert(N%d==0&&W(d)<N&&d>1);
 cout<<"RESULT "<<(d?"FACTOR":"UNKNOWN")<<" "<<d<<" sec "<<dt<<" s "<<s<<" t "<<t<<" overlap "<<z.g<<" groups "<<z.groups<<" points "<<z.totalpts<<" builtpts "<<z.builtpts<<" maxpts "<<z.maxpts<<" kd_nodes "<<z.totalnodes<<" queries "<<z.st.queries<<" visited "<<z.st.nodes<<" pruned_box "<<z.st.pruned_box<<" pruned_curve "<<z.st.pruned_curve<<" leaf "<<z.st.leaf<<" sites "<<z.st.sites<<"\n";
}
