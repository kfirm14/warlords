import http.server,threading,functools,os,re
from playwright.sync_api import sync_playwright
os.makedirs('u',exist_ok=True);new=open('index.html').read();v=open('version.txt').read().strip()
old=new.replace(f"const V='{v}'","const V='000000000000'").replace('<body>','<body><p id=OLD></p>',1);cur=[old];hits=[]
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        p=s.path.split('?')[0];hits.append(p);b=(v if p.endswith('version.txt') else cur[0]).encode()
        if cur[0] is old and p.endswith('version.txt'): b=b'000000000000'
        s.send_response(200);s.send_header('Content-Type','text/html; charset=utf-8');s.send_header('Cache-Control','max-age=600');s.end_headers();s.wfile.write(b)
sv=http.server.ThreadingHTTPServer(('127.0.0.1',8124),H);threading.Thread(target=sv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context();pg=c.new_page();pg.goto('http://127.0.0.1:8124/warlords/',wait_until='domcontentloaded');pg.wait_for_timeout(500);assert pg.locator('#OLD').count()==1
    cur[0]=new;pg.close();pg=c.new_page();pg.goto('http://127.0.0.1:8124/warlords/',wait_until='domcontentloaded');pg.wait_for_timeout(2500);assert pg.locator('#OLD').count()==0
    n=len(hits);pg.wait_for_timeout(1500);assert len(hits)==n;print('ok',hits);b.close()
