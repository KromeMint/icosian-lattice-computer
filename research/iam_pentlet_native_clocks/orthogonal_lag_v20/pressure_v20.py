#!/usr/bin/env python3
"""V20 neighborhood overlap and acknowledgment-blackout pressure controls."""
from pool_v20 import *
from collections import Counter

if __name__=='__main__':
    supports=[{x}|N[x] for x in range(120)]
    print('support intersection census',sorted(Counter(len(a&b) for a in supports for b in supports).items()))
    run(2048,.5,40,204,50,300,0)
    run(128,.2,100,202,12,300,0)
