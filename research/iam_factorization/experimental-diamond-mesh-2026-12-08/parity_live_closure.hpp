#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <chrono>
#include <condition_variable>
#include <functional>
#include <iostream>
#include <mutex>
#include <numeric>
#include <thread>
#include <vector>

// Reversible pivot swaps + only live-row choice logs.
// Coordinate order: lowest original incidence first.
namespace parity_live {
using Word=uint64_t;
struct Fold {
 std::array<int,8> swap_at{};
 unsigned rank=0;
 std::vector<uint8_t> choice; // current live positions, after pivot swaps
};
class Workers {
 int n;
 std::vector<std::thread> pool;
 std::condition_variable work,done;
 std::mutex m;
 std::function<void(int)> fn;
 unsigned epoch=0;
 int pending=0;bool stop=false;
 public:
 explicit Workers(int n):n(std::max(1,n)){
  for(int i=1;i<this->n;++i)pool.emplace_back([this,i]{
   unsigned seen=0;
   std::unique_lock<std::mutex> lock(m);
   for(;;){
    work.wait(lock,[&]{return stop||epoch!=seen;});
    if(stop)return;
    seen=epoch;
    // fn is immutable until all workers report completion.
    lock.unlock();fn(i);lock.lock();
    if(!--pending)done.notify_one();
   }
  });
 }
 ~Workers(){
  {std::lock_guard<std::mutex> lock(m);stop=true;}
  work.notify_all();for(auto&t:pool)t.join();
 }
 template<class F> void apply(F f){
  if(n==1){f(0);return;}
  {std::lock_guard<std::mutex> lock(m);fn=f;pending=n-1;++epoch;}
  work.notify_all();f(0);
  std::unique_lock<std::mutex> lock(m);done.wait(lock,[&]{return !pending;});
 }
 int size()const{return n;}
};
template<class Recover>
bool close(const std::vector<std::vector<int>>& sparse,int cols,Recover recover,
           bool report=true,int workers=1,bool degree_order=true) {
 const size_t n=sparse.size(),W=(cols+63)/64;
 const auto begin=std::chrono::steady_clock::now();
 std::vector<int> degree(cols),column_order(cols),remap(cols);
 std::iota(column_order.begin(),column_order.end(),0);
 if(degree_order){
  for(const auto&r:sparse)for(int j:r){assert(j>=0&&j<cols);++degree[j];}
  std::stable_sort(column_order.begin(),column_order.end(),[&](int a,int b){return degree[a]>degree[b];});
 }
 for(int k=0;k<cols;++k)remap[column_order[k]]=k;
 std::vector<Word> matrix(n*W);
 for(size_t i=0;i<n;++i)for(int j:sparse[i]){
  assert(j>=0&&j<cols);j=remap[j];matrix[i*W+j/64]^=Word(1)<<(j%64);
 }
 std::vector<int> order(n);std::iota(order.begin(),order.end(),0);size_t live=n;
 std::vector<Fold> folds;folds.reserve((cols+7)/8);
 std::vector<Word> tab(256*W);
 size_t reductions=0,recorded=0;Workers team(workers);
 std::vector<size_t> counts(team.size());
 for(int block=(cols+7)/8-1;block>=0&&live;--block){
  const int word=block/8,shift=8*(block%8);
  const size_t len=word+1;
  const unsigned width=std::min(8,cols-8*block);
  auto proj=[&](int id){return unsigned((matrix[size_t(id)*W+word]>>shift)&255);};
  std::array<int,256> inv;inv.fill(-1);inv[0]=0;
  std::array<unsigned,256> key{};Fold f;
  unsigned count=1;
  for(size_t i=0;i<live&&f.rank<width;){
   int id=order[i];unsigned v=proj(id);
   if(inv[v]>=0){++i;continue;}
   f.swap_at[f.rank++]=i;
   const Word *p=matrix.data()+size_t(id)*W;
   for(unsigned k=0;k<count;++k){
    unsigned g=key[k]^v;assert(inv[g]<0);key[count+k]=g;inv[g]=count+k;
    Word *dst=tab.data()+size_t(count+k)*W;
    const Word *src=tab.data()+size_t(k)*W;
    for(size_t j=0;j<len;++j)dst[j]=src[j]^p[j];
   }
   count*=2;std::swap(order[i],order[--live]);
  }
  if(!f.rank)continue;
  f.choice.resize(live);recorded+=live;
  auto reduce=[&](size_t lo,size_t hi){
   size_t nr=0;
   for(size_t i=lo;i<hi;++i){
    int id=order[i];int k=inv[proj(id)];assert(k>=0);
    if(!k)continue;
    f.choice[i]=uint8_t(k);++nr;
    Word *dst=matrix.data()+size_t(id)*W;
    const Word *src=tab.data()+size_t(k)*W;
    for(size_t j=0;j<len;++j)dst[j]^=src[j];
    assert(proj(id)==0);
   }return nr;
  };
  if(team.size()>1&&live*len>=200000){
   team.apply([&](int i){counts[i]=reduce(live*i/team.size(),live*(i+1)/team.size());});
   reductions+=std::accumulate(counts.begin(),counts.end(),size_t(0));
  }else reductions+=reduce(0,live);
  folds.push_back(std::move(f));
 }
 if(report)std::cerr<<"LIVE_BLOCK_CLOSURE "<<n<<" "<<cols<<" rank "<<n-live<<" nullity "<<live<<" reductions "<<reductions<<" log_bytes "<<recorded<<" workers "<<team.size()<<" degree "<<degree_order<<" block_s "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count()<<"\n";
 // A selection vector is indexed by positions, not row IDs. Reverse each
 // local pivot choice and then reverse its positional swaps.
 for(size_t id=0;id<live;++id){
  for(size_t j=0;j<W;++j)assert(matrix[size_t(order[id])*W+j]==0);
  std::vector<unsigned char> select(n);select[id]=1;
  for(size_t t=folds.size();t-->0;){
   auto &f=folds[t];size_t l=f.choice.size();unsigned mask=0;
   for(size_t j=0;j<l;++j)if(select[j])mask^=f.choice[j];
   for(unsigned k=0;k<f.rank;++k)if(mask&(1u<<k))select[l+f.rank-1-k]^=1;
   for(unsigned k=f.rank;k-->0;)std::swap(select[f.swap_at[k]],select[l+f.rank-1-k]);
  }
  std::vector<Word> comb((n+63)/64);
  for(size_t j=0;j<n;++j)if(select[j])comb[j/64]^=Word(1)<<(j%64);
  if(recover(comb))return true;
 }
 return false;
}
}
