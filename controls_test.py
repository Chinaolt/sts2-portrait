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
  page.goto(url);page.evaluate("if(!el('lobby').hidden){el('lobby').hidden=true;fresh()}")
  def tap(sel):
   page.locator(sel).first.tap()
   page.wait_for_function("!busy")
  page.locator("#route button").first.wait_for()
  tap("#route button");tap("#options button:last-child")
  page.screenshot(path="../map.png")
  tap("#openBook")
  assert page.locator("#samples .frame").count()==106
  tap("#samples .frame:nth-of-type(2)")
  assert page.locator("#compare").is_visible();tap("#upPreview");assert page.locator("#upPreview").is_checked()
  tap("#focus button");page.screenshot(path="../gallery.png");tap("#book .bar button")
  tap("#route button")
  page.locator(".card").first.wait_for()
  for w,h in [(320,568),(390,844),(360,740)]:
   page.set_viewport_size(dict(width=w,height=h))
   assert page.evaluate("document.body.scrollWidth<=innerWidth && document.body.scrollHeight<=innerHeight")
  tap(".card");page.screenshot(path="../fight.png")
  tap(".aim");tap("#end")
  assert page.locator("#turn").inner_text().endswith("2")
  page.reload();page.locator("#route button").first.wait_for()
  tap("#lab");tap("#practice");tap("#options button:nth-child(2)");tap("#options button:nth-child(13)")
  page.screenshot(path="../group.png")
  assert page.locator(".foe").count()==4
  tap("#cycle button:last-child")
  page.evaluate("fight('NibbitsNormal',true,['StrikeIronclad','DefendIronclad','PommelStrike','Pyre','MasterOfStrategy','StrikeIronclad'])")
  page.wait_for_function("!busy")
  tap(".devopen");tap("#editStats")
  def prop(subject,name,value):
   page.select_option("#subject",str(subject));page.select_option("#prop",name);page.fill("#value",str(value));tap("#apply")
   page.locator("#dev").wait_for()
  prop(0,"StrengthPower",2);prop(1,"VulnerablePower",2)
  page.screenshot(path="../developer.png")
  tap("#editCards");tap("#browseEdit");tap('#list [data-pos="2"]');tap("#pickCards");tap("#up")
  assert page.evaluate("hand[2]")== "PommelStrike+"
  tap("#down");assert page.evaluate("hand[2]")== "PommelStrike"
  tap("#printCard");tap('#list [aria-label*="愤怒"]');tap("#pickCards")
  assert page.evaluate("hand.length")==6
  tap("#delete");tap('#list [data-pos="5"]');tap("#pickCards");assert page.evaluate("hand.length")==5
  tap("#dev .bar button")
  def center(sel):
   rect=page.locator(sel).first.bounding_box()
   return (rect["x"]+rect["width"]/2,rect["y"]+rect["height"]/2)
  page.mouse.move(*center(".card"));page.mouse.down()
  page.mouse.move(*center(".foe:nth-child(2)"),steps=12)
  assert "8" in page.locator(".card small").first.inner_text()
  page.mouse.move(*center(".foe"),steps=6)
  page.screenshot(path="../arrow.png")
  assert "12" in page.locator(".card small").first.inner_text()
  page.mouse.up();page.wait_for_function("!busy");assert page.evaluate("hand.length")==4
  tap(".card:last-child");tap("#self")
  assert page.evaluate("hand.length")==5
  page.locator("#end").tap()
  page.locator(".acting").first.wait_for()
  page.screenshot(path="../turn.png");page.wait_for_function("!busy")
  tap("#cycle button:last-child")
  page.evaluate("enter(Object.values(nodes).find(n=>n.type==='RestSite'))")
  tap("#options button");tap("#options button");tap("#options button")
  assert page.evaluate("run.deck[0].endsWith('+')")
  print("PASS developer, upgrade, targets, preview, replay, camp")
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)

