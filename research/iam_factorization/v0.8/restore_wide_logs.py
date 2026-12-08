"""Restore and verify the byte-exact complete result from repository parts."""
import json,hashlib,lzma
from pathlib import Path
m=json.loads(Path('wide_log_manifest.json').read_text());parts=[]
for p in m['parts']:
    raw=Path(p['name']).read_bytes()
    assert len(raw)==p['bytes'] and hashlib.sha256(raw).hexdigest()==p['sha256']
    parts.append(raw)
z=b''.join(parts)
assert len(z)==m['compressed_bytes'] and hashlib.sha256(z).hexdigest()==m['compressed_sha256']
raw=lzma.decompress(z)
assert len(raw)==m['raw_bytes'] and hashlib.sha256(raw).hexdigest()==m['raw_sha256']
Path(m['raw_name']).write_bytes(raw)
print('PASS restored',m['raw_name'],m['raw_bytes'],m['raw_sha256'])
