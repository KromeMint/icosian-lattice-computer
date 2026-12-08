#include "parity_block_closure.hpp"
#include "parity_live_closure.hpp"
#include <fstream>
#include <string>
using namespace std;using U=uint64_t;
using Clock=chrono::steady_clock;
int main(int argc,char**argv){
 if(argc!=3)return 2;
 ifstream in(argv[1],ios::binary);
 uint32_t n,m;in.read(reinterpret_cast<char*>(&n),4);in.read(reinterpret_cast<char*>(&m),4);
 vector<vector<int>> rows(n);
 for(auto&r:rows){uint32_t l;in.read(reinterpret_cast<char*>(&l),4);r.resize(l);
 for(int&x:r){uint32_t v;in.read(reinterpret_cast<char*>(&v),4);x=v;assert(x>=0&&x<int(m));}}
 if(!in)abort();
 string mode=argv[2];
 vector<int> degree(m),order(m),remap(m);iota(order.begin(),order.end(),0);
 for(auto&r:rows)for(int v:r)++degree[v];
 if(mode=="block-degree"){
  // The engine processes high index first; low degree goes high.
  stable_sort(order.begin(),order.end(),[&](int a,int b){return degree[a]>degree[b];});
  for(int i=0;i<int(m);++i)remap[order[i]]=i;
  for(auto&r:rows)for(int&v:r)v=remap[v];
 }
 size_t count=0;
 auto begin=Clock::now();
 auto verify=[&](const vector<U>&comb){
  vector<U> sum((m+63)/64);
  for(size_t k=0;k<comb.size();++k)for(U x=comb[k];x;x&=x-1){
   size_t i=64*k+__builtin_ctzll(x);assert(i<rows.size());for(int j:rows[i])sum[j/64]^=1ULL<<(j%64);
  }
  for(U w:sum)assert(w==0);
  ++count;return false;
 };
 if(mode=="scalar"){
  struct Basis{vector<U>v,c;};vector<Basis> bs(m);
  for(size_t i=0;i<n;++i){
   vector<U> v((m+63)/64),c(i/64+1);c[i/64]=1ULL<<(i%64);
   for(int j:rows[i])v[j/64]^=1ULL<<(j%64);
   bool fresh=false;
   for(int k=int(v.size())-1;k>=0&&!fresh;--k)while(v[k]){
    int j=k*64+63-__builtin_clzll(v[k]);auto&b=bs[j];
    if(b.v.empty()){v.resize(k+1);b.v=move(v);b.c=move(c);fresh=true;break;}
    for(int h=0;h<=k;++h)v[h]^=b.v[h];
    for(size_t h=0;h<b.c.size();++h)c[h]^=b.c[h];
   }
   if(!fresh)verify(c);
  }
 }else if(mode.rfind("live",0)==0)parity_live::close(rows,m,verify,true,stoi(mode.substr(4)),true);
 else parity_blocks::close(rows,m,verify);
 cout<<"REPLAY "<<mode<<" "<<n<<" "<<m<<" nullity "<<count<<" seconds "<<chrono::duration<double>(Clock::now()-begin).count()<<"\n";
}
