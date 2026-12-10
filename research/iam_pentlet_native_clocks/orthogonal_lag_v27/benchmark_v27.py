#!/usr/bin/env python3
from mixed_v27 import run
if __name__=='__main__':
    cases=[(2701,40,16,.2,2,4,False,60000),(2702,50,128,.35,2,4,False,120000),(2704,20,128,.2,1,4,False,50000),(2707,20,64,.35,1,4,False,40000),(2704,20,128,.2,1,1,True,60000)]
    for args in cases:
        r=run(*args);assert r['counts']==[args[1]]*4 and not r['remaining']
    r=run(2704,20,128,.2,1,4,False,50000,protect=False)
    assert r['commit']==60 and r['move']==2076 and r['remaining']==84
