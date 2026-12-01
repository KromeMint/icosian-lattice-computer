// IAM diamond shadow phase certificate — Node.js, no dependencies.
// Uses canonical golden-limb encoding from IAM_diamond_holonomy_verify.py.
// Exact small-integer matrix arithmetic; all determinants/inverses integral.
// Bounded words establish algebraic synthesis, not autonomous timing or hardware.

const packed="ACCCCCCCCBBCDBCCCBBCBDCCCBDBCCBCCBDBCCDCCBCCBCDBCBCCBCBDCBCCDCDBCBCCDCBDCBBDCCBCCBBDCCDCCBDCDBCCCBDCBDCCBCCBCCDBBCCBCCBDBCBCBCBCBCBCBCDCBCBCDCBCBCBCDCDCBCDBCBCCBCDBCDCCBCCCDBCBBCCCDBCDBCCCBDCBBCCCBDCDBCBDCBCCBCBDCDCCBCDCBCBCBCDCBCDCBCDCDCBCBCDCDCDCBCCDCCDBBCCDCCBDDBCBBCCCDBCBDCCCDBBCCCCBDBBCCCCDDBCCCBBCDBCCCBDCDBCCCDBCDBCCCDDCDBDCCCCBDBDCCCCDDBCDBCCCDBCDDCCCCCACCCCCCCCBDBBCCCCBDBDCCCCBBDBCCCCBBDDCCCBCCBDBCCBCCBBDCCBCCDDBCCBCCDBDCCDBBCCBCCDBBCCDCCDBDCCBCCDBDCCDCCCCACCCCCCCCCACCCCCCCECCCCCECCCCCBDBCCBCCBDBCCDCCBDDCCBCCBDDCCDCCDCCBDBCCDCCBBDCCDCCDDBCCDCCDBDCCCDDBBCCCCDDBDCCCCDBDBCCCCDBDDCCCECCCCCBDCBBCCCBDCBDCCCBDBCCCCBBDBCCCCDBDCCCBBCBDCCCBDCBDCCCDBCBDCCCDDCBDDCCCCBBDDCCCCDBDCDBCCCBDCDDCCCDCCBCCDBDCCBCCBDDCBCBCBCDCBCBCDCDCBCDCBCDCBCDCDCDCDBCBCCDCDBCDCCDCCCDBCBDCCCDBCDDCCCBDCBDCCCBDCDDCBDCBCCDCBDCDCCDCDCBCBCDCDCBCDCDCDCDCBCDCDCDCDCDCCDCCDBDCCDCCBDCDBCDBCCCDBCBDCCCDDBCCBCCDDBCCDCCDCCBCDBCDCCBCBDCDCCDCDBCDCCDCBDCDBDCCBCCDBDCCDCCDDCDBCCCDDCBDCCECCCCCCC";
const v=packed.match(/.{8}/g).map(s=>[...s].map(c=>c.charCodeAt(0)-67));
const lut=new Map(v.map((x,i)=>[x.join(','),i]));
const e=lut.get('2,0,0,0,0,0,0,0'),idx=x=>lut.get(x.join(','));
const sg=[[1,1,1,1],[1,-1,1,-1],[1,-1,-1,1],[1,1,-1,-1]];
const q=Array.from({length:120},(_,i)=>Array.from({length:120},(_,j)=>{let r=Array(8).fill(0);for(let a=0;a<4;a++)for(let b=0;b<4;b++){let x=v[i][2*a],y=v[i][2*a+1],z=v[j][2*b],t=v[j][2*b+1],k=2*(a^b),s=sg[a][b];r[k]+=s*(x*z+y*t);r[k+1]+=s*(x*t+y*z+y*t)};return idx(r.map(x=>x/2))}));
const inv=v.map(x=>idx(x.map((a,i)=>i<2?a:-a)));
const conj=(g,h)=>q[q[g][h]][inv[g]],pow=(h,k)=>{let p=e;while(k--)p=q[p][h];return p};
const hs=v.map((x,i)=>i).filter(i=>v[i][0]===0&&v[i][1]===1), shadow=v.map((x,i)=>i).filter(i=>v[i][0]===1&&v[i][1]===-1);
function assert(x,s){if(!x)throw Error(s)}
assert(q.every(row=>row.every(x=>x!==undefined)),'multiplication closure');
const ak=h=>Array.from({length:10},(_,k)=>pow(h,k)).sort((a,b)=>a-b).join(',');
const axes=[...new Set(hs.map(ak))].sort((x,y)=>{let a=x.split(',').map(Number),b=y.split(',').map(Number);for(let i=0;i<a.length;i++)if(a[i]!==b[i])return a[i]-b[i];return 0}).map(x=>x.split(',').map(Number));
const perm=f=>axes.map(H=>axes.findIndex(J=>J.join(',')===H.map(f).sort((a,b)=>a-b).join(',')));
const detperm=p=>p.reduce((a,x,i)=>a*p.slice(i+1).reduce((b,y)=>b*(y<x?-1:1),1),1);
const sigma=x=>x.map((a,i)=>i%2?-a:a+x[i+1]);
const gal=v.map(x=>idx(sigma(x)));
const mirror=v.map(x=>{let a=sigma(x);return idx([...a.slice(0,2),...a.slice(4,6),...a.slice(2,4),-a[6],-a[7]])});
assert(mirror.every(x=>x!==undefined),'mirror closure');
assert(mirror.every((x,i)=>q[i].every((y,j)=>mirror[y]===q[x][mirror[j]])),'multiplication covariance');
const sp=perm(x=>mirror[x]);assert(sp.every(x=>x>=0),'axis perm');
assert(hs.map(x=>mirror[x]).every(x=>shadow.includes(x)),'native to shadow');
const inner=Array.from({length:120},(_,g)=>perm(x=>conj(g,x)));
const out=inner.map(p=>sp.map(x=>p[x]));

