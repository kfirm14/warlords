// Tiny shared stand-in for Firestore, used only by test_guest.py. The test keeps the data and enforces the access rules.
const rpc=(...a)=>window.__fs(JSON.stringify(a)).then(r=>{const o=JSON.parse(r);if(o.err)throw{code:o.err};return o.ok});
const cp=v=>JSON.parse(JSON.stringify(v));
export class FieldPath{constructor(...p){this.p=p}}
export const getFirestore=()=>({}),initializeFirestore=()=>({});
export const collection=(f,...p)=>({c:p.join('/'),w:[]}),doc=(f,...p)=>({d:p.join('/'),id:p.at(-1)}),query=(q,w)=>({...q,w:[...q.w,w]}),where=(f,o,v)=>[f,o,v];
const snapD=(r,v)=>({id:r.id,ref:r,exists:()=>v!=null,data:()=>v==null?undefined:v,metadata:{fromCache:false}});
const col=async q=>{const l=(await rpc('list',q.c)).filter(([,v])=>q.w.every(([f,o,x])=>v[f]>=x));return{docs:l.map(([id,v])=>snapD({d:q.c+'/'+id,id},v)),metadata:{fromCache:false}}};
export const getDocs=col,getDoc=async r=>snapD(r,await rpc('get',r.d)),getDocFromServer=getDoc;
export const setDoc=(r,v)=>rpc('set',r.d,cp(v)),deleteDoc=r=>rpc('del',r.d),updateDoc=(r,...a)=>{const l=[];if(a[0] instanceof FieldPath)for(let i=0;i<a.length;i+=2)l.push([a[i].p,a[i+1]]);else for(const[k,v]of Object.entries(a[0]))l.push([[k],v]);return rpc('upd',r.d,cp(l))};
export const onSnapshot=(q,...a)=>{if(typeof a[0]==='object')a.shift();let last,on=true;const t=async()=>{if(!on)return;try{const s=q.d?await getDoc(q):await col(q),k=JSON.stringify(q.d?s.data()??null:s.docs.map(d=>[d.id,d.data()]));if(on&&k!==last){last=k;a[0](s)}}catch(e){on=false;return a[1]?.(e)}setTimeout(t,60)};t();return()=>{on=false}};
export const writeBatch=()=>{const l=[];return{set:(r,v)=>l.push([r,v]),commit:async()=>{for(const[r,v]of l)await setDoc(r,v)}}};
export const runTransaction=async(f,fn)=>{const l=[],r=await fn({get:getDoc,update:(r,v)=>l.push([r,v])});for(const[r,v]of l)await updateDoc(r,v);return r};
