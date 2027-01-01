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
  page.set_default_timeout(15000)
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
  page.evaluate("""()=>{
   window.seenFX=[];
   new MutationObserver(ms=>ms.forEach(m=>m.addedNodes.forEach(n=>{if(n.id==='changeStage')seenFX.push(...Array.from(n.querySelectorAll(".piece"),p=>p.dataset.kind))}))).observe(document.body,{childList:true})
   run.deck.push('Anger');run.deck[10]='Anger+';run.deck[10]='Anger';run.deck[10]='Bash';run.deck.splice(10,1)
  }""")
  page.wait_for_function("document.querySelector('#changeStage .cut')")
  page.screenshot(path='../slash061.png')
  page.evaluate("changeTail")
  assert page.evaluate("seenFX")==['加入','升级','降级','变化','移除']
  print("PASS deck")
  for key in ['Brand','Brand+','Brand@Sharp+','Brand@Sown+']:
   page.evaluate("key=>fight('NibbitsNormal',true,['Anger',key,'EvilEye','ForgottenRitual','Bash','Anger','Bash','Anger'])",key)
   page.wait_for_function("!busy")
   tap(".card:nth-child(2)");tap("#self");tap("#closePile")
   assert page.evaluate("hand.length===5&&playerState[0]===run.max")
   tap("#self");tap("#sortBar button:nth-child(3)");tap('#list [data-pos="3"]')
   tap("#pickCards")
   assert page.evaluate("playerState[0]===run.max-1&&hand.includes('Anger')&&!hand.includes('Bash')&&document.querySelector('.condition')")
   tap("#exhaust");assert page.locator("#list b").first.inner_text()=="痛击";tap("#closePile")
   print('PASS',key)
  page.evaluate("seenFX.length=0")
  for cmd in ['dev,add,Anger','dev,up,3','dev,down,3','dev,delete,3','0,0']:
   page.evaluate("cmd=>act(cmd)",cmd)
  assert page.evaluate("seenFX")==['加入','升级','降级','移除','加入'],page.evaluate("seenFX")
  print('PASS combat')
  assert not errors,errors
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)
