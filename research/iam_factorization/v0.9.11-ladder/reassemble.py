"""Reconstitute complete post-run diagnostic evidence losslessly."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent
for s in ('143','191'):
    a=json.loads((P/f'diagnostic{s}_manifest.json').read_text())
    digest=a.pop('sha256');count=a.pop('row_count');n=a.pop('shards')
    rows=[]
    for i in range(n):rows+=json.loads((P/f'diagnostic{s}_{i:02d}.json').read_text())
    assert len(rows)==count
    a['rows']=rows
    b=(json.dumps(a,indent=2)+'\n').encode()
    assert hashlib.sha256(b).hexdigest()==digest
    (P/f'diagnostic{s}.json').write_bytes(b)
    print('PASS',s,count,digest)
