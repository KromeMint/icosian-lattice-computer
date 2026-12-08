"""Lossless delta-coded gzip of little-endian frozen parity cores."""
import struct,gzip,sys
def varint(a):
    z=bytearray()
    while a>=128:z.append((a&127)|128);a>>=7
    z.append(a);return z
def pack(src,dst):
    f=open(src,'rb');head=f.read(8);n,m=struct.unpack('<II',head)
    out=bytearray(head)
    for _ in range(n):
        l=struct.unpack('<I',f.read(4))[0];a=struct.unpack('<'+'I'*l,f.read(l*4))
        assert list(a)==sorted(set(a))
        out.extend(varint(l));last=0
        for x in a:out.extend(varint(x-last));last=x
    assert not f.read()
    with open(dst,'wb') as stream:
        with gzip.GzipFile(fileobj=stream,mode='wb',mtime=0,filename='') as g:g.write(out)
def unpack(src,dst):
    data=gzip.decompress(open(src,'rb').read());head=data[:8];n,m=struct.unpack('<II',head);i=8
    def read():
        nonlocal i
        x=0;s=0
        while True:
            b=data[i];i+=1;x|=(b&127)<<s
            if b<128:return x
            s+=7
    with open(dst,'wb') as out:
        out.write(head)
        for _ in range(n):
            l=read();out.write(struct.pack('<I',l));last=0
            for _ in range(l):
                last+=read();assert last<m;out.write(struct.pack('<I',last))
    assert i==len(data)
if __name__=='__main__':(pack if sys.argv[1]=='pack' else unpack)(*sys.argv[2:])
