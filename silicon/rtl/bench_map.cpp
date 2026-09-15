#include <unordered_map>
#include <string>
#include <cstdio>
#include <ctime>
#include <random>
int main(){
    std::mt19937 rng(1); std::vector<std::string> keys; 
    std::uniform_int_distribution<int> sid(0,50000);
    for(int i=0;i<300000;i++){ keys.push_back("sh"+std::to_string(sid(rng))+"|"+std::to_string(i)); }
    std::unordered_map<std::string,int> m; m.reserve(400000);
    timespec a,b; clock_gettime(CLOCK_MONOTONIC,&a);
    for(size_t i=0;i<keys.size();i++) m[keys[i]]=i;
    clock_gettime(CLOCK_MONOTONIC,&b);
    double ti=(b.tv_sec-a.tv_sec)+(b.tv_nsec-a.tv_nsec)/1e9;
    long hit=0; clock_gettime(CLOCK_MONOTONIC,&a);
    for(int r=0;r<3;r++) for(size_t i=0;i<keys.size();i++){ auto it=m.find(keys[i]); if(it!=m.end()) hit+=it->second&1; }
    clock_gettime(CLOCK_MONOTONIC,&b);
    double tl=(b.tv_sec-a.tv_sec)+(b.tv_nsec-a.tv_nsec)/1e9;
    printf("insert %.3e keys/s   lookup %.3e keys/s   (hit sink %ld)\n", keys.size()/ti, 3*keys.size()/tl, hit);
    return 0;
}
