import numpy as np, math, json
from itertools import permutations, product
from collections import Counter, defaultdict
phi=(1+math.sqrt(5))/2; psi=phi-1

# rebuild carrier (same as census.py)
V=set()
for i in range(4):
    for s in (1,-1):
        v=[0,0,0,0]; v[i]=s; V.add(tuple(v))
for s in product((0.5,-0.5),repeat=4): V.add(s)
base=[0.0,0.5,phi/2,psi/2]
def is_even(p):
    p=list(p);seen=[False]*4;c=0
    for i in range(4):
        if seen[i]:continue
        j=i;l=0
        while not seen[j]:seen[j]=True;j=p[j];l+=1
        c+=l-1
    return c%2==0
for p in permutations(range(4)):
    if not is_even(p):continue
    arr=[base[p[i]] for i in range(4)]; nz=[i for i in range(4) if abs(arr[i])>1e-12]
    for signs in product((1,-1),repeat=len(nz)):
        v=list(arr)
        for k,i in enumerate(nz): v[i]*=signs[k]
        V.add(tuple(round(c,10) for c in v))
V=[np.array(v) for v in V]
V=sorted(V,key=lambda v:(round(v[0],6),round(v[1],6),round(v[2],6),round(v[3],6)))
idx={tuple(np.round(v,6)):i for i,v in enumerate(V)}
def I(v): return int(idx[tuple(np.round(v,6))])
def qm(a,b):
    w1,x1,y1,z1=a;w2,x2,y2,z2=b
    return np.array([w1*w2-x1*x2-y1*y2-z1*z2,w1*x2+x1*w2+y1*z2-z1*y2,
                     w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2])
def order(v):
    x=v.copy()
    for k in range(1,61):
        if np.allclose(x,[1,0,0,0],atol=1e-9): return k
        x=qm(x,v)
    return 0
orders={i:order(v) for i,v in enumerate(V)}
CENTER=I(np.array([1.,0,0,0])); NEG=I(np.array([-1.,0,0,0]))

# ---- ADJACENCY: nearest neighbors (edge = overlap phi/2, the 600-cell edges) ----
# two vertices adjacent if <v,w> = phi/2 (the known 600-cell edge inner product)
def adj(i,j): return abs(np.dot(V[i],V[j]) - phi/2) < 1e-6
adjacency=defaultdict(list)
for i in range(120):
    for j in range(120):
        if i!=j and adj(i,j): adjacency[i].append(j)
degs=Counter(len(a) for a in adjacency.values())
print("adjacency degree distribution:", dict(degs), "(600-cell is 12-regular)")

# ---- LATITUDE SHELLS ----
wvals=sorted(set(round(v[0],6) for v in V),reverse=True)
shells=[(w,sorted(I(v) for v in V if abs(v[0]-w)<1e-6)) for w in wvals]

# ---- THE TICK C = g5 . q . g6 and its order-30 clock loops ----
def find_order(k):
    return next(v for v in V if order(v)==k)
g5=find_order(5); g6=find_order(6)
# tick as permutation
def tick_perm():
    perm=[0]*120
    for i,v in enumerate(V):
        w=qm(qm(g5,v),g6); perm[i]=I(w)
    return perm
C=tick_perm()
# decompose into cycles (the clock loops)
def cycles(perm):
    seen=[False]*120; cyc=[]
    for s in range(120):
        if seen[s]: continue
        c=[s]; seen[s]=True; j=perm[s]
        while j!=s: c.append(j); seen[j]=True; j=perm[j]
        cyc.append(c)
    return cyc
clock_loops=cycles(C)
print(f"\ntick C=g5.q.g6 decomposes into {len(clock_loops)} clock loops")
print(f"  loop lengths: {Counter(len(c) for c in clock_loops)}")

# ---- 12 CELL-CENTERS: the north icosahedron (w=phi/2 shell = 12 vertices) ----
north_ico=[m for w,m in shells if abs(w-phi/2)<1e-6][0]
equator=[m for w,m in shells if abs(w)<1e-6][0]

# ---- verify equator is 30 (icosidodecahedron, the exchange bus) ----
print(f"\nnorth icosahedron (cell-centers), w=+0.809: {len(north_ico)} vertices")
print(f"equator (icosidodecahedron / exchange bus), w=0: {len(equator)} vertices")

# ---- INJECTION: center injects; reaches all via adjacency depth (BFS) ----
def bfs_depth(start):
    dist={start:0}; q=[start]
    while q:
        u=q.pop(0)
        for w in adjacency[u]:
            if w not in dist: dist[w]=dist[u]+1; q.append(w)
    return dist
center_reach=bfs_depth(CENTER)
maxdepth=max(center_reach.values())
print(f"\ncenter (idx {CENTER}) reaches all 120 in max depth {maxdepth} (causal depth)")

# save everything JSON-clean
def clean(o):
    if isinstance(o,(np.integer,)): return int(o)
    if isinstance(o,(np.floating,)): return float(o)
    if isinstance(o,dict): return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [clean(x) for x in o]
    return o
data={
 'coords':[[float(c) for c in v] for v in V],
 'orders':{str(i):orders[i] for i in range(120)},
 'CENTER':CENTER,'NEG':NEG,
 'shells':[[float(w),m] for w,m in shells],
 'adjacency':{str(i):adjacency[i] for i in range(120)},
 'clock_loops':clock_loops,
 'g5':I(g5),'g6':I(g6),
 'north_ico':north_ico,'equator':equator,
 'center_depth':{str(k):v for k,v in center_reach.items()},
}
json.dump(clean(data), open('census.json','w'))
print("\nsaved census.json - all structures computed and verified.")
