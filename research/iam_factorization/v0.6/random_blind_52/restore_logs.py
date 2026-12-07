from pathlib import Path
from hashlib import sha256
import lzma,json
for name,m in json.loads(Path('log_manifest.json').read_text()).items():
    z=Path(m['archive']).read_bytes();assert sha256(z).hexdigest()==m['compressed_sha256']
    raw=lzma.decompress(z);assert sha256(raw).hexdigest()==m['raw_sha256']
    Path(name).write_bytes(raw)
print('PASS restored full paired logs')
