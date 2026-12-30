from playwright.sync_api import sync_playwright
import pathlib,mimetypes
p=pathlib.Path("Mobile/assets")
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True)
 c=b.new_context(viewport={'width':360,'height':740},has_touch=True)
 def serve(r):
  name=r.request.url.split('/')[-1]
  if name=='test':return r.fulfill(body='<html></html>',content_type='text/html')
  if (p/name).is_file():return r.fulfill(path=p/name,content_type={'.wasm':'application/wasm','.js':'text/javascript','.html':'text/html'}.get(pathlib.Path(name).suffix,'application/octet-stream'))
  print("missing",name);r.abort()
 c.route("**/*",serve)
 a=c.new_page()
 recent=[]
 def record(m):
  if m.text.startswith("ADD "):recent.append(m.text)
  else: print(m.text[:2100],flush=True)
 a.on("console",record)
 a.on("pageerror",lambda e:print(e))
 a.goto('https://game.test/test')
 a.evaluate('''()=>{window.w=new Worker("worker.js",{type:"module"});w.onmessage=e=>window.reply=e.data;w.onerror=e=>window.reply="ERROR "+e.message}''')
 for data in ['map','NibbitsWeak|InfernalBlade,TwinStrike,Anger,Bash,DefendIronclad,Anger|80|80|','0,0','0,0','end']:
  a.evaluate('data=>{window.reply=null;w.postMessage(data)}',data)
  a.wait_for_function('window.reply!=null',timeout=35000)
  s=a.evaluate('reply')
  print(data,s[:850],flush=True)
  if s.startswith('ERROR'):print('ERROR',recent[-4:]);raise SystemExit(1)
 b.close()
