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
  page.reload()
  page.locator("#route button").first.wait_for()
  # Use an isolated high-damage fixture to cover room transitions independently of player skill.
  page.evaluate("feedback=async()=>{};run.deck=Array(10).fill('Bludgeon');run.hp=run.max=900")
  for step in range(17):
   if page.evaluate("run.finished"):break
   page.evaluate("""() => {
    let opts=nodes[run.path.at(-1)].links.map(k=>nodes[k])
    let pref=['Unknown','Elite','Shop','Monster']
    let n=opts.find(x=>x.type===pref[0])||opts.find(x=>x.type===pref[1])||opts[0]
    enter(n)
   }""")
   page.wait_for_function("!busy")
   for i in range(100):
    if page.locator("#choice").is_visible():
     title=page.locator("#title").inner_text()
     print(step+2,title)
     assert "未能" not in title
     if "商人" in title or "战斗胜利" in title or "休息处" in title:tap("#options button:last-child")
     elif "宝箱" in title:tap("#options button:first-of-type")
     else:tap("#options button:enabled")
     if page.evaluate("run.path.length")>=step+2:break
     continue
    page.evaluate("""async () => {
     let k=hand.findIndex((x,i)=>plain(x)==='Bludgeon'&&allowed[i]==='1')
     await act(k===-1?'end':k+',0')
    }""")
   assert page.evaluate("run.path.length")==step+2
  assert page.evaluate("run.finished&&run.path.length===17&&run.hp>0")
  print("PASS 17 rooms")
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)



