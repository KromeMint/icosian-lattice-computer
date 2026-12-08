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
struct Node{uint32_t xl,xh,yl,yh,begin,end,left=UINT32_MAX,right=UINT32_MAX;
 uint32_t sl=UINT32_MAX,sh=0;int32_t dl=INT32_MAX,dh=INT32_MIN;
};
struct Box{U xl,xh,yl,yh;I dx,dy;I sumoff,diffoff;};
struct Stat{U nodes=0,pruned_box=0,pruned_curve=0,pruned_diamond=0,leaf=0,sites=0,queries=0;};
struct Join{
 W N;U s,t;int mode;U lo,hi,qlo,qhi,si; vector<Point> pts;vector<Node> tree;Stat st;U found=0;
 static vector<Point> residues(U m,U k){ // all x*y=k mod m with x,y units
  assert(m>1&&m<=UINT32_MAX&&gcd(m,k)==1);
  vector<bool> unit(m,true);unit[0]=false;U rem=m;
  for(U p=2;p*p<=rem;++p)if(rem%p==0){for(U x=p;x<m;x+=p)unit[x]=false;do{rem/=p;}while(rem%p==0);}
  if(rem>1)for(U x=rem;x<m;x+=rem)unit[x]=false;
  vector<Point> rows;rows.reserve(m);U prod=1;
  for(U x=1;x<m;++x)if(unit[x]){rows.push_back({uint32_t(x),uint32_t(prod)});prod=mul(prod,x,m);}
  U invprod=inverse(prod,m);
  for(size_t i=rows.size();i-->0;){auto &r=rows[i];U v=mul(invprod,r.y,m);invprod=mul(invprod,r.x,m);r.y=mul(k,v,m);}
  assert(invprod==1);
  return rows;
 }
 uint32_t build(uint32_t l,uint32_t h){
  Node n{UINT32_MAX,0,UINT32_MAX,0,l,h};
  for(uint32_t j=l;j<h;++j){auto p=pts[j];n.xl=min(n.xl,p.x);n.xh=max(n.xh,p.x);n.yl=min(n.yl,p.y);n.yh=max(n.yh,p.y);if(mode){uint32_t u=p.x+p.y;int32_t v=I(p.y)-p.x;n.sl=min(n.sl,u);n.sh=max(n.sh,u);n.dl=min(n.dl,v);n.dh=max(n.dh,v);}}
  uint32_t pos=tree.size();tree.push_back(n);
  if(h-l>12){
   bool x=n.xh-n.xl>=n.yh-n.yl;uint32_t m=l+(h-l)/2;
   if(mode==2){
    bool sum=I(n.sh)-n.sl>=I(n.dh)-n.dl;
    nth_element(pts.begin()+l,pts.begin()+m,pts.begin()+h,[sum](Point a,Point b){return sum?a.x+a.y<b.x+b.y:I(a.y)-a.x<I(b.y)-b.x;});
   }else nth_element(pts.begin()+l,pts.begin()+m,pts.begin()+h,[x](Point a,Point b){return x?a.x<b.x:a.y<b.y;});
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
  if(mode){
   I sl=max(I(p0)+I(q0),I(s)*n.sl+b.sumoff),sh=min(I(p1)+I(q1),I(s)*n.sh+b.sumoff);
   I dl=max({I(0),I(q0)-I(p1),I(s)*n.dl+b.diffoff}),dh=min(I(q1)-I(p0),I(s)*n.dh+b.diffoff);
   if(sl>sh||dl>dh||W(sl)*sl>4*N+W(dh)*dh||W(sh)*sh<4*N+W(dl)*dl){
    ++st.pruned_diamond;return false;
   }
  }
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
  assert(l<=h&&h<t);U a=(l+origin)%t,b=(h+origin)%t;
  if(l+origin>=t)return {{a,b,I(t)-I(origin)}};
  if(h+origin<t)return {{a,b,-I(origin)}};
  return {{a,t-1,-I(origin)},{0,b,I(t)-I(origin)}};
 }
 U run(){
  // Only input N and chart moduli. Degenerate gcds are factors.
  U g=gcd(U(N%s),s);if(g>1)return g;
  g=gcd(U(N%t),t);if(g>1)return g;
  lo=root(N/2);if(W(lo)*lo*2<N)++lo;
  hi=root(N);qlo=U((N+hi-1)/hi);qhi=U(N/lo);
  assert(W(s)*t>qhi&&s<t&&s<lo&&gcd(s,t)==1);
  si=inverse(s%t,t);
  pts=residues(t,mul(mul(si,si,t),U(N%t),t));
  tree.reserve(pts.size()/4+1);build(0,pts.size());
  auto rows=residues(s,U(N%s));
  // Deterministic order of smaller-factor residues; no phase/factor hint.
  for(auto [a,b]:rows){
   U l=ceildiv(lo-a,s),h=(hi-a)/s;
   U lq=ceildiv(qlo-b,s),hq=(qhi-b)/s;
   if(l>h||lq>hq)continue;
   auto X=shift(l,h,mul(a,si,t)),Y=shift(lq,hq,mul(b,si,t));
   for(auto x:X)for(auto y:Y){
    ++st.queries;I po=I(a)+I(s)*x.d,qo=I(b)+I(s)*y.d;Box box{x.l,x.h,y.l,y.h,x.d,y.d,po+qo,qo-po};
    if(search(0,box,a,b))return found;
   }
  }
  return 0;
 }
};
int main(int argc,char**argv){
 if(argc!=5){cerr<<"usage N s t mode(0 axis,1 diagonal bound,2 diagonal split)\n";return 2;}
 W N=parse(argv[1]);U s=stoull(argv[2]),t=stoull(argv[3]);
 int mode=stoi(argv[4]);assert(N>=9&&N<(W(1)<<120)&&s>1&&s<t&&t<=INT32_MAX&&W(s)*t<INT64_MAX/4&&mode>=0&&mode<=2);
 auto start=chrono::steady_clock::now();Join z{N,s,t,mode};U d=z.run();double dt=chrono::duration<double>(chrono::steady_clock::now()-start).count();
 if(d)assert(N%d==0&&W(d)<N&&d>1);
 cout<<"RESULT "<<(d?"FACTOR":"UNKNOWN")<<" "<<d<<" sec "<<dt<<" s "<<s<<" t "<<t<<" points "<<z.pts.size()<<" kd_nodes "<<z.tree.size()<<" queries "<<z.st.queries<<" visited "<<z.st.nodes<<" pruned_box "<<z.st.pruned_box<<" pruned_curve "<<z.st.pruned_curve<<" pruned_diamond "<<z.st.pruned_diamond<<" leaf "<<z.st.leaf<<" sites "<<z.st.sites<<"\n";
}
