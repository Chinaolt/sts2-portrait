from playwright.sync_api import sync_playwright
from pathlib import Path
import subprocess,sys,os
os.chdir(Path(__file__).resolve().parent/'Lite')
s=subprocess.Popen([sys.executable,'server.py','--test'],stdout=subprocess.PIPE,text=True)
try:
 url=s.stdout.readline().strip()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel="msedge",headless=True)
  page=browser.new_page(viewport={"width":360,"height":740},has_touch=True)
  page.on('pageerror',lambda e:print('ERR',e))
  page.on('console',lambda m:print(m.text) if m.type=="error" else None)
  page.set_default_timeout(18000)
  page.goto(url);page.evaluate("if(!el('lobby').hidden){el('lobby').hidden=true;fresh()}")
  def tap(sel):
   page.locator(sel).first.tap()
   page.wait_for_function("!busy")
  page.locator("#route button").first.wait_for()
  errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
  tap("#route button");tap("#options button:last-child")
  tap("#speed")
  page.evaluate("fight('NibbitsNormal',true,['Anger','Brand','EvilEye','ForgottenRitual','Bash','Anger','Bash','Anger'])")
  page.wait_for_function("!busy")
  for cmd in ['dev,VulnerablePower,1,2','dev,StrengthPower,0,3']+['dev,add,Anger']*5:
   page.evaluate('cmd=>act(cmd)',cmd)
  assert page.evaluate("hand.length===10")
  for w,h in [(320,568),(390,844)]:
   page.set_viewport_size(dict(width=w,height=h))
   page.wait_for_timeout(260)
   for i in [0,9,4,1,2,3,5,6,7,8,1]:
    x,y=page.evaluate("""i=>{let b=el('cards').children[i],r=b.getBoundingClientRect();return [b.classList.contains('rightEdge')?r.right-12:r.left+12,r.top+42]}""",i)
    page.touchscreen.tap(x,y);page.wait_for_timeout(210)
    assert page.evaluate("chosen")==i,(i,page.evaluate("chosen"))
   page.screenshot(path='../hand062.png')
  r=page.locator(".foe .powerChip").first.bounding_box()
  page.touchscreen.tap(r['x']+9,r['y']+10)
  assert '50%' in page.locator("#powerTip").inner_text()
  page.screenshot(path='../status062.png')
  tap("#self");tap('#list [data-pos="3"]');page.locator("#pickCards").tap()
  page.wait_for_selector(".fireEdge");page.evaluate("""()=>document.querySelectorAll('.fireEdge,.burnLayer .frame').forEach(n=>n.getAnimations().forEach(a=>{a.pause();a.currentTime=a.effect.getTiming().duration*.36}))""")
  page.screenshot(path="../burn062.png")
  page.evaluate("""()=>document.querySelectorAll('.fireEdge,.burnLayer .frame').forEach(n=>n.getAnimations().forEach(a=>a.play()))""")
  page.wait_for_function("!busy")
  assert page.evaluate("!hand.includes('Bash')&&!document.querySelector('.burnLayer')")
  assert not errors,errors
  print("PASS ten cards, powers, fire")
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)
