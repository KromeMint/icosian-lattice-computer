// Dynamic memory observability, watch 01, 2026-12-11.
// Run from repository root: node research/dynamic_memory/watch01.js
// Software reference only. Array is the modeled payload; expected/labels are
// verification-only. No claim of table-free RTL, physical memory expansion,
// novel geometry, cryptographic suitability, or independent extra bits.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const root = 'silicon/coresident/interferometer/';
const load = name => fs.readFileSync(root+name,'utf8').trim().split(/\s+/).map(s=>parseInt(s,16));
const T=load('rom_tick.hex'), N=load('rom_neg.hex');
assert.deepEqual([...T].sort((a,b)=>a-b),Array.from({length:120},(_,i)=>i));
const seen=new Set(), cycles=[];
for(let x=0;x<T.length;x++){if(seen.has(x))continue;let a=[],y=x;do{a.push(y);seen.add(y);y=T[y]}while(y!==x);cycles.push(a)}
assert.deepEqual(cycles.map(c=>c.length),[30,30,30,30]);
const A=cycles.map(c=>c[0]);assert.deepEqual(A,[0,2,4,18]);
for(let i=0;i<120;i++){let x=i;for(let j=0;j<15;j++)x=T[x];assert.equal(x,N[i]);}
const move=s=>{let n=Array(120);T.forEach((v,i)=>n[v]=s[i]);return n};
let seed=123456789;
const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed};
// Deterministic 224-bit test patterns; not uniform independent entropy.
const newWord=()=>Array.from({length:7},()=>rand().toString(16).padStart(8,'0')).join('');
let read=0,write=0,other=0,transport=0,returns=0;
for(let trial=0;trial<200;trial++){
 let s=Array.from({length:120},newWord), labels=Array.from({length:120},(_,i)=>i), expected=s.slice(), recovered=new Set();
 for(let t=0;t<30;t++){
  let before=s.slice();
  for(const a of A){let label=labels[a];assert.equal(s[a],expected[label]);read++;recovered.add(label);let v=newWord();s[a]=v;expected[label]=v;write++}
  for(let j=0;j<120;j++)if(!A.includes(j)){assert.equal(s[j],before[j]);other++}
  s=move(s);labels=move(labels);
  for(let j=0;j<120;j++){assert.equal(s[j],expected[labels[j]]);transport++}
 }
 assert.equal(recovered.size,120);assert.deepEqual(s,expected);returns+=120;
}
const gcd=(a,b)=>b?gcd(b,a%b):a, div=[1,2,3,5,6,10,15,30], exact={};
for(const d of div){let f=2n**BigInt(cycles.reduce((s,c)=>s+gcd(c.length,d),0));for(const e of div)if(e<d&&d%e===0)f-=exact[e];exact[d]=f}
console.log({anchors:A,cycles:cycles.map(c=>c.length),trials:200,ticksPerTrial:30,read,write,other,transport,returns,periodCounts:Object.fromEntries(div.map(d=>[d,exact[d].toString()]))});
// Independently derived from the native permutation:
// 1. One stationary access port per orbit suffices to encounter every node
//    exactly once in 30 ticks; fewer than four fixed node ports cannot cover
//    four disjoint cycles under this tick alone.
// 2. Each read/write targets the resident passing that port at that tick.
//    The reference label arrays are NOT needed to operate the sweep; only to
//    check logical identity. The 30-tick sweep is not an arbitrary random-access
//    memory or a proof of simultaneous RTL port timing.
// 3. For binary payloads, Fix(T^d)=2^(4*gcd(30,d)). Exact minimal period
//    follows by divisor subtraction. Short-period payloads exist; the orbit
//    has period 30 as a permutation, not necessarily for every payload.
// 4. Next: interleave noncommuting native clock/top actions and prove a
//    resident identity/readout rule without an owner table. Measure actual
//    backing state, route control, buffering, and integrated silicon cost.
