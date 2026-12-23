# full UI walkthrough with a simulated database
import datetime
from urllib.parse import unquote as U
from playwright.sync_api import sync_playwright
src=open('src.html',encoding='utf-8').read()
mock=r'''
(()=>{const st={},subs=[];const fire=()=>subs.forEach(f=>f());
const snap=(c,w)=>({docs:Object.keys(st).filter(k=>k.split('/')[0]===c).filter(k=>!w||st[k][w[0]]>=w[2]).map(k=>({id:k.split('/')[1],data:()=>st[k]})),metadata:{fromCache:false}});
const col=(c,w)=>({where:(...a)=>col(c,a),onSnapshot(n){const f=()=>n(snap(c,w));subs.push(f);setTimeout(f,5)},add:async d=>{const id='x'+Math.random().toString(36).slice(2);st[c+'/'+id]=d;fire();return{id}}});
window.ST=st;window.FIRE=fire;
const db={collection:c=>col(c),doc:p=>({set:async d=>{st[p]=d;fire()},update:async d=>{if(!st[p])throw{code:'invalid_argument'};const mg=(a,b)=>{const o={...a};for(const k in b)o[k]=b[k]&&typeof b[k]=='object'&&!Array.isArray(b[k])?mg(o[k]||{},b[k]):b[k];return o};st[p]=mg(st[p],d);fire()},delete:async()=>{delete st[p];fire()}})};
window.claude={use:async n=>({db,user:{id:async()=>'u1',can:async()=>true},assets:{upload:async()=>({id:'ph1'})}})[n]}})()'''
mock+="""
window.SITE={startLink:()=>'https://x.test/#start',guest:false,guests:[],openMeet:'',onGuests(){},eventLink:async()=>'https://x.test/#ev',photos:{ph1:'data:image/jpeg;base64,AA=='},rid:()=>'r',setUid(){},onPhotos(){},link:h=>'https://x.test/#'+(h||'cur'),name:'אדוני המלחמות',onName(){},rulesText:'RULES',rulesUrl:()=>'https://console.firebase.google.com/x',list:[{h:'cur',n:'אדוני המלחמות',on:true}],comms(){return this.list},go(h){window.WENT=h;return !!h},
 rename:async n=>{SITE.onName(n)},create:async n=>{if(!window.RULESOK)throw{code:'permission-denied'};SITE.list.push({h:'new',n});return 'new'}};"""
