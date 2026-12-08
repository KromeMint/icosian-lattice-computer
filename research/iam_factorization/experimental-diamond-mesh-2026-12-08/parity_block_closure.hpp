#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>

// Exact projected 8-coordinate elimination. Pivot rows stay in their state
// on entry to this block. The lookup maps a projection to its unique pivot
// subset; the full row is reduced only once. No dense selection matrix.
namespace parity_blocks {
using Word=uint64_t;
struct Fold {
 std::array<int,8> piv{};
 unsigned rank=0;
 std::vector<uint8_t> choice; // indexed by stable core row ID
};
template<class Recover>
bool close(const std::vector<std::vector<int>>& sparse,int cols,Recover recover,
           bool report=true) {
 const size_t n=sparse.size(),W=(cols+63)/64;
 const auto begin=std::chrono::steady_clock::now();
 std::vector<Word> matrix(n*W);
 for(size_t i=0;i<n;++i)for(int j:sparse[i]){
  assert(j>=0&&j<cols);matrix[i*W+j/64]^=Word(1)<<(j%64);
 }
 std::vector<int> active(n);std::iota(active.begin(),active.end(),0);
 std::vector<Fold> folds;folds.reserve((cols+7)/8);
 std::vector<Word> tab(256*W);
 size_t reductions=0,recorded=0;
 for(int block=(cols+7)/8-1;block>=0&&!active.empty();--block){
  const int word=block/8,shift=8*(block%8);
  const size_t len=word+1;
  const unsigned width=std::min(8,cols-8*block);
  auto proj=[&](int id){return unsigned((matrix[size_t(id)*W+word]>>shift)&255);};
  std::array<int,256> inv;inv.fill(-1);inv[0]=0;
  std::array<unsigned,256> key{};Fold f;
  unsigned count=1;
  // Choose only rows with an independent projection. No full-row changes.
  for(size_t i=0;i<active.size()&&f.rank<width;){
   int id=active[i];unsigned v=proj(id);
   if(inv[v]>=0){++i;continue;}
   f.piv[f.rank++]=id;
   const Word *p=matrix.data()+size_t(id)*W;
   for(unsigned k=0;k<count;++k){
    unsigned g=key[k]^v;assert(inv[g]<0);key[count+k]=g;inv[g]=count+k;
    Word *dst=tab.data()+size_t(count+k)*W;
    const Word *src=tab.data()+size_t(k)*W;
    for(size_t j=0;j<len;++j)dst[j]=src[j]^p[j];
   }
   count*=2;
   active[i]=active.back();active.pop_back();
  }
  if(!f.rank)continue;
  f.choice.resize(n);
  recorded+=n;
  // All surviving rows' projections must be in the selected span.
  for(int id:active){
   const unsigned v=proj(id);
   int k=inv[v];assert(k>=0);
   if(!k)continue;
   f.choice[id]=uint8_t(k);++reductions;
   Word *dst=matrix.data()+size_t(id)*W;
   const Word *src=tab.data()+size_t(k)*W;
   for(size_t j=0;j<len;++j)dst[j]^=src[j];
   assert(proj(id)==0);
  }
  folds.push_back(std::move(f));
 }
 if(report)std::cerr<<"BLOCK_CLOSURE "<<n<<" "<<cols<<" rank "<<n-active.size()<<" nullity "<<active.size()<<" reductions "<<reductions<<" log_bytes "<<recorded<<" block_s "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count()<<"\n";
 // Each leftover row is zero; reverse its exact local pivot coefficients.
 for(int id:active){
  for(size_t j=0;j<W;++j)assert(matrix[size_t(id)*W+j]==0);
  std::vector<unsigned char> select(n);select[id]=1;
  for(size_t t=folds.size();t-->0;){
   auto &f=folds[t];unsigned mask=0;
   for(size_t j=0;j<n;++j)if(select[j])mask^=f.choice[j];
   for(unsigned k=0;k<f.rank;++k)if(mask&(1u<<k))select[f.piv[k]]^=1;
  }
  std::vector<Word> comb((n+63)/64);
  for(size_t j=0;j<n;++j)if(select[j])comb[j/64]^=Word(1)<<(j%64);
  if(recover(comb))return true;
 }
 return false;
}
}
