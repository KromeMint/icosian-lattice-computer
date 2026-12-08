#pragma once
#include <array>
#include <cassert>
#include <cstdint>
#include <vector>
namespace disc_wheel {
using U=uint64_t;using W=__uint128_t;using Z=__int128_t;
static unsigned residue(Z v,unsigned m){Z r=v%m;return unsigned(r<0?r+m:r);}
struct Lane {
 unsigned m=0;std::vector<W> table;std::vector<unsigned char> sq;
 Lane(unsigned mod,Z ss):m(mod),table(m*m),sq(m){
  for(unsigned x=0;x<m;++x)sq[x*x%m]=1;
  unsigned dd=residue(2*ss,m);
  for(unsigned z=0;z<m;++z)for(unsigned d=0;d<m;++d){
   U p=0;unsigned a=z,b=d;
   for(unsigned k=0;k<m;++k){
    if(sq[a])p|=U(1)<<k;
    a+=b;if(a>=m)a-=m;
    b+=dd;if(b>=m)b-=m;
   }
   assert(a==z&&b==d);
   W r=0;for(unsigned j=0;j<128;j+=m)r|=W(p)<<j;
   table[z*m+d]=r;
  }
 }
 W pattern(Z z,Z d)const{return table[residue(z,m)*m+residue(d,m)];}
};
struct Wheel {
 static constexpr unsigned K=5;
 std::array<Lane,K> lanes;
 explicit Wheel(Z ss):lanes{Lane(64,ss),Lane(63,ss),Lane(55,ss),Lane(17,ss),Lane(19,ss)}{}
 struct Cursor{
  std::array<W,K> p;std::array<unsigned,K> phase{};
 };
 template<unsigned M> static unsigned fixed(Z v){Z r=v%M;return unsigned(r<0?r+M:r);}
 Cursor seed(Z z,Z d)const{
  Cursor c;
  c.p[0]=lanes[0].table[fixed<64>(z)*64+fixed<64>(d)];
  c.p[1]=lanes[1].table[fixed<63>(z)*63+fixed<63>(d)];
  c.p[2]=lanes[2].table[fixed<55>(z)*55+fixed<55>(d)];
  c.p[3]=lanes[3].table[fixed<17>(z)*17+fixed<17>(d)];
  c.p[4]=lanes[4].table[fixed<19>(z)*19+fixed<19>(d)];
  return c;
 }
 U mask(Cursor&c)const{
  U t=~U(0);
  for(unsigned i=0;i<K;++i){
   t&=U(c.p[i]>>c.phase[i]);
   c.phase[i]+=64%lanes[i].m;if(c.phase[i]>=lanes[i].m)c.phase[i]-=lanes[i].m;
  }
  return t;
 }
 bool test(Z z)const{for(const auto&l:lanes)if(!l.sq[residue(z,l.m)])return false;return true;}
};
}