import os;os.makedirs('w',exist_ok=True)
open('w/m.html','w',encoding='utf-8').write(src.replace('<!--ADAPTER-->',''))
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Jerusalem');pg=c.new_page();E=[];pg.on('pageerror',lambda e:E.append(str(e)));pg.set_default_timeout(6000)
    c.route('**/*',lambda ro:ro.continue_() if ro.request.url.startswith('file:') else ro.abort())
    pg.add_init_script(mock);pg.goto('file://'+os.path.abspath('w/m.html'),wait_until='domcontentloaded');w=lambda n=70:pg.wait_for_timeout(n)
    pg.fill('#joinname','רון');pg.click('#joinf button');pg.wait_for_selector('#d-mem[open]');pg.click('#d-mem [data-a=close]')
    pg.evaluate("()=>{for(let i=0;i<6;i++)ST['members/m'+i]={name:'חבר'+i,uid:'z'+i,at:i};FIRE()}");w()
    assert pg.locator('#tiles button').count()==4 and not pg.is_visible('#fab') and '7 חברים' in pg.inner_text('#tiles') and 'עוד לא סימנת' in pg.inner_text('#tiles');pg.screenshot(path='hm.png');pg.click('#tiles [data-v=meet]');assert pg.is_visible('#fab') and not pg.is_visible('#tiles');pg.click('#homeb');assert pg.is_visible('#tiles');pg.click('#tiles [data-v=free]');assert pg.is_visible('#grid')
    # create: no gear by default, suggestions opt-in, maps link from the form
    pg.click('#fab');pg.click('#types [data-v=jeep]');assert 'מטען' not in pg.inner_text('#msug') and 'ארנק' not in pg.inner_text('#msug')
    pg.fill('#md','2027-01-15');pg.locator('#md').dispatch_event('change');pg.fill('#mp','ערבה');pg.click('#msug button >> nth=1');pg.fill('#mr','https://evil.test/maps');pg.click('#meetf .go');w();assert pg.is_visible('#d-meet') and pg.is_visible('#toast');pg.screenshot(path='f.png')
    pg.fill('#mr','עין יהב https://www.google.com/maps/place/Ein+Yahav/@30.6,35.2,14z');pg.click('#meetf .go');w(150)
    J=pg.locator('.meet',has_text="טיול ג'יפים");tx=J.inner_text();assert '0 מתוך 1 שובצו' in tx and 'עין יהב' in tx,tx
    J.locator('[data-a=add][data-k=gear]').click();n=pg.locator('#asug button').count();pg.click('#asug button >> nth=0');w();assert pg.locator('#asug button').count()==n-1;pg.click('#d-add [data-a=close]')
    for nm,u in (('מצפה רמון',''),('','https://maps.app.goo.gl/abc'),('','https://www.google.com/maps/dir/A/B')):
        J.locator('[data-a=add][data-k=stops]').click();pg.fill('#at',nm);pg.fill('#au',u);pg.click('#addf .go');w()
    tx=J.inner_text();assert 'מסלול: מסלול בגוגל מפות' in tx and 'מפה ומסלול: 4' in tx,tx
    h=U(J.locator('a',has_text='לנווט').get_attribute('href'));assert 'origin=30.6,35.2' in h and 'waypoints=מצפה רמון' in h,h
    # duplicates
    def new(t,ti,d,a,z): pg.click('#fab');pg.click(f'#types [data-v={t}]');pg.fill('#mt',ti);pg.fill('#md',d);pg.fill('#ma',a);pg.fill('#mb',z);pg.click('#meetf .go');w(120)
    new('putzi','פוצי','2027-02-04','19:00','21:00');assert not pg.is_visible('#d-meet')
    new('bbq','פוצי!','2027-02-04','09:00','11:00');assert pg.is_visible('#mdup');pg.fill('#mt','על האש');pg.fill('#ma','19:30');pg.click('#meetf .go');w();assert pg.is_visible('#mdup')
    pg.fill('#ma','12:00');pg.fill('#mb','14:00');pg.click('#meetf .go');w(120);assert not pg.is_visible('#d-meet')
    pg.click('#fab');pg.click('#types [data-v=putzi]');pg.fill('#md','2027-02-04');pg.click('#meetf .go');w();pg.click('[data-a=seedup]');w();assert pg.is_visible('#d-join') and 'פוצי' in pg.inner_text('#joinbox');pg.click('#joinbox [data-a=close]')
    n0=pg.evaluate("Object.keys(ST).filter(k=>k.startsWith('meets/')).length");assert n0==3,n0
    # home: quick sign-up, neither way, calendar prompt
    pg.click('nav [data-v=free]');assert pg.locator('.sn').count()==3;B=pg.locator('.sn',has_text='על האש');B.locator('button').click();pg.screenshot(path='j.png')
    pg.click('#joinbox [data-k=none]');pg.fill('#rfrom','תל אביב');pg.fill('#rto','<חיפה>');pg.click('#routef .go');w();assert 'נוסעים מתל אביב, חוזרים ל<חיפה>' in pg.inner_text('#joinbox')
    pg.click('#joinbox [data-a=close]')
    pg.evaluate("()=>{const id=Object.keys(ST).find(k=>k.startsWith('meets/')&&ST[k].title==='על האש').slice(6);for(let i=0;i<3;i++)ST['rsvps/'+id+'_m'+i]={meet:id,m:'m'+i,st:'yes',car:true};FIRE()}");w()
    assert pg.is_visible('#d-cal') and 'יוצא לפועל' in pg.inner_text('#calbox');h=U(pg.get_attribute('#calbox a','href'));assert 'dates=20270204T120000/20270204T140000' in h and 'text=על האש' in h,h;pg.screenshot(path='c.png')
    with c.expect_page(): pg.click('#calbox a')
    w(150);assert not pg.is_visible('#d-cal');pg.evaluate('FIRE()');w();assert not pg.is_visible('#d-cal') and 'יוצא לפועל' in B.inner_text()
    pg.evaluate('scrollTo(0,560)');pg.screenshot(path='h.png')
    pg.click('nav [data-v=meet]');K=pg.locator('.meet',has_text='על האש');tx=K.inner_text();assert 'מגיעים עצמאית: רון (מתל אביב, חוזר/ת ל<חיפה>)' in tx and 'נוסף ליומן' in tx,tx
    K.locator('[data-a=car]').click();assert pg.locator('#cands button').count()==3;pg.click('[data-a=draw]');pg.wait_for_selector('#spin h3',timeout=15000);pg.click('#d-car [data-a=close]')
    assert 'את הרכב' in K.locator('.car').inner_text();U1=K.locator('[data-a=undraw]');U1.click();w();assert 'את הרכב' in K.locator('.car').inner_text();U1.click();w();tx=K.locator('.car').inner_text();assert 'מוציא' not in tx and 'הגרלת רכב' in tx and K.locator('[data-a=undraw]').count()==0,tx
    K.locator('.mt').click();w();assert K.locator('.mh').count()==1 and 'רשימת ציוד' not in K.inner_text() and '4 חברים מגיעים, יוצא לפועל' in K.inner_text() and 'אני בפנים' in K.inner_text()
    for q in pg.locator('.mt').all()[::-1]: q.click();w()
    pg.evaluate('scrollTo(0,0)');pg.screenshot(path='mini.png')
    pg.click('nav [data-v=free]');B.locator('button').click();pg.click('[data-a=full]');w();assert K.locator('.mt').count()==1 and pg.locator('.mh').count()==2
    K.locator('[data-a=leg][data-k=""]').click();w();assert 'עצמאית' not in K.inner_text()
    K.locator('[data-a=editmeet]').click();pg.fill('#mn','הערה');pg.click('#meetf .go');w();assert 'הערה' in K.inner_text()
    # untouched automatic lists of old events disappear, touched ones stay
    pg.evaluate("()=>{const id=Object.keys(ST).find(k=>k.startsWith('meets/')&&ST[k].title==='על האש');ST[id].gear={a:{t:'אוטומטי',o:3,w:{},p:false},b:{t:'נלקח',o:4,w:{m1:true},p:false}};FIRE()}");w();tx=K.inner_text();assert 'אוטומטי' not in tx and 'נלקח' in tx
    # communities
    pg.click('nav [data-v=crew]');pg.click('[data-a=newcom]');pg.fill('#cname','עבודה');pg.click('#comf .go');w();assert pg.is_visible('#comrules') and not pg.is_visible('#comdone');pg.screenshot(path='r.png')
    pg.evaluate('window.RULESOK=1');pg.click('#comf .go');w();assert pg.is_visible('#comdone') and '#new' in U(pg.get_attribute('#comwa','href')) and '"עבודה"' in U(pg.get_attribute('#comwa','href'));pg.click('[data-a=gocom]');assert pg.evaluate('WENT')=='new'
    pg.fill('#cjoin','https://x.test/#zzz');pg.click('#comj button');assert pg.evaluate('WENT')=='zzz';pg.click('#comf [data-a=close]')
    assert 'לעבור אל עבודה' in pg.inner_text('#coml');pg.click('[data-a=rencom]');pg.fill('#cname','החבורה');pg.click('#comf .go');w();assert pg.inner_text('#appname')=='החבורה';pg.evaluate('scrollTo(0,0)');pg.screenshot(path='k.png')
    # date vote
    pg.click('#fab');pg.click('#types [data-v=pub]');pg.fill('#mt','בירה');pg.check('#mpoll');assert pg.is_visible('#mpbox')
    for d in ('2027-05-04','2027-05-05'): pg.fill('#md',d);pg.fill('#ma','20:00');pg.fill('#mb','23:00');pg.click('[data-a=addopt]')
    pg.click('[data-a=addopt]');assert pg.locator('#mopts .sh').count()==2;pg.screenshot(path='v0.png');pg.click('#meetf .go');w(150)
    P=pg.locator('[data-p]');assert P.locator('.op').count()==2;P.locator('[data-a=vote]').nth(1).click();w();assert P.locator('.op.lead').count()==1 and '1 קולות' in P.inner_text()
    pg.evaluate("()=>{const k=Object.keys(ST).find(k=>k.startsWith('polls/')),i=Object.keys(ST[k].opts).find(i=>ST[k].opts[i].date==='2027-05-05');ST[k].opts[i].w.m2=true;ST[k].none={m3:true};FIRE()}");w()
    P.locator('[data-a=novote]').click();w();assert '1 קולות' in P.inner_text() and P.locator('[data-a=vote][aria-pressed=true]').count()==0;P.locator('[data-a=vote]').nth(1).click();w();assert '2 קולות' in P.inner_text() and P.locator('[data-a=novote]').get_attribute('aria-pressed')=='false'
    pg.evaluate('scrollTo(0,0)');pg.screenshot(path='v1.png');pg.click('nav [data-v=free]');assert 'הצבעה על תאריך, 3 מתוך' in pg.inner_text('#soon')
    pg.click('[data-a=gopoll]');X=P.locator('[data-a=pick]').nth(1);X.click();X.click();w(250);assert pg.locator('[data-p]').count()==0;BR=pg.locator('.meet',has_text='בירה');tx=BR.inner_text();assert '2 מגיעים' in tx and '5.5' in tx,tx
    # lodging vote, inside a date vote and after it closes
    pg.click('#fab');pg.click('#types [data-v=vac]');pg.fill('#mt','צימר בצפון');pg.check('#mpoll')
    for d in ('2027-06-03','2027-06-10'): pg.fill('#md',d);pg.locator('#md').dispatch_event('change');pg.fill('#m2',d[:-2]+str(int(d[-2:])+2).zfill(2));pg.click('[data-a=addopt]')
    pg.click('#meetf .go');w(150)
    for nm in ('צימר א','צימר ב'): P.locator('[data-a=add][data-k=lodge]').click();pg.fill('#at',nm);pg.fill('#au','https://example.com/z');pg.fill('#ac','900');pg.click('#addf .go');w(90)
    P.locator('[data-a=take][data-k=lodge]').nth(1).click();w();tx=P.inner_text();assert 'הצבעה על לינה: 2 הצעות' in tx and '1 קולות, מוביל' in tx and '0 קולות' in tx,tx
    P.locator('details.sec').scroll_into_view_if_needed();pg.screenshot(path='l1.png')
    P.locator('[data-a=vote]').first.click();w();X=P.locator('[data-a=pick]').first;X.click();X.click();w(250);Z=pg.locator('.meet',has_text='צימר בצפון');tx=Z.inner_text();assert '1 קולות, מוביל' in tx and 'צימר ב' in tx,tx
    Z.locator('[data-a=take][data-k=lodge]').first.click();w();assert Z.inner_text().count('מוביל')==2;Z.locator('[data-a=rem][data-k=lodge]').first.click();Z.locator('[data-a=rem][data-k=lodge]').first.click();w();assert 'לינה: 1 הצעות' in Z.inner_text() and Z.locator('[data-a=take][data-k=lodge]').count()==1
    # votes on an existing event: lodging for any type, and a date vote that moves the event
    H=pg.locator('.meet[data-m]',has_text='בירה');H.locator('.mh').click() if H.locator('.mh').count() else None;assert 'לינה' not in H.inner_text()
    H.locator('[data-a=editmeet]').click();pg.check('#mlodge');pg.click('#meetf .go');w(120);assert 'הצבעה על לינה: 0 הצעות' in H.inner_text()
    eid=H.get_attribute('data-m');pg.evaluate("id=>{ST['rsvps/'+id+'_m4']={meet:id,m:'m4',st:'yes',drive:true,seats:2};FIRE()}",eid);w()
    H.locator('[data-a=revote]').click();assert pg.is_visible('#mpbox') and pg.locator('#mopts .sh').count()==1;pg.screenshot(path='e1.png')
    pg.fill('#md','2027-05-20');pg.click('[data-a=addopt]');pg.fill('#mt','בירה גדולה');pg.click('#meetf .go');w(150);H=pg.locator(f'.meet[data-m="{eid}"]')
    assert '5.5' in H.inner_text() and 'יש הצבעה על תאריך חדש' in H.inner_text() and 'בירה גדולה' in H.inner_text() and H.locator('[data-a=revote]').count()==0 and 'לינה' not in P.inner_text()
    H.locator('[data-a=editmeet]').click();assert not pg.is_visible('#mpw');pg.click('#meetf [data-a=close]')
    P.locator('[data-a=vote]').nth(1).click();w();X=P.locator('[data-a=pick]').nth(1);X.click();X.click();w(300)
    R=pg.evaluate("id=>Object.fromEntries(Object.values(ST).filter(v=>v.meet===id&&v.m).map(v=>[v.m,v]))",eid);assert pg.locator('[data-p]').count()==0 and '20.5' in H.inner_text() and R['m4']['st']=='maybe' and R['m4']['seats']==2 and [v['st'] for k,v in R.items() if k.startswith('x')]==['yes'],R
    H.locator('[data-a=revote]').click();pg.fill('#md','2027-05-27');pg.click('[data-a=addopt]');pg.click('#meetf .go');w(120);D=H.locator('[data-a=delmeet]');D.click();D.click();w(200);assert pg.locator('[data-p]').count()==0 and H.count()==0
    # place vote for one evening: new event, then reopened while editing
    pg.click('#fab');pg.click('#types [data-v=pub]');pg.fill('#mt','ארוחת ערב');pg.fill('#md','2027-07-07');pg.fill('#mp','ישן');pg.check('#mspot');assert not pg.is_visible('#mp') and pg.locator('#mspots .sh').count()==1;pg.click('[data-a=delspot]')
    pg.fill('#msp','מסעדה א');pg.click('[data-a=addspot]');pg.fill('#msp','מסעדה א');pg.click('[data-a=addspot]');assert pg.locator('#mspots .sh').count()==1;pg.screenshot(path='p1.png')
    pg.fill('#msp','https://www.google.com/maps/place/Vitrina/@32.07,34.77,17z');pg.click('#meetf .go');w(150)
    H=pg.locator('.meet[data-m]',has_text='ארוחת ערב');tx=H.inner_text();assert 'המקום בהצבעה' in tx and 'הצבעה על מקום: 2 הצעות' in tx and 'Vitrina' in tx and 'ישן' not in tx,tx
    H.locator('[data-a=add][data-k=spots]').click();pg.fill('#at','<b>ג');pg.fill('#au','http://x');pg.click('#addf .go');w();assert pg.is_visible('#d-add');pg.fill('#au','https://example.com');pg.click('#addf .go');w();assert '3 הצעות' in H.inner_text() and '<b>ג' in H.inner_text()
    pg.click('nav [data-v=free]');W=pg.locator('.sn',has_text='ארוחת ערב');assert 'יש הצבעה על מקום' in W.inner_text();W.locator('button').click();pg.locator('#joinbox [data-a=take][data-k=spots]').nth(1).click();w();assert '1 קולות, מוביל' in pg.inner_text('#joinbox');pg.screenshot(path='p2.png');pg.click('#joinbox [data-a=close]')
    pg.click('nav [data-v=meet]');X=H.locator('[data-a=pickspot]').nth(1);X.click();X.click();w(150);tx=H.inner_text();assert 'הצבעה על מקום:' not in tx and 'המקום בהצבעה' not in tx and tx.count('Vitrina')==2,tx
    H.locator('[data-a=editmeet]').click();assert pg.input_value('#mp')=='Vitrina' and not pg.is_checked('#mspot');pg.check('#mspot');assert pg.locator('#mspots .sh').count()==3;pg.locator('[data-a=delspot]').nth(2).click();pg.fill('#msp','מסעדה ד');pg.click('#meetf .go');w(150);tx=H.inner_text();assert '3 הצעות' in tx and 'מסעדה ד' in tx and '<b>ג' not in tx and '1 קולות' in tx,tx
    # together with a date vote
    pg.click('#fab');pg.click('#types [data-v=pub]');pg.fill('#mt','סושי');pg.check('#mpoll');pg.check('#mspot');pg.fill('#msp','סושי א')
    for d in ('2027-08-08','2027-08-09'): pg.fill('#md',d);pg.click('[data-a=addopt]')
    pg.click('#meetf .go');w(150);P.locator('[data-a=take][data-k=spots]').click();w();assert P.locator('[data-a=pickspot]').count()==0;P.locator('[data-a=vote]').first.click();w();X=P.locator('[data-a=pick]').first;X.click();X.click();w(250);tx=pg.locator('.meet[data-m]',has_text='סושי').inner_text();assert 'הצבעה על מקום: 1 הצעות' in tx and '1 קולות, מוביל' in tx,tx
    # duplicate keeps gear without the claims
    KK=pg.locator('.meet',has_text='על האש');KK.locator('.mh').click() if KK.locator('.mh').count() else None;KK.locator('[data-a=again]').click();assert pg.input_value('#md')=='2027-02-11' and pg.input_value('#mt')=='על האש';pg.click('#meetf .go');w(150)
    g=pg.evaluate("()=>Object.values(ST).filter(v=>v.title==='על האש'&&v.date==='2027-02-11')[0].gear");assert [v['t'] for v in g.values()]==['נלקח'] and all(not v['w'] for v in g.values()),g
    # shifts reminder and who is free now
    pg.click('nav [data-v=free]');assert 'חסרות משמרות' in pg.inner_text('#late')
    pg.evaluate("""()=>{const t=Math.floor((Date.now()+2*36e5)/864e5),s=n=>new Date(n*864e5).toISOString().slice(0,10);for(const k of[t-(t+4)%7,t-(t+4)%7+7,t-(t+4)%7-7]){ST['weeks/m0_'+s(k)]={m:'m0',week:s(k),shifts:[]};ST['weeks/m1_'+s(k)]={m:'m1',week:s(k),shifts:[0,1,2,3,4,5,6].flatMap(i=>[['07:00','15:00'],['15:00','23:00'],['23:00','07:00']].map(h=>({d:s(k+i),s:h[0],e:h[1]})))}}FIRE()}""");w()
    pg.click('[data-a=nowfree]');tx=pg.inner_text('#nowbox');assert '1 פנויים עכשיו' in tx and 'במשמרת עד' in tx,tx;pg.screenshot(path='n.png');pg.click('[data-a=spont]');pg.click('#types [data-v=home]');assert pg.input_value('#ma')[-2:] in ('00','30');pg.click('#meetf [data-a=close]')
    # statistics
    pg.click('nav [data-v=stats]');assert 'עוד אין מה לספור' in pg.inner_text('#stats')
    pg.evaluate("""()=>{const s=n=>new Date(Date.now()-n*864e5).toISOString().slice(0,10);[[3,'putzi',['m0','m1','m2'],['m0']],[6,'bbq',['m0','m1'],['m1']],[9,'pub',['m0','m4','m5'],['m0']],[400,'pub',['m3'],[]]].forEach(([n,t,y,d],i)=>{ST['meets/p'+i]={title:'עבר'+i,type:t,date:s(n),a:'19:00',b:'22:00',by:'m2',drivers:d,draws:1,gear:{a:{t:'כדור',q:2,o:999,w:{m1:3}}}};y.forEach(m=>ST['rsvps/p'+i+'_'+m]={meet:'p'+i,m,st:'yes'});ST['rsvps/p'+i+'_m3']=ST['rsvps/p'+i+'_m3']||{meet:'p'+i,m:'m3',st:'maybe'}});FIRE()}""");w()
    tx=pg.inner_text('#stats');n=lambda t:pg.locator('.aw',has_text=t).inner_text()
    assert pg.locator('.br').first.inner_text().split()[-1]=='3' and 'חבר0' in pg.locator('.br').first.inner_text();assert 'חבר0' in n('ההגה הלאומי') and 'חבר1' in n('כתף של ברזל') and '12' in n('כתף של ברזל') and 'חבר2' in n('מנוע החבורה') and 'חבר3' in n('אולי, נראה') and 'חבר0 וחבר1' in n('הצמד'),tx
    assert pg.locator('#crew,.br .f').first and pg.locator('.br .cr').count()==1 and pg.locator('.br .wh').count()==1
    pg.evaluate('scrollTo(0,0)');pg.screenshot(path='s1.png',full_page=True);pg.click('[data-a=stp][data-v=year]');assert '3' in pg.inner_text('#sumw')
    pg.click('nav [data-v=crew]');pg.click('[data-a=starter]');assert '#start' in U(pg.get_attribute('#stwa','href'));pg.click('#d-start [data-a=close]')
    pg.click('#homeb');w();pg.evaluate('scrollTo(0,0)');pg.screenshot(path='hm2.png');pg.set_viewport_size({'width':1200,'height':800});pg.screenshot(path='hm3.png');pg.set_viewport_size({'width':360,'height':640});assert pg.evaluate('document.documentElement.scrollWidth')<=360;pg.set_viewport_size({'width':390,'height':844})
    print('ok',pg.evaluate('document.documentElement.scrollWidth'),E);b.close()
