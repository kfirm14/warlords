import subprocess
subprocess.run(['npx','esbuild','adapter.js','--bundle','--format=iife','--minify','--charset=utf8','--outfile=a.min.js','--log-level=error'],check=True)
s=open('src.html',encoding='utf-8').read();assert s.count('<!--ADAPTER-->')==1
s=s.replace('<!--ADAPTER-->','<script>'+open('a.min.js',encoding='utf-8').read().replace('</script','<\\/script')+'</script>')
import hashlib
v=hashlib.sha256(s.encode()).hexdigest()[:12]
s=s.replace('</body>','''<script>
// pick up a new version by itself: compare with version.txt, refresh the saved copy, reload once
{const V='%s';let busy=false;const check=async()=>{if(busy||document.hidden||document.querySelector('dialog[open]'))return;busy=true;try{const r=await fetch('version.txt?'+Date.now(),{cache:'no-store'}),n=r.ok?(await r.text()).trim():V;if(/^[0-9a-f]{12}$/.test(n)&&n!==V&&sessionStorage.getItem('upd')!==n){sessionStorage.setItem('upd',n);await fetch(location.pathname+location.search,{cache:'reload'});if(!document.querySelector('dialog[open]'))location.reload()}}catch{}busy=false};
check();document.addEventListener('visibilitychange',check);setInterval(check,300000)}
</script>
</body>'''%v);open('version.txt','w').write(v)
open('index.html','w',encoding='utf-8').write(s);print(len(s)//1024,'KB')
