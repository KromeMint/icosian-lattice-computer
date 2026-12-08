// Exact inverse of canonical golden-word product on balanced odd semiprimes.
// Domain N < 2^60, 1 < p <= q < 2p, p and q odd primes.
// No factor data is accepted. Floating point is used only as a corrected
// initial integer square-root guess; all accepted arithmetic is exact.
#include <cstdint>
#include <iostream>
#include <numeric>
#include <cmath>
#include <chrono>
#include <algorithm>
#include <string>
#include <vector>
using U=uint64_t; using V=__uint128_t; using I=__int128_t;
U root(V n){
 U r=(U)sqrtl((long double)n);
 while(V(r+1)*(r+1)<=n)++r;
 while(V(r)*r>n)--r;
 return r;
}
int main(int argc,char**argv){
 if(argc!=3)return 2;
 U N=std::stoull(argv[1]);std::string mode=argv[2];
 if(N<9||!(N&1)||N>=(1ULL<<60))return 2;
 auto t=std::chrono::steady_clock::now();
 U S=root((V(9)*N+1)/2);if(V(S)*S<(V(9)*N+1)/2)++S;
 // phi^-1 rational convergent is exact on all positive integer floors
 // used here; denominator exceeds the largest possible argument.
 U r=1,s=1;while(s<=3*N+2*S+3){U z=r+s;r=s;s=z;}
 U lo=N-S+V(2*N+S)*r/s+1,hi=lo+S-1;
 U d=0,count=0,passed=0,squares=0,visited=0;
 if(mode=="tiles"||mode=="tiles_plus"){
  constexpr U L=64*63,W=L/64;
  U l=2*r-s,u=3*r-s;V h=V(lo+1)*r;U a=h/s,rem=h%s;
  I D=I(lo-N)*(lo-N)-I(4)*N*(a-N);
  U rq[L+1],rr[L+1];
  for(U j=0;j<=L;++j){V z=V(j)*r;rq[j]=z/s;rr[j]=z%s;}
  // Exact conjugate phase partition: each site has at most two half-open
  // active intervals (one per carry). Sweep their endpoints as bit flips.
  struct Event{U t;unsigned i;};
  std::vector<Event> ev;
  for(U j=0;j<L;++j)for(U c=0;c<2;++c){
   I x=std::max(I(0),I(l)+I(c)*s-rr[j]),y=std::min(I(s),I(u)+I(c)*s-rr[j]);
   if(x<y){ev.push_back({U(x),unsigned(c*L+j)});if(y<I(s))ev.push_back({U(y),unsigned(c*L+j)});}
  }
  std::sort(ev.begin(),ev.end(),[](auto a,auto b){return a.t<b.t;});
  std::vector<U> thresh={0},phase(2*W),bits(2*W);
  for(size_t k=0;k<ev.size();){
   U t=ev[k].t;
   do{auto i=ev[k++].i;bits[i/64]^=U(1)<<(i%64);}while(k<ev.size()&&ev[k].t==t);
   if(!t)std::copy(bits.begin(),bits.end(),phase.begin());
   else{thresh.push_back(t);phase.insert(phase.end(),bits.begin(),bits.end());}
  }
  // No joint modulus product or duplicate phase search: independent exact
  // residue bitsets are intersected against the two actual carry channels.
  struct ModTile{
   U m,shift;std::vector<U> base;std::vector<bool> sq;
   std::vector<std::vector<U>> cache;
   ModTile(U m,U N,const U* q):m(m),shift((m-(V(4)*N)%m)%m),base(L),sq(m),cache(m*m){
    for(U j=0;j<m;++j)sq[j*j%m]=true;
    for(U j=0;j<L;++j)base[j]=((I(j)*j-I(4)*N*q[j])%m+m)%m;
   }
   const U* get(U b,I D){
    U B=b%m,d=(D%m+m)%m;auto&v=cache[B*m+d];
    if(v.empty()){
     v.assign(2*W,0);U slope=d,inc=2*B%m;
     for(U j=0;j<L;++j){
      U z=slope+base[j];if(z>=m)z-=m;U z1=z+shift;if(z1>=m)z1-=m;
      if(sq[z])v[j/64]|=U(1)<<(j%64);
      if(sq[z1])v[W+j/64]|=U(1)<<(j%64);
      slope+=inc;if(slope>=m)slope-=m;
     }
    }
    return v.data();
   }
  };
  ModTile t0(64,N,rq),t1(63,N,rq),t2(65,N,rq),t3(11,N,rq),t4(17,N,rq),t5(19,N,rq),t6(23,N,rq);
  bool extra=mode=="tiles_plus";
  bool done=false;
  for(U b=lo;b<=hi&&!done;b+=L){
   size_t idx=std::upper_bound(thresh.begin(),thresh.end(),rem)-thresh.begin()-1;
   const U* p=phase.data()+idx*2*W;
   const U* a0=t0.get(b-N,D),*a1=t1.get(b-N,D),*a2=t2.get(b-N,D),*a3=t3.get(b-N,D);
   const U* a4=extra?t4.get(b-N,D):nullptr,*a5=extra?t5.get(b-N,D):nullptr,*a6=extra?t6.get(b-N,D):nullptr;
   U end=std::min(L,hi-b+1);
   for(U k=0;k<W&&k*64<end&&!done;++k){
    U z=p[k]&a0[k]&a1[k]&a2[k]&a3[k];
    U o=p[W+k]&a0[W+k]&a1[W+k]&a2[W+k]&a3[W+k];
    if(extra){z&=a4[k]&a5[k]&a6[k];o&=a4[W+k]&a5[W+k]&a6[W+k];}
    for(U mask=z|o;mask;mask&=mask-1){
     unsigned bit=__builtin_ctzll(mask);U j=k*64+bit;if(j>=end)break;++visited;
     bool carry=(o>>bit)&1;
     I DD=D+I(2)*(b-N)*j+I(j)*j-I(4)*N*(rq[j]+carry);
     if(DD<0)continue;U q=U(DD);++passed;U w=root(q);
     if(V(w)*w!=q)continue;
     ++squares;U h=b+j-N;if(w>h)continue;
     d=std::gcd((h+w)/2,N);
     if(d<=1||d>=N)d=std::gcd((h-w)/2,N);
     if(d>1&&d<N){count+=j+1;done=true;break;}d=0;
    }
   }
   if(done)break;
   count+=end;U off=rem+rr[L];bool carry=off>=s;rem=carry?off-s:off;
   D+=I(2)*(b-N)*L+I(L)*L-I(4)*N*(rq[L]+carry);
  }
 }else if(mode=="blocked"){
  // d0 residue defines the block type; both Fibonacci carry branches are
  // compiled together and checked against the actual exact rotation phase.
  constexpr U M=64*63;
  bool sq[M]={},q65[65]={},q11[11]={};
  for(U j=0;j<M;++j)sq[j*j%M]=true;
  for(U j=0;j<65;++j)q65[j*j%65]=true;
  for(U j=0;j<11;++j)q11[j*j%11]=true;
  U l=2*r-s,u=3*r-s;V h=V(lo+1)*r;U a=h/s,rem=h%s;
  I D=I(lo-N)*(lo-N)-I(4)*N*(a-N);
  U rq[M+1],rr[M+1],base[M];
  for(U j=0;j<=M;++j){
    V z=V(j)*r;rq[j]=z/s;rr[j]=z%s;
    if(j<M)base[j]=((I(2)*(lo-N)*j+I(j)*j-I(4)*N*rq[j])%M+M)%M;
  }
  U shift=(M-(V(4)*N)%M)%M;
  std::vector<std::vector<uint16_t>> table(M);
  std::vector<bool> ready(M,false);
  bool done=false;
  for(U b=lo;b<=hi&&!done;b+=M){
   U dr=(D%M+M)%M;
   auto &row=table[dr];
   if(!ready[dr]){
    for(U j=0;j<M;++j){
     U z=dr+base[j];if(z>=M)z-=M;
     U z1=z+shift;if(z1>=M)z1-=M;
     unsigned flag=unsigned(sq[z])|unsigned(sq[z1])*2;
     if(flag)row.push_back(uint16_t((j<<2)|flag));
    }
    ready[dr]=true;
   }
   U end=std::min(M,hi-b+1);
   for(U t:row){
    U j=t>>2;if(j>=end)break;++visited;
    U off=rem+rr[j];bool carry=off>=s;if(carry)off-=s;
    if(!(t&(1u<<carry))||off<l||off>=u)continue;
    I DD=D+I(2)*(b-N)*j+I(j)*j-I(4)*N*(rq[j]+carry);
    if(DD<0)continue;U z=U(DD);
    if(!q65[z%65]||!q11[z%11])continue;
    ++passed;U w=root(z);
    if(V(w)*w!=z)continue;
    ++squares;U h=b+j-N;if(w>h)continue;
    d=std::gcd((h+w)/2,N);
    if(d<=1||d>=N)d=std::gcd((h-w)/2,N);
    if(d>1&&d<N){count+=j+1;done=true;break;}d=0;
   }
   if(done)break;
   count+=end;
   U off=rem+rr[M];bool carry=off>=s;rem=carry?off-s:off;
   D+=I(2)*(b-N)*M+I(M)*M-I(4)*N*(rq[M]+carry);
  }
 }else if(mode=="trial"){
  // q/p<2 implies p>sqrt(N/2); compare only balanced odd divisors.
  U a=root(N/2);if(a<3)a=3;if(!(a&1))++a;
  U end=root(N);
  for(;a<=end;a+=2){++count;if(N%a==0){d=a;break;}}
 }else if(mode=="shadow"){
  V h=V(lo+1)*r;U a=h/s,rem=h%s;
  I D=I(lo-N)*(lo-N)-I(4)*N*(a-N);
  U l=2*r-s,u=3*r-s;
  bool q63[63]={},q65[65]={},q11[11]={};U q64=0;
  for(U j=0;j<64;++j)q64|=U(1)<<(j*j%64);
  for(U j=0;j<63;++j)q63[j*j%63]=true;
  for(U j=0;j<65;++j)q65[j*j%65]=true;
  for(U j=0;j<11;++j)q11[j*j%11]=true;
  for(U b=lo;b<=hi;++b){
   ++count;
   if(l<=rem&&rem<u&&D>=0){
    // In the balanced band D<S^2+4N <= 12N for N>=9, hence fits U.
    U z=U(D);
    if((q64>>(z%64)&1)&&q63[z%63]&&q65[z%65]&&q11[z%11]){
     ++passed;U w=root(z);
     if(V(w)*w==z){
      ++squares;U h=b-N; // parity follows from D=h^2 mod 4
      if(w<=h){
       U X=(h+w)/2,Y=(h-w)/2;
       d=std::gcd(X,N);if(d<=1||d>=N)d=std::gcd(Y,N);
       if(d>1&&d<N)break;d=0;
      }
     }
    }
   }
   rem+=r;bool c=rem>=s;if(c){rem-=s;++a;}
   D+=I(2)*b+1-I(2)*N-I(4)*N*c;
  }
 }else return 2;
 double wall=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
 if(d&&N%d)std::abort();
 std::cout<<"RESULT "<<d<<" "<<count<<" "<<passed<<" "<<squares<<" "<<wall<<" "<<lo<<" "<<hi<<" "<<((mode=="blocked"||mode=="tiles"||mode=="tiles_plus")?visited:count)<<"\n";
}