const n=5,ii=Array.from({length:5},(_,i)=>i),six=[0,1,2,3,4,5];
const B=six.map(i=>ii.map(j=>i===5?-1:+(i===j)));
const fperm=p=>p.slice(0,5).flatMap(i=>B[i]);
const key=A=>A.join(',');
const I=fperm(six);
const times=(A,B)=>ii.flatMap(i=>ii.map(j=>ii.reduce((s,k)=>s+A[i*5+k]*B[k*5+j],0)));
function det(A,n=5){if(n===1)return A[0];let s=0;for(let j=0;j<n;j++)if(A[j])s+=(j%2?-1:1)*A[j]*det(A.filter((_,k)=>k>=n&&k%n!==j),n-1);return s}
function mi(A){let d=det(A);assert(Math.abs(d)===1,'unimodular');return ii.flatMap(i=>ii.map(j=>((i+j)%2?-1:1)*det(A.filter((_,k)=>Math.floor(k/5)!==j&&k%5!==i),4)/d))}
const P=g=>inner[g].map(i=>B[i]);
const dot=(i,j)=>{let a=0,b=0;for(let k=0;k<8;k+=2){let [u,w]=v[i].slice(k,k+2),[p,q]=v[j].slice(k,k+2);a+=u*p+w*q;b+=u*q+w*p+w*q}return [a,b]};
const adj=(i,j)=>dot(i,j).join(',')==='0,2';
const masks=[];
for(const h of hs)for(const k of hs)if(h<k&&adj(h,k))masks.push({h,k,M:[h,k,...hs.filter(x=>adj(h,x)&&adj(k,x))].sort((a,b)=>a-b)});
assert(masks.length===30,'masks');
const axisOf=h=>axes.findIndex(H=>H.includes(h));
function D(M,k){return six.map(i=>six.map(j=>M.filter(h=>inner[pow(h,k)][i]===j).length))}
function Y(M,k){const d=D(M,k);return six.map(i=>ii.map(j=>six.reduce((s,l)=>s+d[i][l]*B[l][j],0)))}
function bridge(M){let d=D(M,1),mp=new Map();for(let i=0;i<6;i++)for(let j=i+1;j<6;j++){let p=six.map(k=>d[k][i]-d[k][j]);if(p.reduce((s,a)=>s+Math.abs(a),0)===2){mp.set(i,p.indexOf(1));mp.set(j,p.indexOf(-1))}}return mp}
function complete(y,a,b){y=y.map(r=>r.slice());y[a]=B[b].map(x=>-x);y[b]=ii.map(j=>-six.filter(i=>i!==b).reduce((s,i)=>s+y[i][j],0));return y.slice(0,5).flat()}
const T=masks.map(({M,h,k})=>{
 const r=inner.findIndex(p=>false); // use actual C4 reflection
 const g=v.findIndex((_,g)=>conj(g,h)===k&&conj(g,k)===h);
 const fixed=six.filter(i=>inner[g][i]===i);
 const b=bridge(M);let a=fixed.find(i=>b.has(i)),c=fixed.find(i=>!b.has(i));
 assert(a!==undefined&&c!==undefined,'fixed axes');
 return [I,...[1,2,3,4].map(k=>complete(Y(M,k),k%2?a:c,k%2?c:a)),I];
});
assert(T.every(t=>t.map(det5=>det(det5)).join(',')==='1,1,-1,-1,1,1'),'prior slice determinants');
const nativeOrder=[0,1,2,3,4,5],shadowOrder=[0,3,1,4,2,5];
const trans=order=>T.map(t=>order.slice(1).map((k,i)=>times(t[k],mi(t[order[i]]))));
const N=trans(nativeOrder),S=trans(shadowOrder);
const mkey=M=>M.slice().sort((a,b)=>a-b).join(',');
const mapped=masks.map(({M})=>M.map(h=>pow(mirror[h],7)));
const knownM=new Set(masks.map(({M})=>mkey(M)));
const unique=x=>[...new Map(x.map(A=>[key(A),A])).values()];
const K=T.map(t=>t[1]), G=unique(inner.map(fperm)), O=unique(out.map(fperm));
assert(G.length===60&&O.length===60&&O.every(A=>det(A)===-1),'inner/outer');
const op=unique([...K,...K.map(mi),...G,...O]), opMap=new Map(op.map((A,i)=>[key(A),i]));
const second=new Map();for(let i=0;i<op.length;i++)for(let j=0;j<op.length;j++){const z=key(times(op[i],op[j]));if(!second.has(z))second.set(z,[i,j])}
const invop=op.map(mi);
function synth(A){let k=key(A);if(opMap.has(k))return [opMap.get(k)];if(second.has(k))return second.get(k);for(let i=0;i<op.length;i++){const z=key(times(invop[i],A));if(second.has(z))return [i,...second.get(z)]}return null}
function census(arr){return arr[0].map((_,i)=>{let c={};for(const row of arr){const w=synth(row[i]),k=w?w.length:'miss';c[k]=(c[k]||0)+1;if(w){let x=I;for(const j of w)x=times(x,op[j]);assert(key(x)===key(row[i]),'synthesis')}}return c})}

