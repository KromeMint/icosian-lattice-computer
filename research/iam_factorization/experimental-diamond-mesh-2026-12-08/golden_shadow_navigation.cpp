// Standalone experimental front end sharing the prior exact relation collector.
#define main old_mesh_main
#include "dual_wedge_mesh_fast.cpp"
#undef main
#include <array>
#include <functional>
#include <limits>

static Z fl(const Z&x,const Z&y){Z z;mpz_fdiv_q(z.get_mpz_t(),x.get_mpz_t(),y.get_mpz_t());return z;}
static Z ce(const Z&x,const Z&y){Z z;mpz_cdiv_q(z.get_mpz_t(),x.get_mpz_t(),y.get_mpz_t());return z;}
static Z sqr(const Z&x){return x*x;}
static Z isq(const Z&x){if(x<0)abort();Z z;mpz_sqrt(z.get_mpz_t(),x.get_mpz_t());return z;}
static Z cisq(const Z&x){Z z=isq(x);if(z*z<x)++z;return z;}
static Z afloor(const Z&n){return (isq(5*n*n)-n)/2;}
struct Interval {Z l,h;bool empty()const{return l>h;}};
static Interval intersect(Interval a,const Interval&b){a.l=max(a.l,b.l);a.h=min(a.h,b.h);return a;}
static Interval linear(Z a,Z b,Z l,Z h){
 if(a==0)abort();if(a<0){a=-a;b=-b;Z z=-h;h=-l;l=z;}
 return {ce(l-b,a),fl(h-b,a)};
}
struct Window {Z N,L,H,r,s;
 explicit Window(const Z&n):N(n){
  Z S=cisq(ce(9*N,2));L=N-S+afloor(2*N+S)+1;H=L+S-1;
  r=1;s=1;while(s<=H+1){Z g=r+s;r=s;s=g;}
 }
 Interval phases()const{return {2*r-s,3*r-s-1};}
};
struct ShadowChart {
 const Window&w;Interval phase,ub,vb;Z A0,B0,h0,a,b,c,d,k,j,qa;unsigned scale;U rows=0;
 ShadowChart(const Window&w,Interval p):w(w),phase(p){
  if(p.empty()||p.l<0||p.h>=w.s)abort();
  B0=(w.L+w.H)/2;A0=fl((B0+1)*w.r,w.s);h0=(B0+1)*w.r-A0*w.s;
  Z f=0,g=1,s=0;scale=1;Z area=(w.H-w.L+1)*w.s,width=p.h-p.l+1;
  while(g*g*width<area){s=f+g;f=g;g=s;++scale;}
  a=f;b=g;c=g;d=f+g;Z det=a*d-b*c;if(det!=1&&det!=-1)abort();
  vector<Z> us,vs;
  for(Z B:{w.L,w.H})for(Z h:{p.l,p.h}){
   Z db=B-B0,da=w.r*db-(h-h0);us.push_back(det*(d*da-b*db*w.s));vs.push_back(det*(-c*da+a*db*w.s));
  }
  ub={ce(*min_element(us.begin(),us.end()),w.s),fl(*max_element(us.begin(),us.end()),w.s)};
  vb={ce(*min_element(vs.begin(),vs.end()),w.s),fl(*max_element(vs.begin(),vs.end()),w.s)};
  if(vb.h-vb.l<ub.h-ub.l){swap(ub,vb);swap(a,b);swap(c,d);}
  k=w.r*c-w.s*a;j=w.r*d-w.s*b;qa=d*d;
 }
 Interval vi(const Z&u){
  Interval v=intersect(vb,linear(d,B0+c*u,w.L,w.H));
  if(j!=0)v=intersect(v,linear(j,h0+k*u,phase.l,phase.h));
  else if(h0+k*u<phase.l||h0+k*u>phase.h)return{1,0};
  return v;
 }
 Interval rowband(const Z&dl,const Z&dh){
  Z det=a*d-b*c,N=w.N,vert=N+fl(2*N*b,d);
  auto g=[&](const Z&B)->Z{return det*(d*(sqr(B-N)+4*N*(N-A0))-4*N*b*(B-B0));};
  vector<Z> xs={w.L,w.H,max(w.L,min(w.H,vert)),max(w.L,min(w.H,Z(vert+1)))};
  Z low=g(xs[0]),high=low;for(const Z&x:xs){Z z=g(x);low=min(low,z);high=max(high,z);}
  Z l=-det*d*dl,h=-det*d*dh;low+=min(l,h);high+=max(l,h);
  return intersect(ub,{ce(low,4*N),fl(high,4*N)});
 }
 vector<Interval> defect(const Z&qb,const Z&qc,Interval v,const Z&dl,const Z&dh){
  Z dc=qb*qb-4*qa*qc,low=dc+4*qa*dl,high=dc+4*qa*dh;
  if(high<0)return{};low=max(Z(0),low);Z l=cisq(low),h=isq(high);if(l>h)return{};
  vector<Interval> ranges;
  if(l==0)ranges.push_back(intersect(v,linear(2*qa,qb,-h,h)));
  else{ranges.push_back(intersect(v,linear(2*qa,qb,-h,-l)));ranges.push_back(intersect(v,linear(2*qa,qb,l,h)));}
  return ranges;
 }
};

