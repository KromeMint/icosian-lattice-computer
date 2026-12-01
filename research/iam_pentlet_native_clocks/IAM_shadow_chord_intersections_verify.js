// IAM golden-shadow chord intersection certificate. Node.js, no dependencies.
// All geometry exact in Q(phi), limbs represent coordinates /2.
// Linear interpolation along segments is a geometric convention, not a physical clock model.

const packed="ACCCCCCCCBBCDBCCCBBCBDCCCBDBCCBCCBDBCCDCCBCCBCDBCBCCBCBDCBCCDCDBCBCCDCBDCBBDCCBCCBBDCCDCCBDCDBCCCBDCBDCCBCCBCCDBBCCBCCBDBCBCBCBCBCBCBCDCBCBCDCBCBCBCDCDCBCDBCBCCBCDBCDCCBCCCDBCBBCCCDBCDBCCCBDCBBCCCBDCDBCBDCBCCBCBDCDCCBCDCBCBCBCDCBCDCBCDCDCBCBCDCDCDCBCCDCCDBBCCDCCBDDBCBBCCCDBCBDCCCDBBCCCCBDBBCCCCDDBCCCBBCDBCCCBDCDBCCCDBCDBCCCDDCDBDCCCCBDBDCCCCDDBCDBCCCDBCDDCCCCCACCCCCCCCBDBBCCCCBDBDCCCCBBDBCCCCBBDDCCCBCCBDBCCBCCBBDCCBCCDDBCCBCCDBDCCDBBCCBCCDBBCCDCCDBDCCBCCDBDCCDCCCCACCCCCCCCCACCCCCCCECCCCCECCCCCBDBCCBCCBDBCCDCCBDDCCBCCBDDCCDCCDCCBDBCCDCCBBDCCDCCDDBCCDCCDBDCCCDDBBCCCCDDBDCCCCDBDBCCCCDBDDCCCECCCCCBDCBBCCCBDCBDCCCBDBCCCCBBDBCCCCDBDCCCBBCBDCCCBDCBDCCCDBCBDCCCDDCBDDCCCCBBDDCCCCDBDCDBCCCBDCDDCCCDCCBCCDBDCCBCCBDDCBCBCBCDCBCBCDCDCBCDCBCDCBCDCDCDCDBCBCCDCDBCDCCDCCCDBCBDCCCDBCDDCCCBDCBDCCCBDCDDCBDCBCCDCBDCDCCDCDCBCBCDCDCBCDCDCDCDCBCDCDCDCDCDCCDCCDBDCCDCCBDCDBCDBCCCDBCBDCCCDDBCCBCCDDBCCDCCDCCBCDBCDCCBCBDCDCCDCDBCDCCDCBDCDBDCCBCCDBDCCDCCDDCDBCCCDDCBDCCECCCCCCC";
const v=packed.match(/.{8}/g).map(s=>Array.from({length:4},(_,i)=>[s.charCodeAt(2*i)-67,s.charCodeAt(2*i+1)-67]));
const add=([a,b],[c,d])=>[a+c,b+d],neg=([a,b])=>[-a,-b],sub=(x,y)=>add(x,neg(y)),mul=([a,b],[c,d])=>[a*c+b*d,a*d+b*c+b*d];
const zero=([a,b])=>a===0&&b===0;
const eq=(a,b)=>zero(sub(a,b)),sgn=([a,b])=>{const x=2*a+b;if(!x)return Math.sign(b);if(!b||Math.sign(x)===Math.sign(b))return Math.sign(x);return Math.sign(x)*Math.sign(x*x-5*b*b)};
const dot=(i,j)=>v[i].reduce((p,x,k)=>add(p,mul(x,v[j][k])),[0,0]);
const gcd=(a,b)=>b?gcd(b,a%b):Math.abs(a);
function rat(n,d){let x=mul(n,[d[0]+d[1],-d[1]]),y=d[0]*d[0]+d[0]*d[1]-d[1]*d[1];if(y<0){y=-y;x=neg(x)}let g=gcd(gcd(x[0],x[1]),y);return [x[0]/g,x[1]/g,y/g]}
const num=([a,b,c])=>(a+b*(1+Math.sqrt(5))/2)/c;
const adj=mode=>v.map((_,i)=>v.map((_,j)=>j).filter(j=>eq(dot(i,j),mode==='shadow'?[2,-2]:[0,2])));
function diamond(a,b,mode,N=5){
 let A=adj(mode),F=[new Set([a])],B=[new Set([b])];for(let i=1;i<=N;i++){F.push(new Set([...F[i-1]].flatMap(x=>A[x])));B.push(new Set([...B[i-1]].flatMap(x=>A[x])))}
 const D=F.map((s,k)=>[...s].filter(x=>B[N-k].has(x)).sort((a,b)=>a-b));
 const E=D.slice(0,-1).map((s,k)=>s.flatMap(x=>A[x].filter(y=>D[k+1].includes(y)).map(y=>[x,y])));
 return {D,E}
}
const det=(a,b,c,d)=>sub(mul(a,d),mul(b,c));
function cross([a,b],[c,d]){
 if(new Set([a,b,c,d]).size<4)return null;
 const A=v[a],C=v[c],U=v[b].map((x,i)=>sub(x,A[i])),V=v[d].map((x,i)=>sub(C[i],x)),R=C.map((x,i)=>sub(x,A[i]));
 let den=null,t=null,s=null;
 for(let i=0;i<4&&!den;i++)for(let j=i+1;j<4;j++){let z=det(U[i],V[i],U[j],V[j]);if(!zero(z)){den=z;t=det(R[i],V[i],R[j],V[j]);s=det(U[i],R[i],U[j],R[j]);break}}
 if(den===null)return null;
 if(sgn(t)!==sgn(den)||sgn(sub(den,t))!==sgn(den)||sgn(s)!==sgn(den)||sgn(sub(den,s))!==sgn(den))return null;
 if(!U.every((x,i)=>eq(add(mul(x,t),mul(V[i],s)),mul(R[i],den))))return null;
 const coords=A.map((x,i)=>rat(add(mul(x,den),mul(U[i],t)),mul([2,0],den)));
 const den2=coords.reduce((l,x)=>l*x[2]/gcd(l,x[2]),1);
 const ns=coords.map(([a,b,d])=>[a*den2/d,b*den2/d]);
 const norm=rat(ns.reduce((s,x)=>add(s,mul(x,x)),[0,0]),[den2*den2,0]);
 return {coords,t:rat(t,den),s:rat(s,den),norm}
}
const tally=(xs)=>xs.reduce((m,x)=>(m[x]=(m[x]||0)+1,m),{});
function analyze(mode,k){
 const m=diamond(35,59,mode),sum=[...m.E[k-1].map(e=>({e,layer:k-1})),...m.E[k].map(e=>({e,layer:k}))];
 const unique=[...new Map(sum.map(x=>[x.e.slice().sort((a,b)=>a-b).join(','),x])).values()];
 let p=new Map(),pairs=[];
 for(let i=0;i<unique.length;i++)for(let j=i+1;j<unique.length;j++){
  let z=cross(unique[i].e,unique[j].e);if(!z)continue;
  let x={...z,edges:[unique[i].e.map(i=>i+1),unique[j].e.map(i=>i+1)],layers:[unique[i].layer,unique[j].layer]};
  pairs.push(x);const key=JSON.stringify(z.coords);if(!p.has(key))p.set(key,{coords:z.coords,norm:z.norm,edges:new Set(),pairs:[]});let a=p.get(key);a.edges.add(x.edges[0].join('-'));a.edges.add(x.edges[1].join('-'));a.pairs.push(x);
 }
 const pts=[...p.values()].map(x=>({...x,edges:[...x.edges]}));
 return {mode,k,profile:m.D.map(s=>s.length),edgecounts:m.E.map(s=>s.length),shown:unique.length,points:pts,pairs:pairs.length}
}

