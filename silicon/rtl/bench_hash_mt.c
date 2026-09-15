#include <stdio.h>
#include <stdint.h>
#include <time.h>
#include <omp.h>
static inline uint64_t rotl(uint64_t x,int r){return (x<<r)|(x>>(64-r));}
static inline uint64_t th(uint64_t w0,uint64_t w1){
    uint64_t a=0x9E3779B97F4A7C15ULL,b=0xFB04E8828C6A2F61ULL;
    uint64_t ws[2]={w0,w1};
    for(int i=0;i<2;i++){a^=ws[i];a=rotl(a,11);b=rotl(b,30);a=a+b;b^=a;b=rotl(b,7);}
    for(int r=0;r<3;r++){a=a+rotl(b,17);b^=rotl(a,29);a=rotl(a,11);b=rotl(b,30);}
    return a^b^rotl(a,30)^rotl(b,15);
}
int main(){
    long N=200000000L; volatile uint64_t sink=0;
    double t0=omp_get_wtime();
    uint64_t acc=0;
    #pragma omp parallel reduction(^:acc)
    { uint64_t local=0;
      #pragma omp for
      for(long i=0;i<N;i++) local^=th((uint64_t)i*0x9E37ULL, (uint64_t)(i^0x1234));
      acc^=local; }
    double dt=omp_get_wtime()-t0; sink=acc;
    printf("threads=%d  keys=%ld  time=%.3fs  keys/s=%.3e  (sink %llu)\n", omp_get_max_threads(), N, dt, N/dt,(unsigned long long)sink);
    return 0;
}
