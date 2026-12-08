#pragma once
#include "discriminant_wheel.hpp"
#ifndef EXTRA_LANES
#define EXTRA_LANES 4
#endif
static_assert(EXTRA_LANES>=0&&EXTRA_LANES<=8);
namespace disc_wheel {
// The additional periods are pairwise coprime with the original five.
// From the absolute block offset we recover the phase even when earlier lanes
// made that block empty. Empty blocks never require later lane evaluation.
struct PhaseWheel {
 static constexpr std::array<unsigned,8> mods{23,29,31,37,41,43,47,53};
 Wheel base;
 std::vector<Lane> extra;
 explicit PhaseWheel(Z ss):base(ss){
  for(unsigned i=0;i<EXTRA_LANES;++i)extra.emplace_back(mods[i],ss);
 }
 struct Cursor{
  Wheel::Cursor base;
  std::array<W,EXTRA_LANES> patterns;
  U block=0;
 };
 template<unsigned M> static W pattern(const Lane& l,Z z,Z d){return l.table[Wheel::fixed<M>(z)*M+Wheel::fixed<M>(d)];}
 Cursor seed(Z z,Z d)const{
  Cursor c;c.base=base.seed(z,d);
#define SEED(I,M) if constexpr(EXTRA_LANES>I)c.patterns[I]=pattern<M>(extra[I],z,d);
  SEED(0,23) SEED(1,29) SEED(2,31) SEED(3,37)
  SEED(4,41) SEED(5,43) SEED(6,47) SEED(7,53)
#undef SEED
  return c;
 }
 U mask(Cursor& c)const{
  U t=base.mask(c.base);
  U off=64*c.block++;
#define FILTER(I,M) if constexpr(EXTRA_LANES>I){if(!t)return 0;t&=U(c.patterns[I]>>(off%M));}
  FILTER(0,23) FILTER(1,29) FILTER(2,31) FILTER(3,37)
  FILTER(4,41) FILTER(5,43) FILTER(6,47) FILTER(7,53)
#undef FILTER
  return t;
 }
 bool test(Z z)const{
  if(!base.test(z))return false;
  for(auto& l:extra)if(!l.sq[residue(z,l.m)])return false;
  return true;
 }
};
}
