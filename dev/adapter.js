// Connects the app to a private Firebase database. The connection details travel in the link after the # sign.
import {initializeApp,deleteApp} from 'firebase/app';
import {getFirestore,initializeFirestore,collection,doc,query,where,onSnapshot,setDoc,updateDoc,deleteDoc,getDocFromServer,getDocs,writeBatch,runTransaction,FieldPath} from 'firebase/firestore';
const ls={get:k=>{try{return localStorage.getItem(k)}catch{return null}},set:(k,v)=>{try{localStorage.setItem(k,v)}catch{}}};
const rid=n=>{const a=crypto.getRandomValues(new Uint8Array(n));return [...a].map(x=>'abcdefghijkmnpqrstuvwxyz23456789'[x%32]).join('')};
const enc=a=>btoa(a.join('|')).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,''),dec=s=>{try{const a=atob(s.replace(/-/g,'+').replace(/_/g,'/')).split('|');return (a.length===3||(a.length===4&&a[3]==='e'))&&/^[a-z0-9-]{4,40}$/.test(a[0])&&/^[\w-]{20,60}$/.test(a[1])&&/^[a-z0-9]{16,64}$/.test(a[2])?a:null}catch{return null}};
const open=c=>{const app=initializeApp({projectId:c[0],apiKey:c[1]},'g'+Math.random());return [app,initializeFirestore(app,{ignoreUndefinedProperties:true})]};
const plain=v=>v&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).length;
const flat=(o,p=[],out=[])=>{for(const[k,v]of Object.entries(o))plain(v)?flat(v,[...p,k],out):out.push(new FieldPath(...p,k),v);return out};
const soon=p=>Promise.race([p,new Promise(r=>setTimeout(r,6000))]); // offline writes are kept and sent later
const DEF='אדוני המלחמות',RULES=`rules_version = '2';\nservice cloud.firestore {\n  match /databases/{database}/documents {\n    match /groups/{group}/{col}/{item} {\n      allow read, write: if group.matches('^[a-z0-9]{32}$');\n    }\n  }\n}`;
const ukey=c=>'uid.'+c[2].slice(0,12),list=()=>{try{const l=JSON.parse(ls.get('comms')||'[]');return Array.isArray(l)?l.filter(c=>c&&dec(c.h||'')):[]}catch{return[]}},keep=(h,n)=>{const l=list(),i=l.findIndex(c=>c.h===h);if(i<0)l.push({h,n:n||DEF});else if(n)l[i].n=n;ls.set('comms',JSON.stringify(l))};
const last=dec(ls.get('conf')||'');if(last&&ls.get('uid')&&!ls.get(ukey(last)))ls.set(ukey(last),ls.get('uid')); // people from before communities existed
let conf=dec(location.hash.slice(1)),openMeet='';
const roomMap=()=>{try{return JSON.parse(ls.get('rooms')||'{}')||{}}catch{return{}}};
if(conf?.[3]){ // an event link: people who are already in its community go to the event there
  const r=roomMap()[conf[2]];
  if(r&&dec(r[0]||'')){ls.set('conf',r[0]);conf=dec(r[0]);openMeet=r[1];history.replaceState(null,'','#'+r[0])}
}
// a "start" link carries only the database address: whoever opens it creates a community of their own
const startOf=h=>{try{const p=atob(h.replace(/-/g,'+').replace(/_/g,'/')).split('|');return p.length===3&&p[2]==='new'&&/^[a-z0-9-]{4,40}$/.test(p[0])&&/^[\w-]{20,60}$/.test(p[1])?p:null}catch{return null}};
const start=conf?null:startOf(location.hash.slice(1));
const guest=!!conf?.[3];
if(conf&&!guest)ls.set('conf',location.hash.slice(1));
else if(!conf&&!start&&(conf=dec(ls.get('conf')||'')))history.replaceState(null,'','#'+ls.get('conf'));
window.SITE={rid,startLink:()=>location.origin+location.pathname+'#'+enc([conf[0],conf[1],'new']),setUid:u=>conf&&ls.set(ukey(conf),u),photos:{},onPhotos:()=>{},link:h=>location.origin+location.pathname+'#'+(h||ls.get('conf')),guest,openMeet,hasHome:guest&&!!dec(ls.get('conf')||''),home:()=>window.SITE.go(ls.get('conf')),guests:[],onGuests:()=>{},name:DEF,onName:()=>{},rulesText:RULES,rulesUrl:()=>`https://console.firebase.google.com/project/${conf?.[0]}/firestore/rules`,comms:()=>list().map(c=>({...c,on:c.h===ls.get('conf')})),go:h=>{const c=dec(h||'');if(!c)return false;if(!c[3])ls.set('conf',h);history.replaceState(null,'','#'+h);location.reload();return true}};
addEventListener('hashchange',()=>{const h=location.hash.slice(1);if(dec(h)||startOf(h))location.reload()});
if(conf){
  const [,fs]=open(conf);
  const col=n=>collection(fs,'groups',conf[2],n),ref=p=>doc(fs,'groups',conf[2],...p.split('/'));
  // ---- events shared by link: each lives in its own group ("room"), so guests never learn the community's key ----
  const ID=/^[a-z0-9]{32}$/,str=(v,n=200)=>typeof v==='string'?v.slice(0,n):'',obj=v=>v&&typeof v==='object'&&!Array.isArray(v)?v:{};
  const marks=w=>Object.fromEntries(Object.entries(obj(w)).filter(([,v])=>typeof v==='number'||typeof v==='boolean'));
  const cleanItems=o=>Object.fromEntries(Object.entries(obj(o)).filter(([,v])=>v&&typeof v==='object').map(([k,v])=>[k,{t:str(v.t,100),n:str(v.n),u:str(v.u,1000),c:str(v.c,40),k:str(v.k,2),p:!!v.p,x:!!v.x,o:+v.o||0,...(v.q===undefined?{}:{q:Math.max(1,+v.q||1)}),w:marks(v.w)}]));
  const cleanMeet=d=>/^\d{4}-\d\d-\d\d$/.test(d?.date)&&/^\d\d:\d\d$/.test(d.a)&&/^\d\d:\d\d$/.test(d.b)?{title:str(d.title,60),type:str(d.type,10),date:d.date,date2:/^\d{4}-\d\d-\d\d$/.test(d.date2)?d.date2:'',a:d.a,b:d.b,place:str(d.place,100),note:str(d.note,300),min:Math.max(1,+d.min||1),by:str(d.by,40),drivers:Array.isArray(d.drivers)?d.drivers.filter(x=>typeof x==='string').slice(0,20):[],draws:+d.draws||0,lodgeOn:!!d.lodgeOn,placeOn:!!d.placeOn,gear:cleanItems(d.gear),stops:cleanItems(d.stops),lodge:cleanItems(d.lodge),spots:cleanItems(d.spots)}:null;
  const cleanR=d=>({meet:str(d.meet,40),m:str(d.m,40),st:['yes','maybe','no'].includes(d.st)?d.st:'maybe',plus:!!d.plus,car:!!d.car,drive:!!d.drive,seats:Math.min(8,Math.max(1,+d.seats||4)),ride:str(d.ride,40),rideb:str(d.rideb,40),leg:['go','back','none'].includes(d.leg)?d.leg:'',own:str(d.own,1),from:str(d.from,60),to:str(d.to,60),cal:str(d.cal,60)});
  const cleanM=d=>({name:str(d.name,24)||'אורח',partner:str(d.partner,24),photo:str(d.photo,40),uid:str(d.uid,40),at:+d.at||0,c:!!d.c});
  const CL={meets:cleanMeet,rsvps:cleanR,members:cleanM},at=(E,...p)=>doc(fs,'groups',E,...p),rows=s=>s.docs.map(d=>({id:d.id,d:d.data()}));
  const row=(id,d)=>({id,exists:true,data:()=>d}),JPG=/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/;
  const rooms=new Map(),base={},out={},cached={};let people=[];
  const emit=n=>{
    if(!out[n]||!base[n])return;let l=base[n];
    if(n==='meets')l=l.map(x=>{const r=rooms.get(x.id);return r?.meet?{id:x.id,d:{...r.meet,room:r.E}}:x});
    else{const m=new Map(l.map(x=>[x.id,x]));for(const r of rooms.values())for(const x of r.rs)m.set(x.id,x);l=[...m.values()]}
    out[n]({docs:l.map(x=>row(x.id,x.d)),metadata:{fromCache:cached[n]}});
  };
  const guests=()=>{const l=new Map();for(const r of rooms.values())for(const p of r.ms)if(!p.d.c&&!people.some(q=>q.id===p.id))l.set(p.id,{...p.d,uid:'',guest:true,id:p.id});window.SITE.guests=[...l.values()];window.SITE.onGuests(window.SITE.guests)};
  const sync=()=>{
    const want=new Map(base.meets.filter(x=>ID.test(x.d.room||'')).map(x=>[x.id,x.d.room]));
    for(const[X,r]of rooms)if(want.get(X)!==r.E){r.off.forEach(f=>f());rooms.delete(X)}
    const map=roomMap();
    for(const[X,E]of want){map[E]=[ls.get('conf'),X];if(rooms.has(X))continue;const r={E,meet:null,rs:[],ms:[],pub:'',off:[]};rooms.set(X,r);const no=()=>{};
      r.off=[onSnapshot(at(E,'meets',X),s=>{r.meet=s.exists()?cleanMeet(s.data()):null;emit('meets')},no),
        onSnapshot(collection(fs,'groups',E,'rsvps'),s=>{r.rs=rows(s).filter(x=>x.d.meet===X&&x.id===X+'_'+x.d.m).map(x=>({id:x.id,d:cleanR(x.d)}));emit('rsvps')},no),
        onSnapshot(collection(fs,'groups',E,'members'),s=>{r.ms=rows(s).map(x=>({id:x.id,d:cleanM(x.d)}));guests();emit('rsvps')},no),
        onSnapshot(collection(fs,'groups',E,'photos'),s=>{for(const x of s.docs){const u=x.data().d;if(!window.SITE.photos[x.id]&&JPG.test(u||''))window.SITE.photos[x.id]=u}window.SITE.onPhotos()},no)];}
    ls.set('rooms',JSON.stringify(map));
  };
  // guests see only the name and picture of members who answered or signed up for something in that event
  const publish=async(r,id)=>{const p=people.find(x=>id?x.id===id:x.d.uid===ls.get(ukey(conf)));if(!p)return;const k=JSON.stringify([p.id,p.d.name,p.d.photo||'']);if(r.pub===k)return;r.pub=k;const u=window.SITE.photos[p.d.photo];if(u)await soon(setDoc(at(r.E,'photos',p.d.photo),{d:u}));await soon(setDoc(at(r.E,'members',p.id),{name:p.d.name,photo:u?p.d.photo:'',c:true}))};
  const roomOf=p=>{const[n,id]=p.split('/');if(guest||!id)return null;for(const[X,r]of rooms)if((n==='meets'&&id===X)||(n==='rsvps'&&id.startsWith(X+'_')))return{r,X,n,id};return null};
  const wipe=async E=>{for(const n of['rsvps','members','photos','meta','meets'])for(const d of(await getDocs(collection(fs,'groups',E,n))).docs)await deleteDoc(d.ref)};
  const go2=(p,f)=>{const z=roomOf(p);return z?soon(f(at(z.r.E,z.n,z.id))).then(()=>publish(z.r)):soon(f(ref(p)))};
  const Q=(n,q)=>({where:(...a)=>Q(n,query(q,where(...a))),onSnapshot:(f,e)=>onSnapshot(q,{includeMetadataChanges:true},s=>{
      const l=rows(s);cached[n]=s.metadata.fromCache;
      if(guest){const c=CL[n];return f({docs:l.map(x=>({id:x.id,d:c?c(x.d):x.d})).filter(x=>x.d).map(x=>row(x.id,x.d)),metadata:{fromCache:cached[n]}})}
      if(n==='members')people=l;
      if(n!=='meets'&&n!=='rsvps')return f({docs:l.map(x=>row(x.id,x.d)),metadata:{fromCache:cached[n]}});
      base[n]=l;out[n]=f;if(n==='meets')sync();emit(n)},e),
    add:async d=>{const id=rid(16);await soon(setDoc(ref(n+'/'+id),d));return{id}}});
  const db={collection:n=>Q(n,col(n)),doc:p=>({set:d=>go2(p,x=>setDoc(x,d)),update:d=>{const f=flat(d);return f.length?go2(p,x=>updateDoc(x,...f)):Promise.resolve()},
    delete:()=>{const z=roomOf(p);if(z?.n==='rsvps')return soon(deleteDoc(at(z.r.E,z.n,z.id)));if(z)wipe(z.r.E).catch(()=>{});return soon(deleteDoc(ref(p)))}})};
  window.SITE.eventLink=async X=>{ // one link per event, made the first time it is shared
    const l=E=>location.origin+location.pathname+'#'+enc([conf[0],conf[1],E,'e']),have=rooms.get(X)?.E;if(have)return l(have);
    const wait=p=>Promise.race([p,new Promise((_,j)=>setTimeout(()=>j({code:'timeout'}),15000))]);
    const x=base.meets?.find(x=>x.id===X);if(!x)throw{code:'gone'};
    const E=rid(32),b=writeBatch(fs),ids=new Set(x.d.drivers||[]),{room,...d}=x.d;
    for(const g of[d.gear,d.stops,d.lodge,d.spots])for(const v of Object.values(obj(g)))for(const[m,c]of Object.entries(obj(v?.w)))if(c)ids.add(m);
    for(const r of base.rsvps||[])if(r.d.meet===X){b.set(at(E,'rsvps',r.id),r.d);ids.add(r.d.m)}
    for(const p of people)if(ids.has(p.id)){const u=window.SITE.photos[p.d.photo];if(u)b.set(at(E,'photos',p.d.photo),{d:u});b.set(at(E,'members',p.id),{name:p.d.name,photo:u?p.d.photo:'',c:true})}
    b.set(at(E,'meets',X),d);await wait(b.commit());
    const won=await wait(runTransaction(fs,async t=>{const s=await t.get(ref('meets/'+X));if(!s.exists())throw{code:'gone'};const r=s.data().room;if(ID.test(r||''))return r;t.update(ref('meets/'+X),{room:E});return E}));
    if(won!==E)wipe(E).catch(()=>{});return l(won)};
  const read=b=>new Promise((r,j)=>{const x=new FileReader();x.onload=()=>r(x.result);x.onerror=j;x.readAsDataURL(b)});
  const me=ls.get('conf');if(guest)window.SITE.name='הוזמנת לאירוע';else{keep(me);window.SITE.name=list().find(c=>c.h===me)?.n||DEF}
  if(!ls.get(ukey(conf)))ls.set(ukey(conf),rid(16));
  if(!guest)onSnapshot(ref('meta/info'),s=>{const n=s.data()?.name;if(typeof n==='string'&&n){keep(me,n);window.SITE.onName(n)}},()=>{});
  const sure=p=>Promise.race([p,new Promise((_,j)=>setTimeout(()=>j({code:'timeout'}),12000))]);
  window.SITE.rename=async n=>{await sure(setDoc(ref('meta/info'),{name:n}));keep(me,n);window.SITE.onName(n)};
  window.SITE.create=async n=>{const k=rid(32);await sure(setDoc(doc(fs,'groups',k,'meta','info'),{name:n}));const h=enc([conf[0],conf[1],k]);keep(h,n);return h};
  onSnapshot(col('photos'),s=>{for(const d of s.docs){const u=d.data().d;if(/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(u||''))window.SITE.photos[d.id]=u}window.SITE.onPhotos()},()=>{});
  window.claude={use:async n=>({db,user:{id:async()=>ls.get(ukey(conf)),can:async()=>true},assets:{upload:async b=>{const id=rid(16);await soon(setDoc(ref('photos/'+id),{d:await read(b)}));return{id}}}})[n]??null};
}else{
  window.claude={use:()=>new Promise(()=>{})};
  document.body.classList.add('setup');if(start)document.body.classList.add('start');
  const $=i=>document.getElementById(i);
  $('newcf').onsubmit=async e=>{e.preventDefault();const n=$('newcn').value.trim(),b=$('newcb');if(!n)return;b.disabled=true;$('newcr').textContent='פותח קהילה…';
    try{const[,fs]=open(start),k=rid(32);await Promise.race([setDoc(doc(fs,'groups',k,'meta','info'),{name:n}),new Promise((_,j)=>setTimeout(()=>j({code:'timeout'}),12000))]);const h=enc([start[0],start[1],k]);keep(h,n);window.SITE.go(h)}
    catch{b.disabled=false;$('newcr').textContent='לא הצלחתי לפתוח קהילה כרגע. בדקו שיש אינטרנט ונסו שוב.'}};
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