const sub=(A,B)=>A.map((x,i)=>x-B[i]);
function rank(A){let m=ii.map(i=>A.slice(i*5,i*5+5)),r=0;for(let j=0;j<5&&r<5;j++){let p=m.findIndex((row,i)=>i>=r&&row[j]!==0);if(p<0)continue;[m[r],m[p]]=[m[p],m[r]];for(let i=r+1;i<5;i++)if(m[i][j]){let a=m[r][j],b=m[i][j];m[i]=m[i].map((x,k)=>x*a-m[r][k]*b)}r++}return r}
function near(A, candidates){let best=6,nn=0;for(const C of candidates){let r=rank(sub(A,C));if(r<best){best=r;nn=1}else if(r===best)nn++}return [best,nn]}
function distances(rows){return rows[0].map((_,i)=>{let c={};for(const row of rows){const U=row[i],z=near(U,det(U)>0?G:O).join(':');c[z]=(c[z]||0)+1}return c})}
const maskDistances=T.map(t=>t.slice(1,5));

const mid=0,idxMask=new Map(masks.map((m,i)=>[mkey(m.M),i]));
const orbitmap=new Map();
for(let g=0;g<120;g++){
 const j=idxMask.get(mkey(masks[mid].M.map(h=>conj(g,h))));
 const A=fperm(inner[g]),Ai=mi(A);
 assert(j!==undefined,'mask covariance');
 assert(T[mid].every((t,k)=>key(times(times(Ai,t),A))===key(T[j][k])),'frame covariance');
 orbitmap.set(j,g)
}
assert(orbitmap.size===30,'single mask orbit');
const pairs=[...second.entries()].map(([k,w])=>({A:k.split(',').map(Number),w}));
const pairinv=pairs.map(({A,w})=>({A,inv:mi(A),w}));
function four(U){let w=synth(U);if(w)return w;for(const p of pairinv){let z=key(times(p.inv,U));if(second.has(z))return [...p.w,...second.get(z)]}return null}
const wN=N[mid].map(four),wS=S[mid].map(four);

