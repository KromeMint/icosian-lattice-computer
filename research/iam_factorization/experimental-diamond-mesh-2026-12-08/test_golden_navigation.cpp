#define GOLDEN_NAV_NO_MAIN
#include "golden_shadow_navigation.cpp"
#include <set>
#include <tuple>
#include <cassert>
int main(){
 mt19937_64 rng(202612081131ULL);U cases=0,sites=0,masks=0;
 for(int z=0;z<1000;++z){
  Z N=iz((rng()%(1<<18))|9);Window w(N);
  Z l=iz(rng()%w.s.get_ui()),h=iz(rng()%w.s.get_ui());if(l>h)swap(l,h);
  Z dl=iz(rng()%(2*N.get_ui()))-N,dh=iz(rng()%(2*N.get_ui()))-N;if(dl>dh)swap(dl,dh);
  ShadowChart c(w,{l,h});
  set<pair<Z,Z>> direct,actual,thin,expected;
  for(Z B=w.L;B<=w.H;++B){
   Z A=afloor(B+1),r=(B+1)*w.r-w.s*A;++sites;
   if(r<l||r>h)continue;
   direct.emplace(A,B);Z D=sqr(B-N)-4*N*(A-N);if(D>=dl&&D<=dh)expected.emplace(A,B);
  }
  for(Z u=c.ub.l;u<=c.ub.h;++u){Interval v=c.vi(u);for(Z t=v.l;t<=v.h;++t){
   assert(actual.emplace(c.A0+c.a*u+c.b*t,c.B0+c.c*u+c.d*t).second);
  }}
  Interval ur=c.rowband(dl,dh);
  for(Z u=ur.l;u<=ur.h;++u){Interval v=c.vi(u);if(v.empty())continue;
   Z A=c.A0+c.a*u,B=c.B0+c.c*u,qb=2*(B-N)*c.d-4*N*c.b,qc=sqr(B-N)-4*N*(A-N);
   for(Interval p:c.defect(qb,qc,v,dl,dh))for(Z t=p.l;t<=p.h;++t)
    assert(thin.emplace(A+c.b*t,B+c.d*t).second);
  }
  assert(direct==actual&&thin==expected);++cases;
 }
 for(U m:{64,63,5,13,11,17,19,23})for(int z=0;z<300;++z){
  Z qa=iz(rng()%100000),qb=iz(rng()%100000)-50000,qc=iz(rng()%100000)-50000;
  MaskTable t(m,qa);auto p=t.get(qb,qc);U offset=rng()%m,bits=U(p>>offset);
  for(U j=0;j<64;++j){Z x=iz(offset+j),d=(qa*x+qb)*x+qc;U dmod=mod(d,m);bool ok=false;
   for(U k=0;k<m;++k)if(k*k%m==dmod)ok=true;
   assert(bool((bits>>j)&1)==ok);++masks;
  }
 }
 cout<<"C++ chart and projected defect comparisons "<<cases<<" sites "<<sites<<" periodic mask bits "<<masks<<"\n";
}
