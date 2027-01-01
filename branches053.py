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
  page.goto(url)
  def tap(sel):
   page.locator(sel).first.tap()
   page.wait_for_function("!busy")
  page.locator("#route button").first.wait_for()
  tap("#route button");tap("#options button:last-child")
  report=page.evaluate("""() => {
   const errors=[],base=structuredClone(run);let completed=0;
   for(const key of Object.keys(relicData)){
    let end=false;
    run=structuredClone(base);run.hp=50;run.deck.push("Inflame");run.potions=["StrengthPower"];
    try{
     grant(key,()=>{end=true});
     for(let n=0;n<35&&!end;n++){
      const b=el("options").querySelector("button:enabled");
      if(!el("choice").open||!b)break;
      b.click()
     }
     if(!end||run.deck.some(k=>!db[plain(k)])||!run.owned.includes(key))errors.push(key);
     else completed++;
    }catch(e){errors.push([key,e.message])}
    if(el("choice").open)el("choice").close()
   }
   run=base;
   return {completed,errors}
  }""")
  print(report);assert not report["errors"]
  page.evaluate("""() => {run.owned.push("PetrifiedToad","GamblingChip","ReptileTrinket","BeltBuckle");current=Object.keys(nodes).find(k=>nodes[k].type==="Monster");fight("NibbitsWeak",false,[...run.deck])}""")
  page.wait_for_function("!busy")
  tap("#options button:nth-child(2)");tap("#options button")
  assert page.evaluate("hand.length===5")
  hp=page.evaluate("Number(foes[0][1])")
  page.evaluate("usePotion()")
  tap("#options button");tap("#options button")
  assert page.evaluate("Number(foes[0][1])")==hp-15
  assert page.evaluate("playerState[4].includes('StrengthPower:3')&&playerState[4].includes('DexterityPower:2')")
  page.evaluate("act('end')")
  assert not page.evaluate("playerState[4].includes('StrengthPower:3')")
  print("PASS redraw, targeted potion, temporary strength, belt")
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)
