#pragma once
#include "discriminant_wheel.hpp"
#include <numeric>
#include <algorithm>
// Odd, invertible leading-square phase: one table row per completed-square
// constant, arbitrary starting phase. Nonunit moduli retain the direct table.
namespace shift_wheel {
using namespace disc_wheel;
static unsigned inverse(unsigned a,unsigned m){
 int x=0,y=1,r=m,v=a;
 while(v){int k=r/v,t=r-k*v;r=v;v=t;t=x-k*y;x=y;y=t;}
 assert(r==1);return (x%int(m)+m)%m;
}
struct ShiftLane{
 unsigned m,words,iss,i2ss;std::vector<unsigned char> sq;std::vector<U> tab;
 ShiftLane(unsigned mod,Z ss):m(mod),words((m+126)/64),iss(inverse(residue(ss,m),m)),i2ss(inverse(residue(2*ss,m),m)),sq(m),tab(size_t(m)*words){
  std::vector<unsigned> ts(m+63);
  for(unsigned i=0;i<m;++i)sq[i*i%m]=1;
  for(unsigned i=0;i<ts.size();++i)ts[i]=i*i%m;
  for(unsigned e=0;e<m;++e){
   U *p=tab.data()+size_t(e)*words;
   for(unsigned t=0;t<ts.size();++t){unsigned a=ts[t]+e;if(a>=m)a-=m;if(sq[a])p[t/64]|=U(1)<<(t%64);}
  }
 }
 std::pair<const U*,unsigned> seed(Z d,Z slope,Z ss)const{
  unsigned h=residue(slope-ss,m)*i2ss%m;
  unsigned e=(residue(d,m)*iss%m+m-h*h%m)%m;
  return {tab.data()+size_t(e)*words,h};
 }
 U mask(const U*p,unsigned&phase)const{
  unsigned j=phase/64,q=phase%64;U v=p[j]>>q;
  if(q)v|=p[j+1]<<(64-q);
  phase+=64;while(phase>=m)phase-=m;
  return v;
 }
};
struct Wheel{
 Z ss;std::vector<Lane> direct;std::vector<ShiftLane> shifted;
 struct Cursor{
  std::array<W,10> d{};std::array<unsigned,10> dphase{};
  std::array<const U*,2> p{};std::array<unsigned,2> phase{};
 };
 explicit Wheel(Z square):ss(square){
  direct.emplace_back(64,ss);
  // Disjoint arithmetic moduli. Singular odd lanes use the exact two-seed
  // table; invertible lanes are grouped until the table size bound.
  std::array<unsigned,10> base{9,5,7,11,13,17,19,23,29,31};
  unsigned d=1;std::array<unsigned,2> a{1,1};
  for(unsigned p:base){
   if(std::gcd(residue(ss,p),p)!=1){
    if(d*p>64){direct.emplace_back(d,ss);d=1;}
    d*=p;
   }else{
    int i=(a[0]<=a[1])?0:1;
    if(a[i]*p<=4096)a[i]*=p;
    else if(a[1-i]*p<=4096)a[1-i]*=p;
   }
  }
  if(d>1)direct.emplace_back(d,ss);
  for(unsigned m:a)if(m>1)shifted.emplace_back(m,ss);
 }
 Cursor seed(Z z,Z d)const{
  Cursor c;
  for(unsigned i=0;i<direct.size();++i)c.d[i]=direct[i].pattern(z,d);
  for(unsigned i=0;i<shifted.size();++i){auto p=shifted[i].seed(z,d,ss);c.p[i]=p.first;c.phase[i]=p.second;}
  return c;
 }
 U mask(Cursor&c)const{
  U t=~U(0);
  for(unsigned i=0;i<direct.size();++i){
   t&=U(c.d[i]>>c.dphase[i]);c.dphase[i]+=64%direct[i].m;
   if(c.dphase[i]>=direct[i].m)c.dphase[i]-=direct[i].m;
  }
  for(unsigned i=0;i<shifted.size();++i)t&=shifted[i].mask(c.p[i],c.phase[i]);
  return t;
 }
 bool test(Z z)const{
  for(const auto&l:direct)if(!l.sq[residue(z,l.m)])return false;
  for(const auto&l:shifted)if(!l.sq[residue(z,l.m)])return false;
  return true;
 }
};
}
