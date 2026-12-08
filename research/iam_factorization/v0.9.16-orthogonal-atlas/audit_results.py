"""Audit complete paired-rectangle coverage and exact orthogonal phase doubling."""
import json
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from math import prod
out={}
for prefix in ('orthogonal','relative'):
    C=json.loads(Path(prefix+'_catalogue.json').read_text())
    A=json.loads(Path(prefix+'_results.json').read_text())
    assert len(A)==6
    rec=[]
    for x in A:
        r=x['result'];assert r['status']=='UNKNOWN' and r['E_bits']==18906 and r['L']==1024
        l=r['ledger'];counts=Counter(w['kind'] for w in l)
        assert counts=={'rational_single':len(C['words']),'golden_single':len(C['golden']),
                        'rational_pair':len(C['pairs']),'golden_conjugate':len(C['golden'])}
        for w in l:
            if w['kind'] in ('rational_pair','golden_conjugate') and w['status']!='IDENTICAL_LIFTED_TRACE':
                assert w['complete_width']==1024 and w['covered']==1024**2
            if w['kind'] in ('rational_single','golden_single'):assert w['status']=='NO_COLLISION'
        doubles=[]
        for w in l:
            if w.get('aliases',0):
                a,b=map(F,w['traces'])
                if b*b-2==a:a,b=b,a
                assert a*a-2==b and w['aliases']==w['nonunit_rows']==512
                doubles.append(dict(id=w['id'],base=str(a),double=str(b),aliases=w['aliases']))
        assert len(doubles)==(4 if prefix=='orthogonal' else 0)
        rec.append(dict(bits=x['residual'].bit_length(),seconds=r['seconds'],doubles=doubles,
                        rectangle_coordinates=sum(w.get('covered',0) for w in l),
                        statuses=[(k,s,n) for (k,s),n in sorted(Counter((w['kind'],w['status']) for w in l).items())]))
    out[prefix]=rec
    print(prefix,'all 6 complete',sum(r['rectangle_coordinates'] for r in rec),'logical rectangle coordinates; exact phase-doubling IDs',rec[0]['doubles'])
Path('audit_results.json').write_text(json.dumps(out,indent=2))
