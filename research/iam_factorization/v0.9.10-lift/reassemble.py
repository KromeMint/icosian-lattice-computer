"""Reconstitute byte-identical combined small logs from ordered shards."""
import json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
for t,d in json.loads((P/'raw_hashes.json').read_text()).items():
    a=[]
    for i in range(8):a.extend(json.loads((P/f'{t}_{i:02d}.json').read_text()))
    b=(json.dumps(a,separators=(',',':'))+'\n').encode()
    assert hashlib.sha256(b).hexdigest()==d
    (P/f'{t}.json').write_bytes(b)
    print('PASS',t,len(a),d)
