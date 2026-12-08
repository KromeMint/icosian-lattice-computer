#pragma once
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <vector>
#include <utility>
namespace chart_orbits{
using U=uint64_t;using I=int64_t;using W=__uint128_t;
static U inverse(U a,U s){I r=s,v=a,x=0,y=1;while(v){I k=r/v,t=r-k*v;r=v;v=t;t=x-k*y;x=y;y=t;}assert(r==1);return (x%I(s)+s)%s;}
static std::vector<U> roots(U s){
 std::vector<U> rr{0};U m=1,n=s;
 auto sew=[&](U p,U pe){
  std::vector<U> local{1};
  if(pe>2)local.push_back(pe-1);
  if(p==2&&pe>=8){local.push_back(1+pe/2);local.push_back(pe/2-1);}
  U iv=inverse(m%pe,pe);
  std::vector<U> next;
  for(U a:rr)for(U b:local){U k=U(W((b+pe-a%pe)%pe)*iv%pe);next.push_back(a+m*k);}
  rr.swap(next);m*=pe;
 };
 for(U p=2;p*p<=n;++p)if(n%p==0){U pe=1;do{n/=p;pe*=p;}while(n%p==0);sew(p,pe);}
 if(n>1)sew(n,n);
 assert(m==s);
 std::sort(rr.begin(),rr.end());
 assert(std::adjacent_find(rr.begin(),rr.end())==rr.end());
 for(U a:rr)assert(W(a)*a%s==1);
 return rr;
}
struct Orbits{
 U s;std::vector<U> all,half;
 explicit Orbits(U s):s(s),all(roots(s)){for(U z:all)if(z<s-z)half.push_back(z);assert(half.size()*2==all.size());}
 U fold(U a)const{return std::min(a,s-a);}
 bool representative(U a,U b)const{
  if(a>b||a>s-a||a>s-b)return false;
  for(U z:half){if(z==1)continue;if(fold(a*z%s)<a||fold(b*z%s)<a)return false;}
  return true;
 }
 struct Member{U a,iv;bool swap_axes;};
 void members(U a,U b,U iv,U biv,std::vector<Member>&out)const{
  out.clear();
  for(U z:all){
   U aa=z*a%s,bb=z*b%s;
   if(aa<=bb)out.push_back({aa,z*iv%s,false});
   else out.push_back({bb,z*biv%s,true});
  }
  std::sort(out.begin(),out.end(),[](const Member&a,const Member&b){return a.a<b.a;});
  out.erase(std::unique(out.begin(),out.end(),[](const Member&a,const Member&b){return a.a==b.a;}),out.end());
 }
};
}
