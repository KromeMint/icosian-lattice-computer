#define main solver_main
#include "dual_wedge_mesh_fast.cpp"
#undef main
int main(){
 // 2 is a quadratic residue on both 7 and 17. Select one root and one inequivalent orientation.
 Solver s(Z(119),1,10,32,16,10,1,2,1);s.fb={{2,0,0,true},{3,0,0,true}};s.nb=3;s.basis.resize(3);s.vertex(1);
 vector<unsigned> roots;for(unsigned a=0;a<119;++a)if(a*a%119==2)roots.push_back(a);assert(roots.size()==4);
 U r=roots[0],v=0;for(U a:roots)if(a!=r&&a+r!=119){v=a;break;}assert(v);
 assert(!s.add_unique(Rel{iz(r),{{1,1}},1,1},true));
 assert(!s.add_unique(Rel{iz((3*r)%119),{{1,1},{2,2}},1,1},true));
 assert(s.duplicates==1&&s.rel.size()==1&&s.found==0);
 assert(!s.add_unique(Rel{iz((119-3*r%119)%119),{{1,1},{2,2}},1,1},true));
 assert(s.duplicates==2&&s.rel.size()==1);
 assert(s.add_unique(Rel{iz((3*v)%119),{{1,1},{2,2}},1,1},true));assert(s.found==7||s.found==17);
 // Force a lookup collision against a DIFFERENT exact signed kernel.
 Solver collision(Z(119),1,10,32,16,10,1,2,1);collision.fb={{2,0,0,true},{3,0,0,true}};collision.nb=3;collision.basis.resize(3);collision.vertex(1);
 assert(!collision.add_unique(Rel{iz(r),{{1,1}},1,1},true));
 Rel identity{Z(1),{},1,1};collision.kernel_seen.emplace(collision.kernel_hash(identity),0);
 assert(!collision.add_unique(identity,true));assert(collision.rel.size()==2&&collision.duplicates==0);
 cout<<"FORCED_HASH_COLLISION PASS: distinct exact kernel retained\n";
 // Exact parity hashing must cancel the same prime in two distinct lanes/entries.
 Rel a{Z(1),{{1,1},{2,2},{1,1}},3,3},b{Z(1),{},1,1};assert(s.kernel_hash(a)==s.kernel_hash(b));assert(s.kernel(s.valuation(a))==s.kernel(s.valuation(b)));
 cout<<"DEDUP_TEST PASS: square-scaled duplicate, reflected duplicate, distinct modular orientation, residual cancellation\n";
 mt19937_64 rand(20261208);size_t n=0;
 for(int i=0;i<500;++i){Z N=iz(rand()|1),k=iz(1+rand()%30),a=iz(1+rand()%1000000),b=iz(rand());RectFamily f(N,k,a,b);Z r=1,s=1;
  for(int j=0;j<30;++j){assert(f.constant()==4*(b*b-k*N)&&f.linear()==8*a*b&&f.quadratic()==4*a*a);
   assert(r*r*f.origin.x+r*s*f.origin.y+s*s*f.origin.z==N);
   assert(r*r*f.step.x+r*s*f.step.y+s*s*f.step.z==0);
   f.lift();Z t=r+s;r=s;s=t;++n;}
 }
 cout<<"RECTANGLE_COMPILER PASS "<<n<<" transported coefficient identities\n";
}
