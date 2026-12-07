from brent_control import brent
from benchmark_wheel import pair
from random import Random
def run():
    r=Random(530)
    for _ in range(100):
        p,q=pair(r.randrange(4,14),r);a=brent(p*q,50000)
        assert a['status']=='FOUND' and a['factors']==[(p,q)]
    print('PASS 100 randomized independent Brent checks')
if __name__=='__main__':run()
