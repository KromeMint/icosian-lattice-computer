// Torsion-preserving complementary chord sectors. N-only.
// Same exact x-only search as the rational control.
#define main legacy_h30_main
#ifndef CLOCK_PERIOD
#define CLOCK_PERIOD 2310
#endif
#include "h30_golden_euclidean_closure.cpp"
#undef main
struct Split {Z a,b,c,d,A,B,xp,yp,xm,ym;};
int main(int argc,char**argv){
 if(argc!=7)return 2;
 Z N(argv[1]);U B1=std::stoull(argv[2]),B2=std::stoull(argv[3]),limit=std::stoull(argv[4]),key=std::stoull(argv[5]);std::string mode=argv[6];
 assert(N>5&&N%2==1&&B1>=D/2&&B2>=B1&&B2<=50000000&&limit>0);
 assert(mode=="chord"||mode=="paired"||mode=="independent"||mode=="suyama");
 auto primes=sieve(B2);std::mt19937_64 rng(key), chord_rng(key^0x7f9dc130afa8e19bULL);auto start=std::chrono::steady_clock::now();
 U used=0,checks=0,attempts=0,chord_tries=0,selected=0;
 auto elapsed=[&](){return std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();};
 Ring r{N,false};std::vector<U> js;for(U j=1;j<D/2;++j)if(std::gcd(j,D)==1)js.push_back(j);
 for(U id=0;used<limit&&id<3*limit;++id){
  ++attempts;
  Split s{};s.a=2+rng()%1000000000;s.b=2+rng()%1000000000;s.c=2+rng()%1000000000;s.d=2+rng()%1000000000;
  std::string sector="setup"; Z sigma=0,slope=0,delta=0,S=0,T=0,W=0;
  auto report=[&](const char*stage,const Z&v,const Z&factor,U m,U j,U pl,U pr){
   std::cout<<"FACTOR "<<factor<<" stage "<<stage<<" mode "<<mode<<" family "<<id<<" sector "<<sector<<" a "<<s.a<<" b "<<s.b<<" c "<<s.c<<" d "<<s.d<<" A "<<s.A<<" B "<<s.B<<" xp "<<s.xp<<" yp "<<s.yp<<" xm "<<s.xm<<" ym "<<s.ym<<" sigma "<<sigma<<" D "<<D<<" slope "<<slope<<" delta "<<delta<<" S "<<S<<" T "<<T<<" W "<<W<<" chord_tries "<<chord_tries<<" selected "<<selected<<" m "<<m<<" j "<<j<<" pl "<<pl<<" pr "<<pr<<" witness "<<v<<" lanes "<<used<<" attempts "<<attempts<<" muls "<<r.muls<<" checks "<<checks<<" sec "<<elapsed()<<std::endl;
  };
  auto test=[&](const char*stage,const Z&v,U m=0,U j=0,U pl=0,U pr=0){++checks;Z g=r.gcd(v);if(g>1&&g<N){report(stage,v,g,m,j,pl,pr);return 1;}return g==N?-1:0;};
  auto inv=[&](const Z&v){Z x;assert(mpz_invert(x.get_mpz_t(),v.get_mpz_t(),N.get_mpz_t()));return x;};
  auto M=[&](const Z&v){return r.mod(v);};
  int v=0;std::vector<std::pair<std::string,Z>> lanes;
  if(mode=="suyama"||mode=="chord"){
   sigma=s.a;Z u=M(sigma*sigma-5),w=M(4*sigma),u3=M(u*u*u),w3=M(w*w*w);
   Z Ac=M((w-u)*(w-u)*(w-u)*(3*u+w)),Cc=M(16*u3*w);
   for(const Z &value:std::vector<Z>{Cc,Ac,M(Ac-Cc),w3,u3}){v=test("setup",value);if(v)break;}if(v==1)return 0;if(v<0)continue;
   s.A=M(4*Ac*inv(Cc)-2);s.xp=M(u3*inv(w3));s.B=M(s.xp*(s.xp*s.xp+s.A*s.xp+1));
   v=test("setup",s.B);if(v==1)return 0;if(v<0)continue;
   lanes.push_back({"suyama",s.xp});
   if(mode=="chord"&&used+1<limit){
    for(unsigned trial=0;trial<64;++trial){
     ++chord_tries;slope=1+chord_rng()%1000000000;
     S=M(s.B*slope*slope-s.A-s.xp);Z a0=M(1-slope*s.xp);
     T=M(s.B*a0*a0*inv(s.xp));delta=M(S*S-4*T);
     v=test("chord_discriminant",delta);if(v==1)return 0;if(v<0)continue;
     if(mpz_jacobi(delta.get_mpz_t(),N.get_mpz_t())!=-1)continue;
     W=M(2+slope*(S-2*s.xp));Z di=inv(delta);
     s.xm=M(s.B*W*W*di-s.A-S);
     s.ym=M((W*(S-2*s.xm)*di-slope)*inv(Z(2)));
     assert(M(s.B*delta*s.ym*s.ym-s.xm*(s.xm*s.xm+s.A*s.xm+1))==0);
     v=test("chord_seed_y",s.ym);if(v==1)return 0;if(v<0)continue;
     lanes.push_back({"chord_minus",s.xm});++selected;break;
    }
   }
  }else{
   Z x0=M(s.a*s.a+5*s.b*s.b),x1=M(2*s.a*s.b),y0=M(s.c*s.c+5*s.d*s.d),y1=M(2*s.c*s.d);
   Z f0=M(s.a*x0+5*s.b*x1+s.a),f1=M(s.b*x0+s.a*x1+s.b);
   Z det=M(x0*y1-y0*x1);
   for(const Z& value:std::vector<Z>{Z(5),M(s.b),det}){v=test("setup",value);if(v)break;}if(v==1)return 0;if(v<0)continue;
   Z di=inv(det);s.B=M((x0*f1-x1*f0)*di);s.A=M((y0*f1-y1*f0)*di);
   v=test("setup",M(s.B*(s.A*s.A-4)));if(v==1)return 0;if(v<0)continue;
   Z t=M(s.d*inv(s.b)),u=M(s.c*inv(M(5*s.b)));
   s.xp=M(s.B*t*t-s.A-2*s.a);s.yp=M(t*(s.a-s.xp)-s.c);
   s.xm=M(5*s.B*u*u-s.A-2*s.a);s.ym=M(u*(s.a-s.xm)-s.d);
   assert(M(s.B*s.yp*s.yp-s.xp*(s.xp*s.xp+s.A*s.xp+1))==0);
   assert(M(5*s.B*s.ym*s.ym-s.xm*(s.xm*s.xm+s.A*s.xm+1))==0);
   lanes.push_back({"plus",s.xp});if(mode=="paired")lanes.push_back({"minus",s.xm});
  }
  for(auto &[name,x]:lanes){if(used==limit)break;sector=name;++used;
   Curve e{r,E{M((s.A+2)*inv(Z(4))),0},r.el(1),P{E{x,0},r.el(1)}};e.normalized=true;
   v=test("seed_x",x);if(v==1)return 0;if(v<0)continue;
   P q=e.seed;bool bad=false;
   for(U p=2;p<=B1;++p)if(primes[p]){U k=p;while(k<=B1/p)k*=p;q=e.times(k,q);v=test("stage1",q.z.a,k,0,p,0);if(v==1)return 0;if(v<0){bad=true;break;}}
   if(bad)continue;
#ifdef CHORD_DIAGNOSTIC
   std::cout<<"PROBE sector "<<sector<<" sigma "<<sigma<<" A "<<s.A<<" B "<<s.B<<" xp "<<s.xp<<" xm "<<s.xm<<" ym "<<s.ym<<" slope "<<slope<<" delta "<<delta<<" X "<<q.x.a<<" Z "<<q.z.a<<std::endl;
   continue;
#endif
   std::vector<P> baby;for(U j:js)baby.push_back(e.times(j,q));
   P step=e.times(D,q);v=test("step",step.z.a,D);if(v==1)return 0;if(v<0)continue;
   U first=(B1+D/2)/D,last=(B2+D/2)/D;
   P prev=e.times(first-1,step),cur=e.times(first,step);std::vector<Witness> batch;E acc=r.el(1);
   auto flush=[&](){if(batch.empty())return false;++checks;Z g=r.factor(acc);if(g>1)for(auto&w:batch)if(test("stage2",w.d.a,w.m,w.j,w.pl,w.pr)==1)return true;batch.clear();acc=r.el(1);return false;};
   for(U m=first;m<=last;++m){
    for(U i=0;i<js.size();++i){U j=js[i],l=m*D-j,h=m*D+j;U pl=l>B1&&l<=B2&&primes[l]?l:0,pr=h>B1&&h<=B2&&primes[h]?h:0;if(!pl&&!pr)continue;
     E d=r.sub(r.mul(cur.x,baby[i].z),r.mul(baby[i].x,cur.z));batch.push_back({d,m,j,pl,pr});acc=r.mul(acc,d);if(batch.size()==128&&flush())return 0;}
    if(m<last){P next=m==1?e.dbl(cur):e.add(cur,step,prev);prev=cur;cur=next;}
   }
   if(flush())return 0;
  }
 }
 std::cout<<"UNKNOWN 0 mode "<<mode<<" lanes "<<used<<" attempts "<<attempts<<" chord_tries "<<chord_tries<<" selected "<<selected<<" muls "<<r.muls<<" checks "<<checks<<" sec "<<elapsed()<<std::endl;
}
