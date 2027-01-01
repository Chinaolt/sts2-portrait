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
  page.evaluate("""() => {
   window.fx=[];
   new MutationObserver(rs=>{for(const r of rs)for(const n of r.addedNodes)if(n.nodeType===1&&n.matches(".flyingCard,.hitNumber,.slashFX,.burnLayer"))fx.push(n.className)}).observe(document.body,{subtree:true,childList:true});
   run.deck=['StrikeIronclad@Sharp+','Whirlwind','BattleTrance','Stampede','TwinStrike','BurningPact','Armaments','Thrash','DemonForm','Bash','Anger','Headbutt']
  }""")
  tap("#deck")
  assert page.locator("#list .tile").count()==12
  for w,h in [(320,568),(360,740),(390,844)]:
   page.set_viewport_size(dict(width=w,height=h))
   assert page.evaluate("""() => {const a=[...document.querySelectorAll("#list .tile")].map(n=>n.getBoundingClientRect());return a.every((r,i)=>r.right<=innerWidth&&a.slice(i+1).every(s=>s.top>=r.bottom||s.left>=r.right))}""")
  page.set_viewport_size(dict(width=360,height=740))
  page.wait_for_timeout(300)
  page.screenshot(path="../viewer054.png")
  page.evaluate("el('list').scrollTop=el('list').scrollHeight")
  assert page.locator("#list button").last.bounding_box()["y"] < 700
  tap("#sortBar button:nth-child(3)")
  tap('#list [data-pos="0"]')
  assert page.locator("#upPreview").is_checked()
  tap("#upPreview");assert "6" in page.inner_text("#description")
  tap("#focus button");tap("#closePile")
  def fight(deck):
   page.evaluate("d=>{fx.length=0;fight('NibbitsNormal',true,d)}",deck+['DefendIronclad']*6)
   page.wait_for_function("!busy")
   assert not page.locator("#choice").is_visible()
  fight(["BurningPact","StrikeIronclad@Sharp+","StrikeIronclad","Anger","Bash"])
  box=page.locator(".card").nth(1).bounding_box()
  page.mouse.move(box["x"]+20,box["y"]+40);page.mouse.down();page.wait_for_timeout(560);page.mouse.up()
  assert page.locator("#focus").is_visible()
  assert page.locator("#upPreview").is_checked()
  page.screenshot(path="../detail054.png")
  tap("#focus button")
  assert page.evaluate("chosen===-1&&hand.length===5")
  page.screenshot(path="../fight054.png")
  tap(".card");tap("#self");tap("#sortBar button:nth-child(3)")
  tap('#list [data-pos="0"]');tap("#pickCards")
  assert page.evaluate("fx.filter(x=>x.includes('burn')).length===1&&fx.filter(x=>x.includes('draw')).length===2"),page.evaluate('fx')
  tap("#exhaust")
  assert page.locator("#list .tile").count()==1 and page.locator("#list .enchant").count()==1
  tap("#closePile")
  for key,hits,burn,draw in [('Thrash',2,1,0),('Whirlwind',6,0,0),('TwinStrike',2,0,0),('BattleTrance',0,0,3)]:
   fight([key,'StrikeIronclad'])
   page.evaluate("act('0,0')")
   got=page.evaluate("['slashFX','burn','draw'].map(k=>fx.filter(x=>x.includes(k)).length)")
   print(key,got)
   assert got==[hits,burn,draw]
  fight(['Stampede','TwinStrike'])
  page.evaluate("act('0,0')")
  hp=page.evaluate("foes.reduce((s,f)=>s+Number(f[1]),0)")
  page.evaluate("act('end')")
  assert page.evaluate("foes.reduce((s,f)=>s+Number(f[1]),0)")==hp-10
  assert "惊逃" in page.inner_text("#message")
  assert page.evaluate("fx.filter(x=>x.includes('drop')).length>=3")
  print("PASS stampede, long press, sorting, pile identities and hit events")
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)
