// IAM five-tick shadow junction census, Node.js, no dependencies.
// Exact Q(phi) intersections; screen projections are not used.
// Linear-temporal grouping assumes constant fractional interpolation on each edge.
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

const S=scan('shadow'),A=adj('shadow'),innerKeys=new Map(v.map((q,i)=>[JSON.stringify(q.map(x=>rat(mul(x,[-1,1]),[2,0]))),i]));
const key=(x)=>JSON.stringify(x),anti=v.map(x=>v.findIndex(y=>y.every((c,k)=>eq(c,neg(x[k])))));
const inner=Array(120),outer=[];
for(const [k,p] of S.pts){let e=[...p.edges];if(innerKeys.has(k))inner[innerKeys.get(k)]=e;else outer.push(e)}
assert(inner.every(x=>x.length===12)&&outer.length===720,'intersection index');
const R=Array.from({length:6},()=>Array.from({length:120},()=>new Uint8Array(120)));
for(let p=0;p<120;p++)R[0][p][p]=1;
for(let t=1;t<=5;t++)for(let p=0;p<120;p++)for(let u=0;u<120;u++)if(R[t-1][p][u])for(const w of A[u])R[t][p][w]=1;
const shade=(p,q,l,u,w)=>R[l][p][u]&&R[4-l][q][w];
const inLayer=(p,q,l,u,w)=>shade(p,q,l,u,w)||shade(p,q,l,w,u);
const layerPair=(p,q,k)=>S.edges.map(([u,w])=>+(inLayer(p,q,k-1,u,w)||inLayer(p,q,k,u,w)));
const stats=new Map(),examples={};
function reduce(p,q){
 const f=layerPair(p,q,2),g=layerPair(p,q,4);
 let a=inner.map(ee=>ee.reduce((s,i)=>s+f[i],0)),b=inner.map(ee=>ee.reduce((s,i)=>s+g[i],0));
 let i2=a.filter(n=>n>=2).length,i4=b.filter(n=>n>=2).length,shared=a.filter((n,i)=>n>=2&&b[i]>=2).length;
 let o2=outer.reduce((s,ee)=>s+(ee.every(i=>f[i])?1:0),0),o4=outer.reduce((s,ee)=>s+(ee.every(i=>g[i])?1:0),0);
 let aq=anti[q],ap=anti[p];
 return {i2,i4,shared,o2,o4,max2:Math.max(...a),max4:Math.max(...b),antipodeQ2:a[aq],antipodeQ4:b[aq],antipodeP2:a[ap],antipodeP4:b[ap],q2:a[q],q4:b[q],p2:a[p],p4:b[p],commonSameSix:a.filter((n,i)=>n>=6&&b[i]>=6).length};
}
const totals={pairs:0,has2:0,has4:0,common:0,hasOuter2:0,hasOuter4:0,antipodeQcommon:0,antipodeQsameSix:0,commonSix:0,zeroBoth:0,nonempty:0};
for(let p=0;p<120;p++)for(let q=0;q<120;q++){
 const x=reduce(p,q),d=dot(p,q).join(','),z=key(x);
 if(!stats.has(d))stats.set(d,new Map());const classmap=stats.get(d);classmap.set(z,(classmap.get(z)||0)+1);
 examples[d]??=[p+1,q+1];totals.pairs++;totals.nonempty+=R[5][p][q];totals.has2+=x.i2>0;totals.has4+=x.i4>0;totals.common+=x.shared>0;totals.hasOuter2+=x.o2>0;totals.hasOuter4+=x.o4>0;totals.antipodeQcommon+=x.antipodeQ2>=2&&x.antipodeQ4>=2;totals.antipodeQsameSix+=x.antipodeQ2>=6&&x.antipodeQ4>=6;totals.commonSix+=x.commonSameSix>0;totals.zeroBoth+=x.i2===0&&x.i4===0;
}
const rows=[...stats].map(([d,m])=>({d,example:examples[d],variants:[...m].map(([x,n])=>({...JSON.parse(x),pairs:n}))}));
console.log(JSON.stringify({totals,classes:rows},null,2));

const innerTime=inner.map((ee,i)=>ee.map(e=>{
 const [u,w]=S.edges[e],X=v[i].map(x=>mul(x,[-1,1])),U=v[w].map((x,j)=>sub(x,v[u][j])),P=X.map((x,j)=>sub(x,v[u][j])),j=U.findIndex(x=>!zero(x));
 assert(U.every((x,k)=>eq(mul(x,P[j]),mul(P[k],U[j]))),'inner point on edge');
 const frac=rat(P[j],U[j]);assert(frac.join(',')==='2,-1,1'||frac.join(',')==='-1,1,1','inner crossing parameter');
 return [u,w,frac.join(',')==='2,-1,1'?0:1]
}));
function timeCounts(p,q,k){
 const C=new Uint8Array(120);
 for(let z=0;z<120;z++){
  let max=0;
  for(let l=k-1;l<=k;l++){
   let a=0,b=0;const F=R[l][p],B=R[4-l][q];
   for(const [u,w,t] of innerTime[z]){
    if(F[u]&&B[w]){if(t===0)a++;else b++}
    if(F[w]&&B[u]){if(t===0)b++;else a++}
   }
   max=Math.max(max,a,b);
  }
  C[z]=max;
 }
 return C;
}
const tc=new Map();let hasBoth=0,sharedBoth=0,aqBoth=0,sixBoth=0;
for(let p=0;p<120;p++)for(let q=0;q<120;q++){
 const a=timeCounts(p,q,2),b=timeCounts(p,q,4);
 let f=0,g=0,c=0,c6=0;
 for(let i=0;i<120;i++){f+=(a[i]>=2);g+=(b[i]>=2);c+=(a[i]>=2&&b[i]>=2);c6+=(a[i]>=6&&b[i]>=6)}
 let x=[f,g,c,a[anti[q]],b[anti[q]],c6].join(',');
 const d=dot(p,q).join(',');if(!tc.has(d))tc.set(d,new Map());let m=tc.get(d);m.set(x,(m.get(x)||0)+1);
 hasBoth+=f>0&&g>0;sharedBoth+=c>0;aqBoth+=a[anti[q]]>=2&&b[anti[q]]>=2;sixBoth+=c6>0;
}
console.log(JSON.stringify({linearTemporal:{hasBoth,sharedBoth,aqBoth,sixBoth},classes:[...tc].map(([d,m])=>({d,values:[...m]}))},null,2));

assert(totals.pairs===14400&&totals.has2===14400&&totals.has4===14400&&totals.common===14280,'spatial census');
assert(totals.antipodeQcommon===12840&&totals.antipodeQsameSix===6840&&totals.hasOuter2===5400&&totals.hasOuter4===0,'shell census');
assert([...stats.values()].every(m=>m.size===1),'nine uniform endpoint classes');
assert(hasBoth===14400&&sharedBoth===14280&&aqBoth===12840&&sixBoth===6840,'fractional temporal census');
assert([...tc.values()].every(m=>m.size===1),'nine temporal classes');
console.log('PASS: exact global 14,400-pair spatial and linear-interpolated temporal junction census.');