// Period masks for quadratic row offsets. 128 bits hold two copies plus wrap.
struct MaskTable{
 U m,q2;vector<unsigned char> qr,ready;vector<__uint128_t>cache;
 MaskTable(U m,const Z&qa):m(m),q2(mod(qa,m)),qr(m),ready(m*m),cache(m*m){
  for(U j=0;j<m;++j)qr[j*j%m]=1;
 }
 __uint128_t get(const Z&qb,const Z&qc){
  U b=mod(qb,m),c=mod(qc,m),idx=b*m+c;
  if(!ready[idx]){U mask=0;for(U x=0;x<m;++x)if(qr[(q2*x*x+b*x+c)%m])mask|=U(1)<<x;
   __uint128_t p=0;for(U j=0;j<128;j+=m)p|=__uint128_t(mask)<<j;cache[idx]=p;ready[idx]=1;}
  return cache[idx];
 }
};
struct Stats{U rows=0,sites=0,visits=0,squares=0,chunks=0,bands=0,small=0;};
static bool square_check(const Z&N,const Z&B,const Z&D,Z&found,Stats&st){
 ++st.visits;if(D<0)return false;Z w=isq(D);if(w*w!=D)return false;++st.squares;
 for(int sign:{-1,1}){Z x=B-N+sign*w,g;mpz_gcd(g.get_mpz_t(),x.get_mpz_t(),N.get_mpz_t());
 if(g>1&&g<N){found=g;cout<<"ADDRESS "<<B<<" "<<D<<" "<<w<<"\n";return true;}}
 return false;
}
static U root64(U n){U r=U(sqrtl((long double)n));while(__uint128_t(r+1)*(r+1)<=n)++r;while(__uint128_t(r)*r>n)--r;return r;}
static bool square_check64(U N,U B,__int128_t D,Z&found,Stats&st){
 ++st.visits;if(D<0)return false;if(__uint128_t(D)>UINT64_MAX)abort();
 U z=U(D),w=root64(z);if(__uint128_t(w)*w!=z)return false;++st.squares;
 for(U x:{(B+w)%N, U((__int128_t(B)-w)%N+N)%N}){
   U g=gcd(x,N);if(g>1&&g<N){found=iz(g);cout<<"ADDRESS "<<B<<" "<<z<<" "<<w<<"\n";return true;}}
 return false;
}
using Tables=unordered_map<string,vector<MaskTable>>;
static bool search_chart(const Window&w,Interval p,Stats&st,Z&found,Tables&cache){
 if(p.empty())return false;++st.bands;ShadowChart c(w,p);
 auto& tabs=cache[c.qa.get_str()];if(tabs.empty())for(U m:{64,63,5,13,11,17,19,23})tabs.emplace_back(m,c.qa);
 const bool narrow=w.N<(Z(1)<<60);
 for(Z u=c.ub.l;u<=c.ub.h;++u){++st.rows;Interval v=c.vi(u);if(v.empty())continue;
  Z A=c.A0+c.a*u,B=c.B0+c.c*u,qb=2*(B-w.N)*c.d-4*w.N*c.b,qc=sqr(B-w.N)-4*w.N*(A-w.N);
  bool small=narrow&&A.fits_slong_p()&&B.fits_slong_p()&&c.b.fits_slong_p()&&c.d.fits_slong_p()&&v.l.fits_slong_p()&&v.h.fits_slong_p();
  I aa=0,bb=0,da=0,db=0,vl=0;U nn=0;
  if(small){aa=A.get_si();bb=B.get_si();da=c.b.get_si();db=c.d.get_si();vl=v.l.get_si();nn=w.N.get_ui();}
  array<__uint128_t,8> patterns;array<U,8> offs,mods,adv;
  for(size_t j=0;j<tabs.size();++j){patterns[j]=tabs[j].get(qb,qc);mods[j]=tabs[j].m;offs[j]=mod(v.l,mods[j]);adv[j]=64%mods[j];}
  Z size=v.h-v.l+1;if(!size.fits_ulong_p())abort();U count=size.get_ui();
  for(U i=0;i<count;i+=64){++st.chunks;U bits=~U(0);
   for(size_t j=0;j<tabs.size();++j){bits&=U(patterns[j]>>offs[j]);offs[j]+=adv[j];if(offs[j]>=mods[j])offs[j]-=mods[j];}
   U remain=min(U(64),count-i);if(remain<64)bits&=(U(1)<<remain)-1;
   for(U z=bits;z;z&=z-1){U off=i+__builtin_ctzll(z);bool hit;
    if(small){__int128_t vv=__int128_t(vl)+off,AA=__int128_t(aa)+__int128_t(da)*vv,BB=__int128_t(bb)+__int128_t(db)*vv;
      if(AA<0||AA>=__int128_t(4)*nn||BB<=0||BB>=__int128_t(4)*nn)abort();
      __int128_t D=(BB-nn)*(BB-nn)-__int128_t(4)*nn*(AA-nn);
      hit=square_check64(nn,U(BB),D,found,st);
    }else{Z vv=v.l+iz(off),BB=B+c.d*vv,D=(c.qa*vv+qb)*vv+qc;hit=square_check(w.N,BB,D,found,st);}
    if(hit){st.sites+=off-i+1;return true;}}
   st.sites+=remain;
  }
 }
 return false;
}
static Z phase_search(const Window&w,bool flat,Stats&st,unsigned divisor){
 Tables cache;Z found=0;Interval all=w.phases();if(flat){search_chart(w,all,st,found,cache);return found;}
 Z radius=max(Z(1),Z(w.s/divisor));Interval old={w.r+1,w.r}; // initially empty
 while(true){
  Interval now=intersect(all,{w.r-radius,w.r+radius});
  if(old.empty()){
   if(search_chart(w,now,st,found,cache))return found;
  }else{
   if(search_chart(w,{now.l,old.l-1},st,found,cache)||search_chart(w,{old.h+1,now.h},st,found,cache))return found;
  }
  if(now.l==all.l&&now.h==all.h)return found;old=now;radius*=2;
 }
}

