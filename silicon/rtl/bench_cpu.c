#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
// Sieve of Eratosthenes to N, count primes. Single-thread, -O3.
long sieve_pi(long N){
    char *s=malloc(N); memset(s,1,N); s[0]=s[1]=0;
    long r=(long)sqrt((double)N);
    for(long i=2;i<=r;i++) if(s[i]) for(long j=i*i;j<N;j+=i) s[j]=0;
    long c=0; for(long i=2;i<N;i++) c+=s[i];
    free(s); return c;
}
int main(int argc,char**argv){
    long N = argc>1? atol(argv[1]) : 100000000L;
    struct timespec a,b; clock_gettime(CLOCK_MONOTONIC,&a);
    long pi=sieve_pi(N);
    clock_gettime(CLOCK_MONOTONIC,&b);
    double dt=(b.tv_sec-a.tv_sec)+(b.tv_nsec-a.tv_nsec)/1e9;
    printf("N=%ld pi=%ld time=%.4f s integers_per_s=%.3e primes_per_s=%.3e\n",
           N,pi,dt,N/dt,pi/dt);
    return 0;
}
