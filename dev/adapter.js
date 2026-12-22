// Connects the app to a private Firebase database. The connection details travel in the link after the # sign.
import {initializeApp,deleteApp} from 'firebase/app';
import {getFirestore,initializeFirestore,collection,doc,query,where,onSnapshot,setDoc,updateDoc,deleteDoc,getDocFromServer,FieldPath} from 'firebase/firestore';
const ls={get:k=>{try{return localStorage.getItem(k)}catch{return null}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch{}}};
const rid=n=>{const a=crypto.getRandomValues(new Uint8Array(n));return [...a].map(x=>'abcdefghijkmnpqrstuvwxyz23456789'[x%32]).join('')};
const enc=a=>btoa(a.join('|')).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''),dec=s=>{try{const a=atob(s.replace(/-/g,'+').replace(/_/g,'/')).split('|');return a.length===3&&/^[a-z0-9-]{4,40}$/.test(a[0])&&/^[\w-]{20,60}$/.test(a[1])&&/^[a-z0-9]{16,64}$/.test(a[2])?a:null}catch{return null}};
const open=c=>{const app=initializeApp({projectId:c[0],apiKey:c[1]},'g'+Math.random());return [app,initializeFirestore(app,{ignoreUndefinedProperties:true})]};
const plain=v=>v&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).length;
const flat=(o,p=[],out=[])=>{for(const[k,v]of Object.entries(o))plain(v)?flat(v,[...p,k],out):out.push(new FieldPath(...p,k),v);return out};
const soon=p=>Promise.race([p,new Promise(r=>setTimeout(r,6000))]); // offline writes are kept and sent later
const DEF='אדוני המלחמות',RULES=`rules_version = '2';\nservice cloud.firestore {\n  match /databases/{database}/documents {\n    match /groups/{group}/{col}/{item} {\n      allow read, write: if group.matches('^[a-z0-9]{32}$');\n    }\n  }\n}`;
const ukey=c=>'uid.'+c[2].slice(0,12),list=()=>{try{const l=JSON.parse(ls.get('comms')||'[]');return Array.isArray(l)?l.filter(c=>c&&dec(c.h||'')):[]}catch{return[]}},keep=(h,n)=>{const l=list(),i=l.findIndex(c=>c.h===h);if(i<0)l.push({h,n:n||DEF});else if(n)l[i].n=n;ls.set('comms',JSON.stringify(l))};
const last=dec(ls.get('conf')||'');if(last&&ls.get('uid')&&!ls.get(ukey(last)))ls.set(ukey(last),ls.get('uid')); // people from before communities existed
let conf=dec(location.hash.slice(1));
if(conf)ls.set('conf',location.hash.slice(1));
else if((conf=dec(ls.get('conf')||'')))history.replaceState(null,'','#'+ls.get('conf'));
window.SITE={rid,setUid:u=>conf&&ls.set(ukey(conf),u),photos:{},onPhotos:()=>{},link:h=>location.origin+location.pathname+'#'+(h||ls.get('conf')),name:DEF,onName:()=>{},rulesText:RULES,rulesUrl:()=>`https://console.firebase.google.com/project/${conf?.[0]}/firestore/rules`,comms:()=>list().map(c=>({...c,on:c.h===ls.get('conf')})),go:h=>{if(!dec(h||''))return false;ls.set('conf',h);history.replaceState(null,'','#'+h);location.reload();return true}};
addEventListener('hashchange',()=>{if(dec(location.hash.slice(1)))location.reload()});
if(conf){
  const [,fs]=open(conf),base=['groups',conf[2]];
  const col=n=>collection(fs,...base,n),ref=p=>doc(fs,...base,...p.split('/'));
  const Q=(n,q)=>({where:(...a)=>Q(n,query(q,where(...a))),onSnapshot:(f,e)=>onSnapshot(q,{includeMetadataChanges:true},s=>f({docs:s.docs.map(d=>({id:d.id,exists:true,data:()=>d.data()})),metadata:{fromCache:s.metadata.fromCache}}),e),
    add:async d=>{const id=rid(16);await soon(setDoc(ref(n+'/'+id),d));return{id}}});
  const db={collection:n=>Q(n,col(n)),doc:p=>({set:d=>soon(setDoc(ref(p),d)),update:d=>{const f=flat(d);return f.length?soon(updateDoc(ref(p),...f)):Promise.resolve()},delete:()=>soon(deleteDoc(ref(p)))})};
  const read=b=>new Promise((r,j)=>{const x=new FileReader();x.onload=()=>r(x.result);x.onerror=j;x.readAsDataURL(b)});
  const me=ls.get('conf');keep(me);window.SITE.name=list().find(c=>c.h===me)?.n||DEF;
  if(!ls.get(ukey(conf)))ls.set(ukey(conf),rid(16));
  onSnapshot(ref('meta/info'),s=>{const n=s.data()?.name;if(typeof n==='string'&&n){keep(me,n);window.SITE.onName(n)}},()=>{});
  const sure=p=>Promise.race([p,new Promise((_,j)=>setTimeout(()=>j({code:'timeout'}),12000))]);
  window.SITE.rename=async n=>{await sure(setDoc(ref('meta/info'),{name:n}));keep(me,n);window.SITE.onName(n)};
  window.SITE.create=async n=>{const k=rid(32);await sure(setDoc(doc(fs,'groups',k,'meta','info'),{name:n}));const h=enc([conf[0],conf[1],k]);keep(h,n);return h};
  onSnapshot(col('photos'),s=>{for(const d of s.docs){const u=d.data().d;if(/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(u||''))window.SITE.photos[d.id]=u}window.SITE.onPhotos()},()=>{});
  window.claude={use:async n=>({db,user:{id:async()=>ls.get(ukey(conf)),can:async()=>true},assets:{upload:async b=>{const id=rid(16);await soon(setDoc(ref('photos/'+id),{d:await read(b)}));return{id}}}})[n]??null};
}else{
  window.claude={use:()=>new Promise(()=>{})};
  document.body.classList.add('setup');
  const $=i=>document.getElementById(i);
  let sec=ls.get('newsecret');if(!/^[a-z0-9]{32}$/.test(sec||'')){sec=rid(32);ls.set('newsecret',sec)}
  $('rules').textContent=RULES;
  const copy=async(id,b)=>{try{await navigator.clipboard.writeText($(id).textContent);b.textContent='הועתק'}catch{const r=document.createRange();r.selectNodeContents($(id));getSelection().removeAllRanges();getSelection().addRange(r);b.textContent='מסומן, עכשיו להעתיק'}};
  $('imhost').onclick=()=>{$('host').hidden=false;$('imhost').hidden=true};
  $('cprules').onclick=e=>copy('rules',e.target);$('cplink').onclick=e=>copy('thelink',e.target);
  $('check').onclick=async e=>{
    const t=$('cfg').value,g=k=>t.match(new RegExp(k+'["\']?\\s*:\\s*["\']([^"\']+)'))?.[1],c=[g('projectId'),g('apiKey'),sec],m=x=>$('cres').textContent=x;
    if(!c[0]||!c[1]||!dec(enc(c)))return m('לא מצאתי שם apiKey ו-projectId. צריך להעתיק את כל הקטע שמתחיל ב-const firebaseConfig.');
    e.target.disabled=true;m('בודק חיבור…');let app;
    try{let fs;[app,fs]=open(c);const r=doc(fs,'groups',sec,'meta','check');await Promise.race([setDoc(r,{ok:true}).then(()=>getDocFromServer(r)),new Promise((_,j)=>setTimeout(()=>j({code:'timeout'}),15000))]);
      ls.set('conf',enc(c));$('thelink').textContent=window.SITE.link();$('done').hidden=false;$('golink').href=window.SITE.link();$('golink').onclick=()=>setTimeout(()=>location.reload(),50);m('עובד! הקישור של החבורה מוכן:')}
    catch(x){m(x?.code==='permission-denied'?'המסד קיים אבל חוסם אותנו. חזרו לשלב הכללים, הדביקו מחדש ולחצו Publish. אם הרגע לחצתם, חכו דקה ונסו שוב.':'אין תשובה מהמסד. בדקו שיצרתם Firestore Database ושהעתקתם את ההגדרות מאותו פרויקט.')}
    finally{e.target.disabled=false;if(app)deleteApp(app).catch(()=>{})}
  };
}
