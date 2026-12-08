#include "parity_block_closure.hpp"
#include <random>
#include <set>
#include <iostream>
using namespace std;
using U=uint64_t;
int main(){
 mt19937_64 rng(123911);
 size_t tests=0,relations=0;
 for(int t=0;t<1600;++t){
  int n=rng()%12+1,m=rng()%25;
  vector<vector<int>> a(n);
  vector<U> v(n);
  for(int i=0;i<n;++i)for(int j=0;j<m;++j)if(rng()%5<(t%5+1)){
   v[i]^=1ULL<<j;a[i].push_back(j);
  }
  set<U> expected,got{0};
  for(U x=0;x<(1ULL<<n);++x){U y=0;for(int i=0;i<n;++i)if(x>>i&1)y^=v[i];if(!y)expected.insert(x);}
  parity_blocks::close(a,m,[&](const vector<U>& b){
   assert(b.size()==1&&b[0]!=0);
   assert(expected.count(b[0])&&!got.count(b[0]));
   auto old=got;for(U x:old)got.insert(x^b[0]);++relations;return false;
  },false);
  assert(got==expected);++tests;
 }
 // Independent reference rank and each emitted dependency for multiword matrices.
 size_t large=0;
 for(int t=0;t<200;++t){
  int n=rng()%135+1,m=rng()%137;
  vector<vector<int>> a(n);
  vector<vector<U>> v(n,vector<U>((m+63)/64));
  for(int i=0;i<n;++i)for(int j=0;j<m;++j)if(rng()%7<1+(t%6)){a[i].push_back(j);v[i][j/64]^=1ULL<<(j%64);}
  vector<vector<U>> base(m);int rank=0;
  for(auto w:v){
   for(int j=m-1;j>=0;--j)if(w[j/64]>>(j%64)&1){
    if(base[j].empty()){base[j]=w;++rank;break;}
    for(size_t k=0;k<w.size();++k)w[k]^=base[j][k];
   }
  }
  vector<vector<U>> sb(n);int nullity=0;
  parity_blocks::close(a,m,[&](const vector<U>& b){
   vector<U> sum((m+63)/64);
   for(int i=0;i<n;++i)if(b[i/64]>>(i%64)&1)for(size_t j=0;j<sum.size();++j)sum[j]^=v[i][j];
   for(U w:sum)assert(!w);
   auto z=b;bool independent=false;
   for(int i=n-1;i>=0;--i)if(z[i/64]>>(i%64)&1){
    if(sb[i].empty()){sb[i]=z;independent=true;break;}
    for(size_t j=0;j<z.size();++j)z[j]^=sb[i][j];
   }
   assert(independent);++nullity;return false;
  },false);
  assert(nullity==n-rank);++large;
 }
 cout<<"PASS exhaustive "<<tests<<" independent_dependencies "<<relations<<" multiword "<<large<<"\n";
}
