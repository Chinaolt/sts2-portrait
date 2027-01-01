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
  page.set_default_timeout(30000)
  errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
  page.goto(url)
  def tap(sel):
   page.locator(sel).first.tap()
   page.wait_for_function("!busy")
  tap("#lobby .primary");tap("#lobby .primary")
  for i in [2,3,4,5,6]:
   tap(f"#portraits button:nth-child({i})")
   assert page.locator("#lobby .primary").is_disabled()
  tap("#portraits button");tap("#ascent button:last-child")
  assert page.locator("#lobby .primary").is_disabled()
  tap("#ascent button");tap("#lobby .primary")
  tap("#route button");tap("#options button:last-child")
  page.evaluate("run.potions=['energy','block'];run.owned.push('PotionBelt');current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');fight('NibbitsNormal',false,['InfernalBlade','Anger','TwinStrike',...basic])")
  page.wait_for_function("!busy")
  assert page.locator("#belt button").count()==5
  tap("#belt button");tap("#inspect button")
  assert page.evaluate("playerState[3]===5&&run.potions.length===1")
  page.evaluate("act('dev,hp,1,1')")
  y=page.locator('.foe').first.bounding_box()['y']
  page.evaluate("void act('0,0')")
  page.wait_for_function("document.querySelector('.burnLayer')&&document.querySelector('.created[data-to=hand]')")
  assert page.evaluate("document.querySelector('.burnLayer').getBoundingClientRect().top>=el('cards').getBoundingClientRect().top-5")
  assert page.evaluate("getComputedStyle(document.querySelector('.burnLayer')).pointerEvents==='none'")
  page.wait_for_timeout(480)
  page.screenshot(path="../exchange074.png")
  page.wait_for_function("!busy")
  assert page.evaluate("hand.length===5")
  page.evaluate("void act('0,0')")
  page.wait_for_function("document.querySelectorAll('.fracture').length===2")
  assert abs(page.locator('.foe').first.bounding_box()['y']-y)<2
  page.wait_for_timeout(340)
  page.screenshot(path="../defeat074.png")
  page.wait_for_function("!busy")
  page.evaluate("world();current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');reward()")
  tap("#belt button")
  assert page.locator("#inspect button").first.is_disabled()
  tap("#inspect button:nth-of-type(2)")
  assert page.evaluate("run.potions.length===0&&el('choice').open")
  tap("#deck");tap("#closePile")
  tap("#trinkets button");tap("#inspect button")
  tap("#relics");tap("#inspect button")
  assert page.locator(".lootRow").count()>=2
  tap(".lootRow")
  page.evaluate("el('choice').close();world();fight('NibbitsNormal',true,['Anger','BurningPact','DefendIronclad','DefendIronclad','Bash',...basic])")
  page.wait_for_function("!busy")
  page.evaluate("window.pos074=el('cards').children[4].getBoundingClientRect();void act('pact,'+handIds[1]+','+handIds[4])")
  page.wait_for_function("document.querySelector('.burnLayer')")
  assert page.evaluate("Math.abs(document.querySelector('.burnLayer').getBoundingClientRect().left-pos074.left)<2")
  page.wait_for_function("!busy")
  assert page.evaluate("!!document.querySelector('.burnLayer')")
  tap(".card");tap(".foe")
  assert page.evaluate("hand.length===4")
  print('PASS burn at original slot and next input')
  assert not errors,errors
  print("PASS menu, potion, simultaneous creation, stationary target, death, victory controls")
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)
