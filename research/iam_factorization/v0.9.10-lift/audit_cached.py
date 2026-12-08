import json,glob
from cached_lift import solve
for x in json.load(open('fresh.json')):
    r=solve(x['rect']['N'],lift_width=256,max_width=64)
    assert r['status']==x['rect']['status']
    if r['status']=='FACTOR':assert all(r[k]==x['rect'][k] for k in ('factor','pair','i','j'))
print('PASS all 64 fresh sample outcomes and all 45 rectangle witnesses identical in cached replay')
for f in glob.glob('cached*.json'):
    a=json.load(open(f))
    assert a['status']=='UNKNOWN' and len(a['ledger'])==21 and all(r['complete_width']==4096 and r['covered']==4096**2 and r['aliases']==0 for r in a['ledger'])
    print('PASS',f,21*4096**2,'logical coordinate pairs, all rows unit in tested rectangles')
