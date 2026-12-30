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
  page.set_default_timeout(6500)
  page.goto(url);page.evaluate("if(!el('lobby').hidden){el('lobby').hidden=true;fresh()}")
  def tap(sel):
   page.locator(sel).first.tap()
   page.wait_for_function("!busy")
  page.locator("#route button").first.wait_for()
  tap("#route button");tap("#options button")
  page.screenshot(path="../map.png")
  tap("#openBook");page.screenshot(path="../gallery.png");tap("#book .bar button")
  tap("#route button")
  page.locator(".card").first.wait_for()
  for w,h in [(320,568),(390,844),(360,740)]:
   page.set_viewport_size(dict(width=w,height=h))
   assert page.evaluate("document.body.scrollWidth<=innerWidth && document.body.scrollHeight<=innerHeight")
  tap(".card");page.screenshot(path="../fight.png")
  tap(".aim");tap("#end")
  assert page.locator("#turn").inner_text().endswith("2")
  page.reload();page.locator("#route button").first.wait_for()
  tap("#lab");tap("#practice");tap("#options button");tap("#options button")
  tap(".card");tap(".foe")
  assert page.locator('#discard b').inner_text()=="2"
  tap("#cycle button:last-child");tap("#lab");tap("#practice");tap("#options button:nth-child(2)");tap("#options button:nth-child(13)")
  page.screenshot(path="../group.png")
  assert page.locator(".foe").count()==4
  tap("#status");assert page.locator("#details section").count()==5
  print("PASS map, draws, turn, trial, multiple enemies, effects")
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)
