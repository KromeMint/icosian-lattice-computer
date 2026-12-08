"""Verify full original-cap completion and conditional reconstruction."""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/(n+'.json')).read_text())
for name in ('full143','full191'):
    r=read(name)
    assert r['status']=='UNKNOWN'
    assert len(r['ledger'])==21 and [x['pair'] for x in r['ledger']]==list(range(21))
    assert all(x['complete_width']==16384 and x['covered']==16384**2 and x['nonunit_rows']==0 for x in r['ledger'])
    print('PASS',name,21*16384**2,'logical coordinate pairs at full original cap')
a,w=read('conditional143'),read('diagnostic_witness')
assert a['status']=='FACTOR' and a['factor']*a['cofactor']==a['N']
assert all(a[k]==w[k] for k in ('N','pair','i','j','factor','cofactor'))
assert a['ledger'][0]['complete_width']==262144 and a['ledger'][0]['nonunit_rows']==1
pc=read('prime_certificates')
assert not pc['unproved_roots'] and all(str(a[k]) in pc['certificates'] for k in ('factor','cofactor'))
print('PASS exact selected fold and independent full quaternion witness agree')
print('PASS certified 262144-square interior:',a['ledger'][0]['covered'])
