#!/usr/bin/env python3
"""Exact IAM antipodal diamond / holonomy incidence certificate.
Uses the canonical v12 Workbench golden-limb encoding and ROM.
Pure Python 3, no external dependencies. Computational geometry only.
"""
import json,re,itertools
from collections import Counter,defaultdict
from functools import lru_cache
packed='ACCCCCCCCBBCDBCCCBBCBDCCCBDBCCBCCBDBCCDCCBCCBCDBCBCCBCBDCBCCDCDBCBCCDCBDCBBDCCBCCBBDCCDCCBDCDBCCCBDCBDCCBCCBCCDBBCCBCCBDBCBCBCBCBCBCBCDCBCBCDCBCBCBCDCDCBCDBCBCCBCDBCDCCBCCCDBCBBCCCDBCDBCCCBDCBBCCCBDCDBCBDCBCCBCBDCDCCBCDCBCBCBCDCBCDCBCDCDCBCBCDCDCDCBCCDCCDBBCCDCCBDDBCBBCCCDBCBDCCCDBBCCCCBDBBCCCCDDBCCCBBCDBCCCBDCDBCCCDBCDBCCCDDCDBDCCCCBDBDCCCCDDBCDBCCCDBCDDCCCCCACCCCCCCCBDBBCCCCBDBDCCCCBBDBCCCCBBDDCCCBCCBDBCCBCCBBDCCBCCDDBCCBCCDBDCCDBBCCBCCDBBCCDCCDBDCCBCCDBDCCDCCCCACCCCCCCCCACCCCCCCECCCCCECCCCCBDBCCBCCBDBCCDCCBDDCCBCCBDDCCDCCDCCBDBCCDCCBBDCCDCCDDBCCDCCDBDCCCDDBBCCCCDDBDCCCCDBDBCCCCDBDDCCCECCCCCBDCBBCCCBDCBDCCCBDBCCCCBBDBCCCCDBDCCCBBCBDCCCBDCBDCCCDBCBDCCCDDCBDDCCCCBBDDCCCCDBDCDBCCCBDCDDCCCDCCBCCDBDCCBCCBDDCBCBCBCDCBCBCDCDCBCDCBCDCBCDCDCDCDBCBCCDCDBCDCCDCCCDBCBDCCCDBCDDCCCBDCBDCCCBDCDDCBDCBCCDCBDCDCCDCDCBCBCDCDCBCDCDCDCDCBCDCDCDCDCDCCDCCDBDCCDCCBDCDBCDBCCCDBCBDCCCDDBCCBCCDDBCCDCCDCCBCDBCDCCBCBDCDCCDCDBCDCCDCBDCDBDCCBCCDBDCCDCCDDCDBCCCDDCBDCCECCCCCCC'
rom=json.loads('{"g5": [118, 86, 105, 106, 103, 104, 100, 117, 115, 116, 113, 114, 119, 74, 72, 73, 68, 85, 83, 69, 101, 84, 81, 102, 97, 82, 111, 98, 94, 112, 109, 110, 108, 44, 70, 71, 64, 65, 61, 99, 95, 96, 91, 92, 107, 31, 32, 29, 43, 41, 30, 26, 66, 62, 42, 39, 67, 59, 40, 63, 56, 79, 60, 52, 80, 77, 57, 53, 93, 89, 78, 76, 90, 87, 88, 12, 27, 28, 23, 24, 20, 58, 54, 55, 48, 49, 75, 11, 9, 10, 7, 25, 21, 8, 37, 22, 17, 38, 35, 18, 50, 36, 34, 51, 46, 47, 45, 0, 5, 6, 3, 4, 2, 19, 15, 16, 13, 14, 33, 1], "g6": [32, 10, 12, 11, 30, 28, 42, 31, 44, 43, 73, 71, 74, 0, 8, 6, 24, 9, 26, 22, 29, 25, 65, 27, 69, 63, 72, 67, 84, 70, 86, 85, 106, 4, 7, 5, 40, 38, 60, 41, 68, 66, 104, 102, 105, 2, 1, 18, 3, 20, 16, 36, 23, 39, 19, 57, 21, 61, 55, 37, 82, 64, 58, 98, 62, 100, 80, 96, 83, 103, 99, 116, 101, 118, 117, 14, 17, 15, 53, 51, 78, 59, 81, 79, 114, 112, 115, 13, 34, 33, 49, 35, 52, 47, 56, 50, 92, 54, 94, 90, 97, 93, 110, 95, 113, 111, 119, 45, 48, 46, 76, 75, 88, 77, 91, 89, 108, 107, 109, 87], "tick": [108, 114, 113, 119, 94, 110, 92, 109, 91, 107, 76, 88, 87, 118, 100, 116, 82, 115, 81, 98, 97, 112, 53, 111, 52, 78, 77, 90, 49, 89, 48, 75, 45, 104, 103, 117, 61, 96, 57, 95, 56, 93, 34, 47, 46, 86, 106, 69, 105, 68, 84, 65, 83, 64, 102, 40, 101, 39, 60, 99, 20, 59, 80, 18, 79, 17, 55, 36, 54, 35, 51, 14, 50, 13, 33, 73, 72, 85, 26, 63, 24, 62, 23, 58, 2, 16, 15, 74, 44, 71, 30, 70, 29, 42, 41, 67, 8, 66, 7, 22, 21, 38, 4, 37, 3, 19, 1, 32, 31, 43, 12, 28, 10, 27, 9, 25, 0, 6, 5, 11]}')
v=[tuple(ord(c)-67 for c in packed[i:i+8]) for i in range(0,len(packed),8)]
lookup={q:i for i,q in enumerate(v)}
e=lookup[(2,0,0,0,0,0,0,0)]
anti=[lookup[tuple(-x for x in q)] for q in v]
def dot(i,j):
 a=b=0
 for k in range(0,8,2):
  u,w,p,q=v[i][k:k+2]+v[j][k:k+2]
  a+=u*p+w*q;b+=u*q+w*p+w*q
 return a,b
