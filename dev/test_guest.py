# event links: a guest signs up for one event and never touches the community. Two separate browsers, one simulated database.
import base64,json,re,subprocess,threading,http.server,functools,os
from urllib.parse import unquote
from playwright.sync_api import sync_playwright
os.makedirs('w',exist_ok=True)
subprocess.run(['npx','esbuild','adapter.js','--bundle','--format=iife','--charset=utf8','--outfile=w/g.js','--log-level=error','--alias:firebase/firestore=./fake/firestore.js','--alias:firebase/app=./fake/app.js'],check=True)
open('w/g.html','w',encoding='utf-8').write(open('src.html',encoding='utf-8').read().replace('<!--ADAPTER-->','<script>'+open('w/g.js',encoding='utf-8').read().replace('</script','<\\/script')+'</script>'))
DB={};LOG=[]
def fs(src,a):
    op,p,*r=json.loads(a);seg=p.split('/');LOG.append((src['context'],op,p))
    if seg[0]!='groups' or not re.fullmatch('[a-z0-9]{32}',seg[1]) or len(seg)!=(3 if op=='list' else 4): return json.dumps({'err':'permission-denied'})
    if op=='list': return json.dumps({'ok':[[k.split('/')[3],v] for k,v in sorted(DB.items()) if k.startswith(p+'/')]})
    if op=='get': return json.dumps({'ok':DB.get(p)})
    if op=='set': DB[p]=r[0]
    if op=='del': DB.pop(p,None)
    if op=='upd':
        if p not in DB: return json.dumps({'err':'not-found'})
        d=json.loads(json.dumps(DB[p]))
        for path,v in r[0]:
            o=d
            for k in path[:-1]: o=o.setdefault(k,{}) if isinstance(o.get(k,{}),dict) else o
            o[path[-1]]=v
        DB[p]=d
    return json.dumps({'ok':None})
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8125),functools.partial(H,directory='w'));threading.Thread(target=sv.serve_forever,daemon=True).start()
C='c'*32;enc=lambda *a:base64.urlsafe_b64encode('|'.join(a).encode()).decode().rstrip('=');K='AIzaSyA000000000000000000000000000000000'
base='http://127.0.0.1:8125/g.html#';com=base+enc('demo-proj',K,C)
with sync_playwright() as p:
    b=p.chromium.launch();E=[]
    def person():
        c=b.new_context(viewport={'width':390,'height':844},timezone_id='Asia/Jerusalem');c.expose_binding('__fs',fs);c.set_default_timeout(8000);g=c.new_page();g.on('pageerror',lambda e:E.append(str(e)));return c,g
    c1,A=person();c2,G=person();w=lambda n=450:A.wait_for_timeout(n)
    def join(P,n):
        P.wait_for_selector('#joinname',state='visible');P.fill('#joinname',n);P.click('#joinf button');P.wait_for_selector('#d-mem[open]');P.click('#d-mem [data-a=close]')
    A.goto(com,wait_until='domcontentloaded');join(A,'כפיר');w();A.click('#tiles [data-v=meet]')
    DB[f'groups/{C}/members/m2']={'name':'סודי','uid':'zz','at':9};DB[f'groups/{C}/members/m3']={'name':'דני','uid':'yy','at':10,'partner':'פרטי'}
    A.click('#fab');A.click('#types [data-v=putzi]');A.fill('#md','2027-02-04');A.click('#msug button >> nth=0');A.click('#meetf .go');w()
    X=[k for k in DB if '/meets/' in k][0].split('/')[3];DB[f'groups/{C}/rsvps/{X}_m3']={'meet':X,'m':'m3','st':'yes','plus':True,'drive':True,'seats':4}
    A.click('#fab');A.click('#types [data-v=bbq]');A.fill('#mt','אירוע אחר');A.fill('#md','2027-03-04');A.click('#meetf .go');w()
    M=A.locator(f'.meet[data-m="{X}"]');M.locator('[data-a=share]').click();A.wait_for_selector('#shwa',state='visible');h=unquote(A.get_attribute('#shwa','href'));link=re.search(r'http://127\S+',h)[0]
    assert C not in base64.urlsafe_b64decode(link.split('#')[1]+'==').decode() and link!=com;A.screenshot(path='sh.png');A.click('#d-share [data-a=close]')
    R=DB[f'groups/{C}/meets/{X}']['room'];n1=len(LOG)
    # guest
    G.goto(link,wait_until='domcontentloaded');G.wait_for_selector('#joinname',state='visible');t=G.inner_text('body');assert 'פוצי' in G.inner_text('#join') and 'דני' not in t and 'אירוע אחר' not in t;G.screenshot(path='g1.png');join(G,'אורח1');w()
    t=G.inner_text('body');assert 'סודי' not in t and 'פרטי' not in t and 'אירוע אחר' not in t and 'דני' in t and not G.is_visible('nav') and not G.is_visible('#fab') and G.locator('[data-a=editmeet],[data-a=delmeet],[data-a=share],[data-a=car]').count()==0,t
    G.click('.meet [data-a=rsvp][data-k=yes]');w();G.click('.meet [data-a=ride]');w();G.click('.meet [data-a=take]');w();G.evaluate('scrollTo(0,0)');G.screenshot(path='g2.png',full_page=True)
    bad=[x for x in LOG if x[0] is c2 and C in x[2]];assert not bad,bad
    # community sees the guest in the event only
    t=M.inner_text();assert 'אורחים מהקישור: אורח1' in t and 'נוסעים: אורח1' in t.replace('נוסעים: ','נוסעים: ') and '1 מתוך 1 שובצו' in t,t
    A.click('nav [data-v=crew]');assert 'אורח1' not in A.inner_text('#crew');A.click('nav [data-v=free]');assert 'אורח1' not in A.inner_text('#days') and '3 חברים מגיעים' in A.inner_text('#soon');A.click('nav [data-v=meet]')
    assert not any('אורח1' in json.dumps(v,ensure_ascii=False) for k,v in DB.items() if C in k)
    # both directions stay live, same link is reused
    M.locator('[data-a=editmeet]').click();A.fill('#mp','חוף');A.click('#meetf .go');w();assert 'חוף' in G.inner_text('body')
    M.locator('[data-a=rsvp][data-k=maybe]').click();w();assert 'אולי' in G.inner_text('.meet')
    M.locator('[data-a=share]').click();A.wait_for_selector('#shwa',state='visible');assert link in unquote(A.get_attribute('#shwa','href'));A.click('#d-share [data-a=close]')
    # broken data from a guest cannot break the community
    DB[f'groups/{R}/rsvps/{X}_evil']={'meet':X,'m':'evil','st':5,'seats':'x'};DB[f'groups/{R}/rsvps/zz']={'meet':'other','m':'q','st':'yes'};DB[f'groups/{R}/members/evil']={'name':{'a':1}};DB[f'groups/{R}/meets/{X}']['gear']=[None,{'t':3}];w();assert A.locator('.meet').count()==2 and 'פוצי' in A.inner_text('#meets')
    DB[f'groups/{R}/meets/{X}']['date']=7;w();assert A.locator('.meet').count()==2;DB[f'groups/{R}/meets/{X}'].update(date='2027-02-04',gear={});w()
    # a community member who opens the event link lands in the community, on the event
    A.goto('about:blank');A.goto(link,wait_until='domcontentloaded');A.wait_for_selector(f'.meet[data-m="{X}"] .mt');assert A.is_visible('nav') and A.url==com
    # reload keeps the guest signed up; deleting the event closes it
    G.reload(wait_until='domcontentloaded');G.wait_for_selector('.meet .mt');assert not G.is_visible('#join')
    D=A.locator(f'.meet[data-m="{X}"] [data-a=delmeet]');D.click();D.click();w(900);assert not any(R in k for k in DB) and f'groups/{C}/meets/{X}' not in DB and 'כבר לא קיים' in G.inner_text('body'),[k for k in DB if R in k]
    # a start link opens a separate community and carries no community id
    c3,N=person();sl=A.evaluate('SITE.startLink()');assert C not in base64.urlsafe_b64decode(sl.split('#')[1]+'==').decode()
    N.goto(sl,wait_until='domcontentloaded');assert not N.is_visible('#setup') and not N.is_visible('nav');N.screenshot(path='st.png');N.fill('#newcn','חבורה אחרת');N.click('#newcb');N.wait_for_selector('#joinname',state='visible');assert N.inner_text('#appname')=='חבורה אחרת' and 'כפיר' not in N.inner_text('body');join(N,'נועה');w();assert not [x for x in LOG if x[0] is c3 and C in x[2]]
    A.goto(sl,wait_until='domcontentloaded');A.wait_for_selector('#newcn',state='visible')
    print('ok',E);b.close()
