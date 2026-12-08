#!/usr/bin/env python3
import random,json,subprocess,sys
from sympy import nextprime
rng=random.Random(2026120846)
for bits in (40,44,48,52,56,60):
 while True:
  p,q=[int(nextprime(rng.randrange(1<<(bits//2-1),1<<(bits//2)))) for _ in range(2)];N=p*q
  if N.bit_length()==bits and p!=q and p.bit_length()==q.bit_length()==bits//2:break
 old=None
 for mode in ('shadow','blocked','tiles','tiles_plus','trial'):
  a=subprocess.check_output(['./golden_shadow_inverse',str(N),mode],text=True).split()
  d,count,passed,squares=map(int,a[1:5]);secs=float(a[5]);assert sorted((d,N//d))==sorted((p,q)) and N%d==0
  if mode=='shadow':old=(d,count,passed,squares)
  if mode in ('blocked','tiles'):assert old==(d,count,passed,squares), (bits,old,(d,count,passed,squares))
  if mode=='tiles_plus':assert old[0]==d and old[1]==count and old[3]==squares
  print(json.dumps(dict(bits=bits,N=N,mode=mode,factor=d,other=N//d,steps=count,passed=passed,squares=squares,wall=secs,band=list(map(int,a[6:8])),visited=int(a[8]))),flush=True)
