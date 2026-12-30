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
  tap("#route button")
  assert page.locator(".relicChoice").count()==3
  tap("#options button:last-child")
  page.evaluate("run.gold=2000;shop()")
  assert page.locator(".relicChoice").count()==3
  tap("#options button:last-child")
  page.evaluate("current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');run.deck=['StrikeIronclad+','DefendIronclad+','Bash','Anger','Inflame','Bash','Anger'];fight('NibbitsNormal',false,[...run.deck])")
  page.wait_for_function("!busy")
  assert page.locator(".card small").first.inner_text()=="伤害 9"
  assert not page.locator(".gain,.cut").count()
  page.evaluate("""() => {window.flags=[];new MutationObserver(records=>{
   for(const r of records){
    if(r.target.classList?.contains("hitNow"))flags.push("hit");
    for(const n of r.addedNodes)if(n.classList?.contains("powerArrow"))flags.push(n.className)
   }
  }).observe(document.body,{attributes:true,childList:true,subtree:true})}""")
  page.evaluate("act('dev,StrengthPower,0,2')")
  assert page.locator(".card .gain").first.inner_text()=="11"
  page.evaluate("act('dev,WeakPower,0,2')")
  assert page.locator(".card .cut").first.inner_text()=="8"
  page.evaluate("act('dev,VulnerablePower,1,2')")
  tap("#status")
  assert "50%" in page.locator("#details").inner_text() and "25%" in page.locator("#details").inner_text()
  tap("#effects button")
  page.evaluate("act('0,0')")
  assert set(page.evaluate("flags"))>={"hit","powerArrow up","powerArrow down"},page.evaluate("flags")
  print("PASS neutral, enhanced, weakened, effects, hit, arrows")
  page.evaluate("run.owned=['BurningBlood','Anchor','Vajra','BagOfPreparation','Lantern','PenNib'];run.counts={PenNib:2};fight('ByrdonisElite',false,[...run.deck])")
  page.wait_for_function("!busy")
  assert page.evaluate("playerState[2]===10&&playerState[3]===4&&hand.length===7&&playerState[4].includes('StrengthPower:1')")
  page.evaluate("act('0,0')")
  assert page.evaluate("run.counts.PenNib===3")
  print("PASS combined relics")
  page.evaluate("world();findRelic=()=>has('OldCoin')?!has('Anchor')?'Anchor':'MoltenEgg':'OldCoin';current=Object.keys(nodes).find(k=>nodes[k].type==='Elite');reward()")
  assert page.locator(".lootRow").count()>=3
  tap(".lootRow");tap(".lootRow");tap("#options button:first-of-type")
  assert page.locator("#title").inner_text()=="战斗胜利"
  tap("#options button:last-child")
  page.evaluate("enter(Object.values(nodes).find(n=>n.type==='Treasure'))")
  tap("#options button");tap("#options button")
  assert page.evaluate("run.owned.length===8")
  print("PASS chest and elite")
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)
