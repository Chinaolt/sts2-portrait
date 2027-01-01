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
  errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
  tap("#route button");tap("#options button:last-child")
  tap("#speed")
  page.evaluate("""()=>{
   window.record=[];
   const work=performAction;
   performAction=async(step,units,log)=>{
    await work(step,units,log);
    const [kind,key,id]=step.items[0];
    record.push({kind,key,id,count:step.items.length,time:performance.now(),piles:{...playback.active.state.counts},
     hp:units.slice(1).map(u=>u[0]),hand:[...playback.active.state.cards.values()],cards:document.querySelectorAll('.castCard').length})
   }
  }""")
  def fight(deck):
   page.evaluate("d=>fight('NibbitsNormal',true,d)",deck)
   page.wait_for_function("!busy")
   page.evaluate("record.length=0")
  def play(cmd):
   page.evaluate("cmd=>{record.length=0;return act(cmd)}",cmd)
   assert not errors,errors
   return page.evaluate("record")
  deck=['Hellraiser','BattleTrance','Anger','Anger','Anger','StrikeIronclad','DefendIronclad','TwinStrike','Bash']
  fight(deck)
  play('0,0')
  page.evaluate("record.length=0;void act('0,0')")
  page.wait_for_function("!!document.querySelector('.aimRay')")
  page.screenshot(path='../auto070.png')
  page.wait_for_function("!busy")
  rows=page.evaluate('record')
  print([(r['kind'],r['key']) for r in rows],flush=True)
  assert [r['kind'] for r in rows]==['play','draw','play','hit','finish','draw','draw','play','hit','hit','finish','status','finish']
  assert rows[1]['hand'][-1]=='StrikeIronclad' and rows[2]['cards']==2
  assert rows[4]['piles']['discard']==1 and rows[-1]['piles']['discard']==3
  assert rows[9]['time']-rows[8]['time']>220
  rows=play("end")
  assert sum(r['kind']=='shuffle' for r in rows)==1
  assert '补抽' not in page.locator('#cycle').inner_text()
  assert not page.locator('.castCard').count()
  fight(['Whirlwind']+['Bash']*6)
  rows=play('0,0')
  hits=[r for r in rows if r['kind']=='hit']
  assert [r['count'] for r in hits]==[2]*3,hits
  assert all([a-b for a,b in zip(x['hp'],y['hp'])]==[5,5] for x,y in zip(hits,hits[1:]))
  fight(['Whirlwind']+['Bash']*6)
  play('dev,hp,1,3')
  rows=play('0,0')
  hits=[r for r in rows if r['kind']=='hit']
  print('lethal',hits,flush=True)
  assert hits[-1]['hp'][0]==0 and [r['count'] for r in hits]==[2,1,1]
  fight(['Hellraiser','Anger','Anger','Anger','Anger','DefendIronclad','StrikeIronclad','TwinStrike','Bash','Anger'])
  play('0,0')
  rows=play('end')
  assert [r['key'] for r in rows if r['kind']=='play']==['StrikeIronclad','TwinStrike']
  assert not errors,errors
  print('PASS automatic cards, shuffle, enemy turns, hit rounds and death')
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)

