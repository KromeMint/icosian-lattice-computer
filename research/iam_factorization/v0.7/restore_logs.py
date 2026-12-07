"""Restore every benchmark log from its adjacent XZ archive."""
import hashlib,lzma,json,sys
from pathlib import Path
def main(src):
    manifest=json.loads(Path('log_manifest.json').read_text())
    for dest,v in manifest.items():
        b=(src/v['archive']).read_bytes()
        assert len(b)==v['compressed_bytes'] and hashlib.sha256(b).hexdigest()==v['compressed_sha256']
        raw=lzma.decompress(b)
        assert len(raw)==v['raw_bytes'] and hashlib.sha256(raw).hexdigest()==v['raw_sha256']
        Path(dest).write_bytes(raw)
    print('PASS all',len(manifest),'raw logs restored and SHA-256 verified')
if __name__=='__main__':main(Path(sys.argv[1] if len(sys.argv)>1 else 'logs'))
