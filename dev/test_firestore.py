import base64,threading,http.server,functools
from playwright.sync_api import sync_playwright
src=open('index.html',encoding='utf-8').read();import re
# real Firestore library, no server here: treat its local view as confirmed
n=len(re.findall(r'metadata:\{fromCache:\w+\.metadata\.fromCache\}',src));assert n==1,n
import os;os.makedirs('w',exist_ok=True);open('w/t.html','w').write(re.sub(r'metadata:\{fromCache:\w+\.metadata\.fromCache\}','metadata:{fromCache:false}',src));open('w/index.html','w').write(src)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),functools.partial(H,directory='w'));threading.Thread(target=sv.serve_forever,daemon=True).start()
h=base64.urlsafe_b64encode(b'demo-proj|AIzaSyA000000000000000000000000000000000|'+b'a'*32).decode().rstrip('=')
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':844});pg=c.new_page();E=[];pg.on('pageerror',lambda e:E.append(str(e)))
    pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');pg.click('#imhost');pg.fill('#cfg','x');pg.click('#check');assert 'לא מצאתי' in pg.inner_text('#cres')
    pg.fill('#cfg','const firebaseConfig = {\n apiKey: "AIzaSyA000000000000000000000000000000000",\n authDomain: "d.firebaseapp.com",\n projectId: "demo-proj" };');pg.click('#check');pg.wait_for_function("document.getElementById('cres').textContent.includes('אין תשובה')",timeout=20000)
    assert not pg.is_visible('nav') and not pg.is_visible('#done');pg.screenshot(path='setup.png',full_page=True)
    pg.goto('http://127.0.0.1:8123/t.html#'+h,wait_until='domcontentloaded');pg.wait_for_selector('#joinname',state='visible',timeout=30000)
    pg.fill('#joinname','רון');pg.click('#joinf button');pg.wait_for_selector('#d-mem[open]');pg.click('#d-mem [data-a=close]')
    pg.wait_for_timeout(6500)
    pg.click('nav [data-v=free]');pg.click('#grid .all >> nth=4');pg.wait_for_timeout(300);assert pg.locator('#grid [data-k][aria-pressed=true]').count()==3
    pg.wait_for_timeout(6500);pg.click('#fab');pg.click('#types [data-v=jeep]');[b.click() for b in [pg.locator('#msug button',has_text=x) for x in ('קומפרסור','מכשירי קשר')]];pg.click('#meetf .go');pg.wait_for_selector('.meet',timeout=25000);pg.wait_for_timeout(13000)
    m=pg.locator('.meet');m.locator('[data-a=take]').first.click();pg.wait_for_timeout(300);assert '1 מתוך 2 שובצו' in m.inner_text() and 'קומפרסור' in m.inner_text()
    pg.wait_for_timeout(6500);it=m.locator('.it',has_text='מכשירי קשר');it.locator('[data-a=item]').click();pg.fill('#iq','3');pg.fill('#im','2');pg.fill('#ino','טעונים');pg.click('#itf .go');pg.wait_for_timeout(400);assert '2 מתוך 3' in it.inner_text() and 'טעונים' in it.inner_text();pg.wait_for_timeout(6500)
    pg.wait_for_timeout(6500);m.locator('[data-a=leg][data-k=go]').click();pg.wait_for_timeout(300);assert m.locator('[data-a=own]').count()==2
    pg.wait_for_timeout(6500);pg.click('nav [data-v=crew]');from PIL import Image;Image.new('RGB',(900,600),'teal').save('p.png');pg.set_input_files('#myfile','p.png');pg.wait_for_timeout(7500)
    assert 'data:image/jpeg' in pg.locator('#myface .f').get_attribute('style')
    from urllib.parse import unquote;assert h in unquote(pg.get_attribute('#wainv','href'))
    u1=pg.evaluate("Object.entries(localStorage).filter(([k])=>k.startsWith('uid.')).length");assert u1==1
    pg.click('[data-a=newcom]');pg.fill('#cname','X');pg.click('#comf .go');pg.wait_for_function("document.getElementById('comres').textContent.includes('אין חיבור')",timeout=20000);pg.click('#comf [data-a=close]')
    h2=base64.urlsafe_b64encode(b'demo-proj|AIzaSyA000000000000000000000000000000000|'+b'b'*32).decode().rstrip('=')
    pg.fill('#cjoin','x') if pg.is_visible('#cjoin') else None
    with pg.expect_navigation(wait_until='domcontentloaded'): pg.evaluate("h=>{location.hash=h}",h2)
    pg.wait_for_selector('#joinname',state='visible',timeout=30000);assert 'רון' not in pg.inner_text('main')
    ls=pg.evaluate("[Object.keys(localStorage).filter(k=>k.startsWith('uid.')).length,JSON.parse(localStorage.comms).length]");assert ls==[2,2],ls
    print('ok',E);b.close()