static bool relation(Solver&s,const Z&B,const Z&D,Stats&st){
 ++st.visits;Z H=B%s.N;if(D==0){Z g;mpz_gcd(g.get_mpz_t(),H.get_mpz_t(),s.N.get_mpz_t());return s.factor(g);}
 Z Q=abs(D);vector<pair<int,int>> ex;if(D<0)ex.push_back({0,1});
 // The inherited all-prime base works for every independent defect family.
 // Product division is exact; heuristic scoring not needed in the thin band.
 for(size_t i=0;i<s.fb.size();++i){U p=s.fb[i].p;if(Q==1)break;
  if(p*p>Q){if(Q.fits_ulong_p()&&Q.get_ui()<=U(s.B)){
    U q=Q.get_ui();auto it=lower_bound(s.fb.begin(),s.fb.end(),q,[](const FB&f,U z){return f.p<z;});
    if(it!=s.fb.end()&&it->p==q){ex.push_back({int(it-s.fb.begin())+1,1});Q=1;}
   }break;}
  int n=0;while(mpz_divisible_ui_p(Q.get_mpz_t(),p)){mpz_divexact_ui(Q.get_mpz_t(),Q.get_mpz_t(),p);++n;}
  if(n)ex.push_back({int(i)+1,n});
 }
 U u=1,v=1;if(Q!=1){if(!Q.fits_ulong_p())return false;U z=Q.get_ui();
  if(z<=s.L&&prime(z))u=z;
  else if(z<=s.L*s.L&&!prime(z)){U d=rho(z);if(!d||d>s.L||z/d>s.L||!prime(d)||!prime(z/d))return false;u=d;v=z/d;}
  else return false;
 }
 Z y=iz(u)*iz(v);for(auto [i,e]:ex){if(!i){if(e&1)y=-y;}else{Z z;mpz_ui_pow_ui(z.get_mpz_t(),s.fb[i-1].p,e);y*=z;}}
 if(y!=D||(H*H-D)%s.N!=0)abort();
 return s.add_unique(Rel{move(H),move(ex),u,v},true);
}
using W128=__int128_t;using V128=__uint128_t;
static W128 to128(const Z&n){bool neg=n<0;Z a=abs(n);V128 z=0;size_t k=0;
 if(mpz_sizeinbase(a.get_mpz_t(),2)>126)abort();mpz_export(&z,&k,-1,sizeof(z),0,0,a.get_mpz_t());return neg?-W128(z):W128(z);}
