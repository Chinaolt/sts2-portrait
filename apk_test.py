from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
with ZipFile('versions/Portrait-v1.0.4-Android.apk') as archive,sync_playwright() as pw:
 browser=pw.chromium.launch(channel='msedge',headless=True)
 ctx=browser.new_context(viewport={'width':360,'height':740},has_touch=True)
 def serve(r):
  name=r.request.url.split('/')[-1]
  if 'assets/'+name not in archive.namelist():return r.abort()
  r.fulfill(body=archive.read('assets/'+name),content_type={'.mp3':'audio/mpeg','.webp':'image/webp','.wasm':'application/wasm','.js':'text/javascript','.html':'text/html','.json':'application/json'}.get(Path(name).suffix,'application/octet-stream'))
 ctx.route("**/*",serve)
 page=ctx.new_page()
 page.set_default_timeout(45000)
 src=Path('ui073.py').read_text(encoding='utf8')
 import textwrap
 exec(textwrap.dedent(src[src.index("  errors=[]"):src.index("  browser.close()")]).replace("page.goto(url)","page.goto('https://portrait.invalid/index.html')").replace("../exchange074","apkExchange073").replace("../defeat074","apkDefeat073"))
 page.evaluate("el('choice').close();world();current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');fight('NibbitsNormal',false,startDeck())")
 page.wait_for_function("!busy")
 assert page.evaluate("hand.length===5&&result==='play'&&!el('choice').open")
 page.evaluate("act('end')")
 assert page.evaluate("el('turn').textContent.endsWith('2')")
 assert not errors,errors
 print('PASS second battle on APK resources')
 browser.close()
