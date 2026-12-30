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
  checks=page.evaluate("""() => {
   const original={finish,fight,run},errors=[];
   let count=0,complete=false;
   finish=()=>complete=true;fight=()=>complete=true;
   for(const id of Object.keys(events)){
    for(let j=0;j<3;j++){
     run=structuredClone(original.run);run.hp=50;run.gold=250;run.deck.push("Pyre");run.potions=["StrengthPower","energy"];complete=false;
     startEvent(id);
     const buttons=[...el("options").children];
     if(!buttons[j]){el("choice").close();break}
     if(buttons[j].disabled)throw Error(id+" disabled");
     buttons[j].click();
     for(let i=0;i<9&&!complete;i++)el("options").querySelector("button:enabled").click();
     if(!complete||run.deck.some(k=>!db[plain(k)]))errors.push(id+" "+j);
     count++
    }
   }
   finish=original.finish;fight=original.fight;run=original.run;
   for(let i=0;i<1500;i++){
    for(const room of ["Boss","Elite","Monster"]){
     const got=drops(room);
     if(new Set(got).size!==3||got.some(d=>d[7]||room==="Boss"&&d[1]!==2))errors.push(room)
    }
   }
   return [count,errors,rewards.length]
  }""")
  assert checks[1:]==[[],80],checks
  print("PASS event branches and rewards",checks)
  page.evaluate("fight('NibbitsWeak',true,['Armaments','Anger','DefendIronclad','StrikeIronclad','Bash'])")
  page.wait_for_function("!busy")
  tap(".card");tap("#self");tap("#list button:nth-child(2)");tap("#pickCards")
  assert page.evaluate("hand[1]==='DefendIronclad+'")
  print("PASS targeted upgrade")
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)
