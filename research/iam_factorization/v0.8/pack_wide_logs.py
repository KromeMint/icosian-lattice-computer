"""Pack the complete raw result, retaining byte-exact reproducibility."""
import hashlib,json,lzma
from pathlib import Path
f=Path('paired_result.json');raw=f.read_bytes();z=lzma.compress(raw,preset=6)
assert lzma.decompress(z)==raw
parts=[]
for k in range(0,len(z),512_000):
    part=z[k:k+512_000];name=f'paired_result.json.xz.part{k//512_000:03d}'
    Path(name).write_bytes(part)
    parts.append(dict(name=name,bytes=len(part),sha256=hashlib.sha256(part).hexdigest()))
m=dict(raw_name=f.name,raw_bytes=len(raw),raw_sha256=hashlib.sha256(raw).hexdigest(),
       compressed_bytes=len(z),compressed_sha256=hashlib.sha256(z).hexdigest(),parts=parts)
Path('wide_log_manifest.json').write_text(json.dumps(m,indent=2)+'\n')
print(json.dumps(m,indent=2))
