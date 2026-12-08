"""Optional Linux libgmp acceleration of exact packed integer multiplication.
Pure Python is the portable default. GMP is never a factoring oracle.
"""
from functools import lru_cache

@lru_cache(None)
def _gmp():
    import ctypes as C
    import ctypes.util
    path=C.util.find_library("gmp")
    if not path:raise RuntimeError("GMP backend requested, libgmp not available")
    lib=C.CDLL(path)
    # Public mpz_t ABI in gmp.h. No access to limbs; import/export own storage.
    class MPZ(C.Structure):
        _fields_=[("alloc",C.c_int),("size",C.c_int),("limbs",C.c_void_p)]
    P=C.POINTER(MPZ)
    for name,args,result in [
        ("__gmpz_init",[P],None),("__gmpz_clear",[P],None),
        ("__gmpz_import",[P,C.c_size_t,C.c_int,C.c_size_t,C.c_int,C.c_size_t,C.c_void_p],None),
        ("__gmpz_mul",[P,P,P],None),
        ("__gmpz_export",[C.c_void_p,C.POINTER(C.c_size_t),C.c_int,C.c_size_t,
                          C.c_int,C.c_size_t,P],C.c_void_p)]:
        f=getattr(lib,name);f.argtypes=args;f.restype=result
    return C,lib,MPZ

def packed_product(a,b,out_size,backend="python"):
    if backend not in ("python","gmp"):raise ValueError("invalid packed backend")
    # For small packed operands, Python avoids FFI overhead.
    if backend=="python" or len(a)+len(b)<4096:
        return (int.from_bytes(a,"little")*int.from_bytes(b,"little")).to_bytes(out_size,"little")
    C,lib,MPZ=_gmp()
    x,y,z=MPZ(),MPZ(),MPZ()
    for v in (x,y,z):lib.__gmpz_init(C.byref(v))
    try:
        lib.__gmpz_import(C.byref(x),len(a),-1,1,0,0,(C.c_char*len(a)).from_buffer(a) if isinstance(a,bytearray) else C.c_char_p(a))
        lib.__gmpz_import(C.byref(y),len(b),-1,1,0,0,(C.c_char*len(b)).from_buffer(b) if isinstance(b,bytearray) else C.c_char_p(b))
        lib.__gmpz_mul(C.byref(z),C.byref(x),C.byref(y))
        # Allocate length of the full integer product, an unconditional upper
        # bound even outside the no-carry application.
        buf=bytearray(len(a)+len(b))
        count=C.c_size_t()
        lib.__gmpz_export((C.c_char*len(buf)).from_buffer(buf),C.byref(count),-1,1,0,0,C.byref(z))
        if count.value>out_size:raise OverflowError("packed product exceeds exact coefficient slots")
        del buf[out_size:]
        return buf
    finally:
        for v in (x,y,z):lib.__gmpz_clear(C.byref(v))

def validate_backend(backend):
    if backend=="gmp":_gmp()
    elif backend!="python":raise ValueError("invalid backend")