function assert(ok,msg){if(!ok)throw Error(msg)}
function scan(mode){
 const edges=adj(mode).flatMap((row,i)=>row.filter(j=>i<j).map(j=>[i,j]));
 let pts=new Map(),nPairs=0,edgeHits=new Map(),param=new Set();
 for(let i=0;i<edges.length;i++)for(let j=i+1;j<edges.length;j++){
  let z=cross(edges[i],edges[j]);if(!z)continue;nPairs++;
  param.add(z.t.join(','));param.add(z.s.join(','));
  let k=JSON.stringify(z.coords);if(!pts.has(k))pts.set(k,{coords:z.coords,norm:z.norm,edges:new Set()});
  pts.get(k).edges.add(i);pts.get(k).edges.add(j);
  for(const n of [i,j]){if(!edgeHits.has(n))edgeHits.set(n,new Set());edgeHits.get(n).add(k)}
 }
 return {edges,pts,nPairs,edgeHits,param}
}
const S=scan('shadow'),N=scan('native');
assert(N.edges.length===720&&N.pts.size===0,'native carrier crossings');
assert(S.edges.length===720&&S.pts.size===840&&S.nPairs===8640,'shadow census');
const inner=new Set(v.map(q=>JSON.stringify(q.map(x=>rat(mul(x,[-1,1]),[2,0])))));
const outer=new Set(N.edges.map(([i,j])=>JSON.stringify(v[i].map((x,k)=>rat(mul(add(x,v[j][k]),[2,-1]),[2,0])))));
assert(inner.size===120&&outer.size===720,'shell cardinalities');
for(const [key,p] of S.pts){
 if(inner.has(key)){assert(p.edges.size===12&&p.norm.join(',')==='2,-1,1','inner class')}
 else {assert(outer.has(key)&&p.edges.size===2&&p.norm.join(',')==='7,-4,1','outer class')}
}
assert([...inner,...outer].every(x=>S.pts.has(x)),'shell identities');
assert(S.edgeHits.size===720&&[...S.edgeHits.values()].every(H=>H.size===4&&[...H].filter(x=>inner.has(x)).length===2),'four crossings each edge');
console.log('GLOBAL SHADOW',JSON.stringify({edges:S.edges.length,distinctCrossings:S.pts.size,pairwiseCrossings:S.nPairs,classes:tally([...S.pts.values()].map(p=>p.norm.join(',')+':'+p.edges.size)),interiorIntersectionsPerEdge:tally([...S.edgeHits.values()].map(x=>x.size)),exactParameters:[...S.param],nativeIntersections:N.pts.size}));
const t2=analyze('shadow',2),t4=analyze('shadow',4),K=p=>JSON.stringify(p.coords);
assert(t2.points.length===75&&t4.points.length===48,'diamond intersections');
assert([...t2.points,...t4.points].every(p=>inner.has(K(p))),'slice crossings on inner shell');
const common=t2.points.filter(p=>t4.points.some(q=>K(q)===K(p)));
assert(common.length===42,'common intersections');
console.log('DIAMOND 36->60',JSON.stringify({profile:t2.profile,layerEdges:t2.edgecounts,tick2:{shownEdges:t2.shown,points:t2.points.length,pairs:t2.pairs,multiplicities:tally(t2.points.map(x=>x.edges.length))},tick4:{shownEdges:t4.shown,points:t4.points.length,pairs:t4.pairs,multiplicities:tally(t4.points.map(x=>x.edges.length))},common:common.length,only2:33,only4:6}));
const X=[[0,0,1],[0,0,1],[0,0,1],[-1,1,1]],Xkey=JSON.stringify(X);
assert(K({coords:v[60].map(x=>rat(mul(x,[-1,1]),[2,0]))})===Xkey,'scaled node61');
const p=t4.points.find(p=>K(p)===Xkey),r=t2.points.find(p=>K(p)===Xkey);
assert(p.edges.length===6&&r.edges.length===6,'six segments');
const edged=e=>e.split('-').map(Number).sort((a,b)=>a-b).join('-');
assert(p.edges.map(edged).sort().join()===r.edges.map(edged).sort().join(),'same six undirected segments');
console.log('TARGET',JSON.stringify({coords:X,norm:p.norm,scaledNode:61,edges:p.edges}));
const m=diamond(35,59,'shadow'),X2=[[0,0],[0,0],[0,0],[-2,2]];
const events=[];
for(let k=0;k<5;k++){
 let hits=[];
 for(const [i,j] of m.E[k]){
  const U=v[j].map((x,n)=>sub(x,v[i][n])),R=X2.map((x,n)=>sub(x,v[i][n])),a=U.findIndex(x=>!zero(x)),t=R[a],d=U[a];
  if(sgn(t)===sgn(d)&&sgn(sub(d,t))===sgn(d)&&U.every((x,n)=>eq(mul(x,t),mul(R[n],d))))hits.push({edge:[i+1,j+1],t:rat(t,d)});
 }
 events.push(hits);
}
assert(events.map(x=>x.length).join(',')==='0,1,7,6,0','directed time occurrences');
assert(events[2].filter(x=>x.t.join(',')==='2,-1,1').length===6&&events[3].every(x=>x.t.join(',')==='2,-1,1'),'six simultaneous linear-time crossings');
console.log('DIRECTED LAYER EVENTS',JSON.stringify(events));
console.log('PASS: exact four-dimensional intersections, nested golden-scaled shells, repeated target at ticks 2 and 4.');