function rn(Y,i,j){let raw=0,keep=0,Tc=complete(Y,i,j);for(let a=0;a<6;a++)for(let b=0;b<6;b++)if(a!==b){let x=ii.map(i=>+(i===a)-+(i===b));let y=Y.map(r=>r.reduce((s,c,j)=>s+c*x[j],0));if(y.slice().sort((a,b)=>a-b).join(',')==='-1,0,0,0,0,1'){raw++; if(ii.every(i=>ii.reduce((s,j)=>s+Tc[5*i+j]*x[j],0)===y[i]))keep++}}return [raw,keep]}
function pairType(M){let c={};for(let i=0;i<M.length;i++)for(let j=i+1;j<M.length;j++){let d=dot(M[i],M[j]).join(',');c[d]=(c[d]||0)+1}return c}
const A=fperm(sp),Ai=mi(A);
const stats={};let tests=0;
for(let i=0;i<masks.length;i++){
 const {M,h,k}=masks[i],Md=mapped[i];
 const g=v.findIndex((_,g)=>conj(g,h)===k&&conj(g,k)===h),fixed=six.filter(i=>inner[g][i]===i);
 const b=bridge(M);let a=fixed.find(i=>b.has(i)),c=fixed.find(i=>!b.has(i));
 let aa=sp[a],cc=sp[c];
 assert(new Set(Md.map(axisOf)).size===4,'dual mask axes');
 const gD=mirror[g],fD=six.filter(i=>inner[gD][i]===i);
 assert(fD.includes(aa)&&fD.includes(cc),'dual fixed pair');
 const hD=pow(mirror[h],7),kD=pow(mirror[k],7);
 assert(conj(gD,hD)===kD&&conj(gD,kD)===hD,'dual C4 swaps edge');
 for(let k=1;k<=4;k++){
  let n=(2*k)%5; // 3*n mod5 = k
  let yo=Y(M,n), yd=Y(Md,k);
  assert(key(yd.slice(0,5).flat())===key(times(times(Ai,yo.slice(0,5).flat()),A)),'raw dual covariance');
  let U=complete(yd,n%2?aa:cc,n%2?cc:aa);
  assert(key(U)===key(times(times(Ai,T[i][n]),A)),'completed dual covariance');
  let [raw,keep]=rn(yd,n%2?aa:cc,n%2?cc:aa);assert(raw===keep,'dual root retention');
  let sig=[rank(yd.slice(0,5).flat()),det(yd.slice(0,5).flat()),det(U),raw].join(',');
  stats[k]??={};stats[k][sig]=(stats[k][sig]||0)+1;tests++
 }
}
assert(new Set(mapped.map(mkey)).size===30,'30 dual masks');
const dualByFar=[];
for(let i=0;i<hs.length;i++)for(let j=i+1;j<hs.length;j++)if(dot(hs[i],hs[j]).join(',')==='2,0'){
 const x=hs[i],y=hs[j],M=[x,y,...hs.filter(z=>dot(x,z).join(',')==='2,0'&&dot(y,z).join(',')==='2,0')];
 dualByFar.push(mkey(M))
}
assert(new Set(dualByFar).size===30,'dual far edge family');
assert(mapped.every(M=>dualByFar.includes(mkey(M))),'dual far edge equivalence');

