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
  for key in ["BurningPact","BurningPact+","BurningPact@Sharp+","BurningPact@Sown+"]:
   page.evaluate("key=>fight('NibbitsNormal',true,['Anger',key,'EvilEye','ForgottenRitual','Bash','Anger','Bash','Anger'])",key)
   page.wait_for_function("!busy")
   assert page.evaluate("playback.speed===1.5&&!document.querySelector('.condition')")
   page.evaluate("window.eye=el('cards').children[2];window.enemy=el('foes').firstChild")
   tap(".card:nth-child(2)");tap("#self");tap("#closePile")
   assert page.evaluate("hand.length===5&&playerState[3]===3")
   tap("#self");tap("#sortBar button:nth-child(3)");tap('#list [data-pos="3"]')
   page.locator("#pickCards").tap()
   page.wait_for_function("playback.active&&busy&&accepting&&!el('fight').inert")
   page.wait_for_function("!busy")
   assert page.evaluate("eye.querySelector('small').textContent.includes('8×2')&&eye===el('cards').children[1]&&enemy===el('foes').firstChild&&eye.classList.contains('condition')&&document.querySelectorAll('.card.condition').length>=2")
   if key=='BurningPact+':page.screenshot(path="../gold060.png")
   tap("#exhaust")
   assert page.locator("#list b").first.inner_text()=="痛击"
   tap("#closePile")
   tap(".card:nth-child(2)");tap("#self")
   assert page.evaluate("playerState[2]===16")
   page.evaluate("act('end')")
   assert page.evaluate("!document.querySelector('.condition')&&!playback.active")
   print('PASS',key)
  assert not errors,errors
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)