@lru_cache(None)
def mul(i,j):
 r=[0]*8
 signs=((1,1,1,1),(1,-1,1,-1),(1,-1,-1,1),(1,1,-1,-1))
 for a in range(4):
  for b in range(4):
   x,y=v[i][2*a:2*a+2];z,t=v[j][2*b:2*b+2];k=2*(a^b);sg=signs[a][b]
   r[k]+=sg*(x*z+y*t);r[k+1]+=sg*(x*t+y*z+y*t)
 assert all(x%2==0 for x in r)
 return lookup[tuple(x//2 for x in r)]
def power(p,i,k):
 for _ in range(k):i=p[i]
 return i
def orbit(p,i):
 out=[i];j=p[i]
 while j!=i:out.append(j);j=p[j]
 return out
orbits={key:[orbit(p,i) for i in range(120) if i==min(orbit(p,i))] for key,p in rom.items()}
member={key:{i:(j,k) for j,cyc in enumerate(cycles) for k,i in enumerate(cyc)} for key,cycles in orbits.items()}
print('identity',e+1,'g5,g6:',rom['g5'][e]+1,rom['g6'][e]+1)
for key,p in rom.items():
 print(key,'orbits',len(orbits[key]),'stride dots',[(k,Counter(dot(i,power(p,i,k)) for i in range(120))) for k in range(1,len(orbits[key][0])//2+1)])
def layers(rows,a,b,N):
 f=[{a}];r=[{b}]
 for _ in range(N):
  f.append(set.union(*(rows[i] for i in f[-1])))
  r.append(set.union(*(rows[i] for i in r[-1])))
 return [f[k]&r[N-k] for k in range(N+1)]
def allpaths(rows,a,b,N):
 d=layers(rows,a,b,N)
 paths=[(a,)]
 for layer in d[1:]:paths=[p+(j,) for p in paths for j in rows[p[-1]]&layer]
 return paths
for mode,dp in [('native',(0,2)),('shadow',(2,-2))]:
 rows=[{j for j in range(120) if dot(i,j)==dp} for i in range(120)]
 ed=[(i,j) for i in range(120) for j in sorted(rows[i])]
 print('\nMODE',mode)
 for key,p in rom.items():
  length=len(orbits[key][0])
  c=Counter((member[key][j][1]-member[key][i][1])%length if member[key][i][0]==member[key][j][0] else 'cross' for i,j in ed)
  print(key,'edge offsets',c)
 paths=[allpaths(rows,i,anti[i],5) for i in range(120)]
 assert Counter(map(len,paths))=={12:120}
 print('path counts',Counter(map(len,paths)))
 c=Counter(sum(member['tick'][i][0]==member['tick'][j][0] for i,j in zip(p,p[1:])) for pp in paths for p in pp)
 assert c=={1:1200,5:240};print('per path same clock steps',c)
 print('per source same clock path cnt',Counter(sum(len({member['tick'][i][0] for i in p})==1 for p in ps) for ps in paths))
 print('path clock footprint',Counter(len({member['tick'][i][0] for i in p}) for ps in paths for p in ps))
 print('clock relative strings',Counter(tuple('ABCD'[list(dict.fromkeys(member['tick'][i][0] for i in p)).index(member['tick'][i][0])] for i in p) for ps in paths for p in ps))
 print('per path orbit counts',Counter(tuple(len({member[key][i][0] for i in p}) for key in ('tick','g5','g6')) for ps in paths for p in ps))
 print('74->47 paths',[(tuple(i+1 for i in p),''.join('ABCD'[member['tick'][i][0]] for i in p)) for p in paths[73]])
print('\nDECAGON GEOMETRY')
nat=[{j for j in range(120) if dot(i,j)==(0,2)} for i in range(120)]
sha=[{j for j in range(120) if dot(i,j)==(2,-2)} for i in range(120)]
inv=[lookup[tuple(q[:2]+tuple(-x for x in q[2:]))] for q in v]
assert all(mul(i,inv[i])==e for i in range(120))
hs=sorted(nat[e]); assert len(hs)==12
def qpow(h,k):
 a=e
 for _ in range(k): a=mul(a,h)
 return a
assert {qpow(h,3) for h in hs}==sha[e]
decs=set();dpaths={}
for i in range(120):
 pp=allpaths(nat,i,anti[i],5);sp=allpaths(sha,i,anti[i],5)
 dpaths[i]=pp
 assert set(pp)=={tuple(mul(i,qpow(h,k)) for k in range(6)) for h in hs}
 assert set(sp)=={tuple(mul(i,qpow(h,3*k)) for k in range(6)) for h in hs}
 for h in hs:decs.add(frozenset(mul(i,qpow(h,k)) for k in range(10)))
print('distinct decagons',len(decs))
assert len(decs)==72 and all(sum(i in D for D in decs)==6 for i in range(120))
print('decagons per node',Counter(sum(i in D for D in decs) for i in range(120)))
print('decagon orbit footprint H30,H5,H6',Counter(tuple(len({member[key][i][0] for i in D}) for key in ('tick','g5','g6')) for D in decs))
print('H30 split',[(j+1, sum(D<=set(c) for D in decs)) for j,c in enumerate(orbits['tick'])])
print('H5 entire pentagon incidence',Counter(sum(set(c)<=D for D in decs) for c in orbits['g5']))
print('H6 decagon intersects 0,1... nodes',Counter(len(D&set(c)) for D in decs for c in orbits['g6']))
for key,p in rom.items():
 print(key,'action decagon invariant',sum(frozenset(p[i] for i in D) in decs for D in decs),'fixed',sum(frozenset(p[i] for i in D)==D for D in decs))
 # orbit size distribution setwise
 todo=set(decs); lengths=[]
 while todo:
  D=min(todo,key=lambda z:tuple(sorted(z)));o={D};J=frozenset(p[i] for i in D)
  while J!=D:o.add(J);J=frozenset(p[i] for i in J)
  todo-=o;lengths.append(len(o))
 print('decagon action orbits',Counter(lengths))
print('pair footprint counts per source')
print(Counter(tuple(sorted(Counter(tuple(sorted({member['tick'][i][0] for i in p})) for p in ps).values())) for ps in dpaths.values()))
print('74 clock footprints',Counter(''.join('ABCD'[j] for j in sorted({member['tick'][i][0] for i in p})) for p in dpaths[73]))
# Verify H30 direction is precisely +/-9 native and +/-3 shadow, and direct H5 and H6 align as known.
for i in range(120):
 assert {p[1] for p in dpaths[i] if len({member['tick'][j][0] for j in p})==1}=={power(rom['tick'],i,9),power(rom['tick'],i,21)}
 assert all(frozenset({power(rom['tick'],i,k) for k in range(0,30,3)}) in decs for _ in [0])
g5,g6=rom['g5'][e],rom['g6'][e]
assert all(rom['tick'][i]==mul(mul(g5,i),g6) for i in range(120))
print('ROM left-right', [(key, all(rom[key][i]==mul(g,i) for i in range(120)), all(rom[key][i]==mul(i,g) for i in range(120))) for key,g in [('g5',g5),('g6',g6)]])
print('H30 exact factorization C(q)=g5*q*g6; C^3 decagon; C^9 native C^3 shadow')
# Every edge in unique decagon, every directed edge in exactly five diamonds, once per layer.
for mode,rows in [('native',nat),('shadow',sha)]:
 cnt=Counter();stride=Counter()
 for i in range(120):
  for p in allpaths(rows,i,anti[i],5):
   for k,(u,w) in enumerate(zip(p,p[1:])):cnt[u,w,k]+=1
 assert len(cnt)==7200 and set(cnt.values())=={1}
 assert all(sum({i,j}<=D for D in decs)==1 for i in range(120) for j in rows[i])
 print(mode,'each directed edge exactly once at each tick boundary across all 120 directed antipodal diamonds')
print('\nPHASE MASK TO DIAMOND CHANNELS')
assert all(rom['g5'][i]==mul(g5,i) and rom['g6'][i]==mul(g6,i) for i in range(120))
axes=sorted(set(frozenset(qpow(h,k) for k in range(10)) for h in hs),key=lambda S:tuple(sorted(S)))
axis={h:next(j for j,S in enumerate(axes) if h in S) for h in hs}
masks={frozenset([h,k]+[l for l in hs if l in nat[h] and l in nat[k]]) for h,k in itertools.combinations(hs,2) if k in nat[h]}
assert len(masks)==30
assert all(len({axis[h] for h in M})==4 for M in masks)
print('phase axis count',Counter(len({axis[h] for h in M}) for M in masks))
print('channel membership frequency',Counter(sum(h in M for M in masks) for h in hs))
for i in range(120):
 pole={mul(inv[i],power(rom['tick'],i,k)) for k in (9,21)}
 assert len(pole)==2
 assert Counter(len(M&pole) for M in masks)=={0:10,1:20}
 # Each mask is precisely four complete parallel native paths and shadow partner paths.
 for M in masks:
  assert len({tuple(mul(i,qpow(h,k)) for k in range(6)) for h in M})==4
  assert len({tuple(mul(i,qpow(h,3*k)) for k in range(6)) for h in M})==4
print('3600 source/mask combinations: 4 separate axis channels; 20 masks include one same-clock lane, 10 include none per source')
def conj(g,h):return mul(mul(g,h),inv[g])
for i,h in itertools.product(range(120),hs):
 assert rom['tick'][mul(i,h)]==mul(rom['tick'][i],conj(inv[g6],h))
 assert rom['g5'][mul(i,h)]==mul(rom['g5'][i],h)
 assert rom['g6'][mul(i,h)]==mul(rom['g6'][i],h)
print('H5/H6 left loops preserve right direction; H30 cycles it by g6 inverse conjugation')
orbs=[];todo=set(hs)
while todo:
 h=min(todo);o={h};j=conj(inv[g6],h)
 while j!=h:o.add(j);j=conj(inv[g6],j)
 todo-=o;orbs.append(o)
print('right direction H30 conjugation orbits',[[x+1 for x in sorted(o)] for o in orbs])
print('phase masks by H30 direction-orbit coverage',Counter(tuple(sorted(len(M&o) for o in orbs)) for M in masks))
trans=[M for M in masks if all(len(M&o)==1 for o in orbs)]
print('fixed global g6: transversal masks',len(trans),'disjoint triples',sum(len(M|N|P)==12 for M,N,P in itertools.combinations(trans,3)))
print('H5 conjugation right-direction ring sizes',end=' ')
todo=set(hs);rings=[]
while todo:
 h=min(todo);o={h};j=conj(g5,h)
 while j!=h:o.add(j);j=conj(g5,j)
 todo-=o;rings.append(o)
print(sorted(map(len,rings)))
print('\nC4 reflection and inactive lanes')
refstats=Counter()
for h,k in itertools.combinations(hs,2):
 if k not in nat[h]:continue
 M={h,k}|(nat[h]&nat[k]&set(hs))
 r=[g for g in range(120) if conj(g,h)==k and conj(g,k)==h]
 assert len(r)==2 and r[0]==anti[r[1]]
 fixed={i for i,S in enumerate(axes) if frozenset(conj(r[0],x) for x in S)==S}
 absent=set(range(6))-{axis[x] for x in M}
 refstats[len(fixed),len(absent),len(fixed&absent)]+=1
 assert fixed==absent
print('reflection-fixed axes = both inactive phase axes',refstats)

print('PASS: all exact antipodal diamond, holonomy, phase-mask and C4 incidence assertions')
