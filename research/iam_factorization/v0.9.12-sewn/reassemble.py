"""Reconstruct exact archived JSON ledgers before audit/reproduction."""
import hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parent
for name,r in json.loads((root/'shards/manifest.json').read_text()).items():
    data=b''.join((root/p).read_bytes() for p in r['parts'])
    assert len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256'],name
    p=root/name
    if p.exists() and p.read_bytes()!=data:raise ValueError(f"refusing to overwrite changed {p}")
    p.write_bytes(data)
    print('PASS',name,r['sha256'])