static Z from128(W128 n){V128 v=n<0?V128(-n):V128(n);Z z;mpz_import(z.get_mpz_t(),1,-1,sizeof(v),0,0,&v);return n<0?-z:z;}
static W128 floor128(W128 a,W128 b){if(b<=0)abort();W128 q=a/b,r=a%b;return q-(r<0);}
static W128 ceil128(W128 a,W128 b){return -floor128(-a,b);}
static U root128(V128 n){U r=U(sqrtl((long double)n));while(V128(r+1)*(r+1)<=n)++r;while(V128(r)*r>n)--r;return r;}
struct IV128{W128 l,h;bool empty()const{return l>h;}};
static IV128 ix(IV128 a,IV128 b){return{max(a.l,b.l),min(a.h,b.h)};}
static IV128 lin128(W128 a,W128 b,W128 l,W128 h){if(!a)abort();if(a<0){a=-a;b=-b;W128 z=-h;h=-l;l=z;}return{ceil128(l-b,a),floor128(h-b,a)};}

static bool thin_shell(Solver&s,ShadowChart&c,const Z&dl,const Z&dh,Stats&st,bool force_gmp=false){
 ++st.bands;Interval ur=c.rowband(dl,dh);if(ur.empty())return false;
 const Z&N=s.N;const auto&w=c.w;
 Z D0=sqr(c.B0-N)-4*N*(c.A0-N),U1=2*(c.B0-N)*c.c-4*N*c.a,V1=2*(c.B0-N)*c.d-4*N*c.b;
 Z umax=max(Z(abs(ur.l)),Z(abs(ur.h))),vmax=max(Z(abs(c.vb.l)),Z(abs(c.vb.h))),dmax=max(Z(abs(dl)),Z(abs(dh)));
 Z q0max=abs(D0)+abs(U1)*umax+sqr(c.c*umax),q1max=abs(V1)+2*c.c*c.d*umax;
 Z discbound=sqr(q1max)+4*c.qa*(q0max+dmax);
 Z evalbound=q0max+q1max*vmax+c.qa*vmax*vmax;
 Z linebound=abs(c.B0)+w.H+c.c*umax+c.d*vmax+c.w.s+abs(c.h0)+abs(c.k)*umax+abs(c.j)*vmax;
 // Use a fixed-width integer kernel only after bounding all intermediates.
 // 2^124 leaves margin for signs, interval endpoints, and additions.
 Z lim=Z(1)<<124;
 bool fast=!force_gmp&&discbound<lim&&evalbound<lim&&linebound<lim&&umax<lim&&vmax<lim;
 for(const Z& z:vector<Z>{D0,U1,V1,c.c*c.c,c.qa,2*c.c*c.d,c.B0,w.L,w.H,c.h0,c.k,c.j,c.phase.l,c.phase.h,dl,dh,c.vb.l,c.vb.h})if(abs(z)>=lim)fast=false;
 if(fast){
  W128 a0=to128(D0),u1=to128(U1),v1=to128(V1),cc=to128(c.c),dd=to128(c.d),qa=to128(c.qa);
  W128 L=to128(w.L),H=to128(w.H),B0=to128(c.B0),h0=to128(c.h0),k=to128(c.k),j=to128(c.j),pl=to128(c.phase.l),ph=to128(c.phase.h),dlo=to128(dl),dhi=to128(dh);
  IV128 vb={to128(c.vb.l),to128(c.vb.h)};
  for(W128 u=to128(ur.l),end=to128(ur.h);u<=end;++u){++st.rows;
   W128 B=B0+cc*u,h=h0+k*u;IV128 v=ix(vb,lin128(dd,B,L,H));
   if(j)v=ix(v,lin128(j,h,pl,ph));else if(h<pl||h>ph)continue;if(v.empty())continue;
   W128 qb=v1+2*cc*dd*u,qc=a0+u1*u+cc*cc*u*u,dc=qb*qb-4*qa*qc,lo=dc+4*qa*dlo,hi=dc+4*qa*dhi;
   if(hi<0)continue;lo=max(W128(0),lo);U l=root128(V128(lo)),r=root128(V128(hi));l+=V128(l)*l<V128(lo);if(l>r)continue;
   auto run=[&](W128 tl,W128 th){IV128 p=ix(v,lin128(2*qa,qb,tl,th));for(W128 vv=p.l;vv<=p.h;++vv){
     ++st.sites;W128 D=(qa*vv+qb)*vv+qc;if(D<dlo||D>dhi)abort();
     if(relation(s,from128(B+dd*vv),from128(D),st))return true;}return false;};
   if(l==0){if(run(-W128(r),W128(r)))return true;}
   else if(run(-W128(r),-W128(l))||run(W128(l),W128(r)))return true;
  }
 }else{
  for(Z u=ur.l;u<=ur.h;++u){++st.rows;Interval v=c.vi(u);if(v.empty())continue;
   Z B=c.B0+c.c*u,qb=V1+2*c.c*c.d*u,qc=D0+U1*u+sqr(c.c*u);
   for(Interval p:c.defect(qb,qc,v,dl,dh))for(Z vv=p.l;vv<=p.h;++vv){
    ++st.sites;Z BB=B+c.d*vv,D=(c.qa*vv+qb)*vv+qc;if(D<dl||D>dh)abort();
    if(relation(s,BB,D,st))return true;}
  }
 }
 return false;
}
static Z thin_search(const Window&w,Z cutoff,int bound,int lp,Stats&st,unsigned shells,bool force_gmp=false){
 Solver s(w.N,1,bound,8,lp,1,1,2,1);s.init();if(s.found!=0)return s.found;
 ShadowChart c(w,w.phases());
 bool done=thin_shell(s,c,-cutoff,cutoff,st,force_gmp);
 for(unsigned k=1;k<shells&&!done;++k){
   Z next=2*cutoff+1;
   done=thin_shell(s,c,-next,-cutoff-1,st,force_gmp)||thin_shell(s,c,cutoff+1,next,st,force_gmp);
   cutoff=next;
 }
 cout<<"RELATIONS "<<s.accepted<<" "<<s.duplicates<<" "<<s.rel.size()<<" "<<s.closed.size()<<" "<<s.dependencies<<"\n";return s.found;
}
#ifndef GOLDEN_NAV_NO_MAIN
int main(int argc,char**argv){
 if(argc<3)return 2;Z N(argv[1]);if(N<9||N%2==0)return 2;string mode=argv[2];auto t=Clock::now();Window w(N);Stats st;Z g;
 if(mode=="phase"||mode=="flat"||mode=="coarse")g=phase_search(w,mode=="flat",st,mode=="coarse"?16:1024);
 else if((mode=="thin"||mode=="thin_gmp")&&(argc==6||argc==7)){Z H(argv[3]);int fb=atoi(argv[4]),lp=atoi(argv[5]);unsigned shells=argc==7?atoi(argv[6]):1;if(H<0||fb<10||lp<1||U(fb)*lp>3000000000ULL||shells<1||shells>64)return 2;g=thin_search(w,H,fb,lp,st,shells,mode=="thin_gmp");}
 else return 2;
 if(g!=0&&(g<=1||g>=N||N%g!=0))abort();
 cout<<"RESULT "<<g<<" "<<chrono::duration<double>(Clock::now()-t).count()<<" rows "<<st.rows<<" sites "<<st.sites<<" visits "<<st.visits<<" squares "<<st.squares<<" chunks "<<st.chunks<<" bands "<<st.bands<<"\n";
}

#endif