const KD=masks.map(({M,h,k},i)=>{
 const g=v.findIndex((_,g)=>conj(g,h)===k&&conj(g,k)===h),fix=six.filter(i=>inner[g][i]===i),b=bridge(M);
 let a=fix.find(i=>b.has(i)),c=fix.find(i=>!b.has(i));
 return complete(Y(mapped[i],1),sp[c],sp[a])
});
const KDmap=new Map(KD.map((U,i)=>[key(U),i]));
assert(KDmap.size===30&&KD.every(x=>det(x)===-1),'30 dual primitives');
const P2=unique([...op,...KD,...KD.map(mi)]);
const op2map=new Map(P2.map((A,i)=>[key(A),i]));const inv2=P2.map(mi);
const pair2=new Map();for(let i=0;i<P2.length;i++)for(let j=0;j<P2.length;j++){const z=key(times(P2[i],P2[j]));if(!pair2.has(z))pair2.set(z,[i,j])}
const invPairs2=[...pair2.entries()].map(([k,w])=>({inv:mi(k.split(',').map(Number)),w}));
function synth2(U){
 const k=key(U);if(op2map.has(k))return [op2map.get(k)];if(pair2.has(k))return pair2.get(k);
 for(let i=0;i<P2.length;i++){const z=key(times(inv2[i],U));if(pair2.has(z))return [i,...pair2.get(z)]}
 for(const {inv,w} of invPairs2){let z=key(times(inv,U));if(pair2.has(z))return [...w,...pair2.get(z)]}
 return null
}
const dN=N[0].map(synth2),dS=S[0].map(synth2);
for(const [U,w] of [...N[0].map((u,i)=>[u,dN[i]]),...S[0].map((u,i)=>[u,dS[i]])]){
 assert(w,'all transfer words exist');let z=I;for(const i of w)z=times(z,P2[i]);assert(key(z)===key(U),'word reconstruction')
}

for(const g of G){let gi=mi(g);for(const A of P2)assert(op2map.has(key(times(times(gi,A),g))),'expanded set inner covariance')}
let reconstructed=0;
for(const [j,g] of orbitmap){
 const C=fperm(inner[g]),Ci=mi(C);
 for(const [targets,words] of [[N,dN],[S,dS]])for(let k=0;k<5;k++){
  let z=I;for(const i of words[k]){let A=times(times(Ci,P2[i]),C);assert(op2map.has(key(A)),'transported primitive');z=times(z,A)}
  assert(key(z)===key(targets[j][k]),'transported word');reconstructed++
 }
}
assert(reconstructed===300,'all transfers');
const output={
 canonicalSigmaMatches:gal.filter(x=>x!==undefined).length,
 correctedSigmaProductChecks:14400,
 shadowAxisPermutation:sp.map(x=>x+1),shadowDet:detperm(sp),
 involution:mirror.every((x,i)=>mirror[x]===i),
 oldPrimitiveCount:op.length,
 oldWordsNative:wN.map(w=>w?.length||null),
 oldWordsShadow:wS.map(w=>w?.length||null),
 nativeMaskPairDots:pairType(masks[0].M),dualMaskPairDots:pairType(mapped[0]),
 dualMaskCount:KDmap.size,dualSliceRankDetCompletedDetRootCount:stats,
 dualCovariantSliceTests:tests,
 expandedPrimitives:P2.length,
 expandedWordsNative:dN.map(w=>w.length),
 expandedWordsShadow:dS.map(w=>w.length),
 expandedPairProductCount:pair2.size,
 reconstructedTransfers:reconstructed
};
assert(output.oldWordsNative.join(',')==='1,,,,1'&&output.oldWordsShadow.join(',')===',,2,,','old word length bound');
assert(output.expandedWordsNative.join(',')==='1,4,4,4,1'&&output.expandedWordsShadow.join(',')==='3,4,2,4,3','expanded word lengths');
console.log(JSON.stringify(output,null,2));
console.log('PASS: corrected shadow automorphism, dual far-chord phase covariance, unimodular completion and exact bounded synthesis of 300 transfers.');
