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
  page.set_default_timeout(18000)
  for x in [1.5,.5,1,1.5]:
   tap("#speed")
   assert page.evaluate("playback.speed")==x
  page.evaluate("grant('SilverCrucible',()=>{})")
  for n in range(4):
   page.evaluate("offer('战斗胜利',[0,1,2].map(n=>rewards.find(d=>d[1]===n)),()=>{})")
   assert page.locator('.rewardCard.plus').count()==(3 if n<3 else 0)
   if n==3:
    page.wait_for_timeout(1300);page.screenshot(path='../reward063.png')
   tap("#options .secondary")
  page.evaluate("offer('战斗胜利',drops('Elite',4),()=>{})")
  assert page.locator('.rewardCard').count()==4
  page.wait_for_timeout(1250)
  tap('.rewardCard');page.evaluate("changeTail")
  assert page.evaluate("run.deck.length===11")
  print("PASS silver",flush=True)
  page.evaluate("run.deck[0]='Anger';run.deck[1]='Bash'")
  page.wait_for_selector('#changeStage .piece:nth-child(2)')
  page.evaluate("changeTail")
  page.evaluate("run.deck[0]='Anger+'")
  page.wait_for_selector('.forged');page.screenshot(path='../forge063.png')
  page.evaluate('changeTail')
  page.evaluate("fight('NibbitsNormal',true,['Stoke','Bash','Bash','Bash','Bash','Anger','Anger'])")
  page.wait_for_function("!busy")
  page.evaluate("void act('0,0')")
  page.wait_for_selector('.burnLayer:nth-of-type(n) .fireEdge')
  assert page.locator('.burnLayer').count()==4
  page.wait_for_selector('#changeStage .piece')
  assert page.locator('#changeStage .piece').count()==4
  page.wait_for_function("!busy")
  print('PASS stoke',flush=True)
  page.evaluate("fight('NibbitsNormal',true,Array(10).fill('Bash'))")
  page.wait_for_function("!busy")
  page.evaluate("act('dev,add,Bash')");page.evaluate("act('dev,energy,0,0')")
  assert page.locator('.card.unplayable').count()==6
  assert page.evaluate("new Set([...document.querySelectorAll('.card')].map(b=>getComputedStyle(b).filter)).size===1")
  assert not errors,errors
  page.evaluate("act('dev,add,Cascade')")
  assert page.evaluate("[...el('cards').children].every((b,i)=>b.classList.contains('unplayable')===(allowed[i]!=='1'))")
  print('PASS hand')
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)

exec(Path('../motion_test.py').read_text().split('for key')[0].replace("cwd='Lite'","cwd='.'"))
frames=sim(['Bludgeon'],'dev,hp,1,1\n0,0\nend\nend','PhrogParasiteElite')
assert frames[2][14].count('Stun')==4 and frames[3][14].count('Wriggler')==4 and 'Stun' not in frames[3][14]
assert frames[3][2]==frames[2][2] and frames[4][2]!=frames[3][2]
print('PASS Wriggler')

