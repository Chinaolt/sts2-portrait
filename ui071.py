from playwright.sync_api import sync_playwright
from pathlib import Path
import subprocess,sys,os
os.chdir(Path(__file__).resolve().parent/'Lite')
s=subprocess.Popen([sys.executable,'server.py','--test'],stdout=subprocess.PIPE,text=True)
try:
 url=s.stdout.readline().strip()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel="msedge",headless=True)
  page=browser.new_page(viewport={"width":390,"height":844},has_touch=True)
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
  import time,base64
  page.set_default_timeout(45000)
  page.evaluate("""()=>{
    window.seen=[];window.peak=0;
    new MutationObserver(rs=>{for(const r of rs)for(const n of r.addedNodes){
     if(n.nodeType!==1)continue;
     if(n.matches('.phaseTitle,.forgeStar,.flareTrail,.castCard,.hitNumber,.windSweep,.powerArrow,.aimRay,.cut,.flash,.fireEdge'))
      seen.push([n.classList[0],performance.now(),n.textContent]);
    }
    peak=Math.max(peak,document.querySelectorAll('.hitNumber').length)
    }).observe(document.body,{childList:true,subtree:true})
  }""")
  c=page.context.new_cdp_session(page)
  frames=[]
  def frame(e):
   c.send('Page.screencastFrameAck',{'sessionId':e['sessionId']})
   frames.append((e['metadata']['timestamp'],e['data']))
  c.on('Page.screencastFrame',frame)
  c.send('Page.startScreencast',{'format':'jpeg','quality':93,'maxWidth':390,'maxHeight':844,'everyNthFrame':1})
  def run(js):
   print(round(frames[-1][0]-frames[0][0],1) if frames else 0,js,flush=True)
   page.evaluate(js)
   page.wait_for_function('!busy')
   assert not errors,errors
  def fight(deck):
   run("fight('NibbitsNormal',true,"+repr(deck)+")")
  def act(s):run("act('"+s+"')")
  page.wait_for_timeout(400)
  for expr in ["run.deck.push('TwinStrike')","run.deck[10]='TwinStrike+'","run.deck[10]='TwinStrike'","run.deck[10]='Anger';run.deck[9]='DefendIronclad'","run.deck.splice(9,2)"]:
   run("()=>{"+expr+";return changeTail}")
  fight(['TwinStrike','Whirlwind','Anger','Bash','Bash','Bash','Bash'])
  act('0,0')
  act('0,0')
  act('end')
  fight(['Whirlwind']+['DefendIronclad']*6)
  act('0,0')
  fight(['Hellraiser','BattleTrance','Anger','Anger','Anger','StrikeIronclad','DefendIronclad','TwinStrike','Bash'])
  act('0,0');act('0,0')
  fight(['Cascade','Bash','Anger','Anger','DefendIronclad','StrikeIronclad','TwinStrike','DefendIronclad','Anger'])
  act('0,0')
  page.wait_for_timeout(850)
  c.send('Page.stopScreencast')
  frames.sort()
  events=page.evaluate('seen')
  import json
  Path('../timings071.json').write_text(json.dumps(events,ensure_ascii=False),encoding='utf8')
  print('peak',page.evaluate('peak'),'frames',len(frames),'seconds',frames[-1][0]-frames[0][0],flush=True)
  print([e for e in events if e[0]=='phaseTitle'],flush=True)
  assert page.evaluate('peak')>=4
  assert all(any(e[0]==k for e in events) for k in ['forgeStar','flareTrail','windSweep','aimRay','cut','flash'])
  browser.close()
  ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-an','-pix_fmt','yuv420p','-c:v','libx264','-crf','17','-preset','veryfast','-movflags','+faststart','../Portrait-v0.7.1-demo.mp4'],stdin=subprocess.PIPE)
  j=0
  for i in range(round((frames[-1][0]-frames[0][0])*30)+1):
   while j+1<len(frames) and frames[j+1][0]-frames[0][0]<=i/30:j+=1
   ff.stdin.write(base64.b64decode(frames[j][1]))
  ff.stdin.close()
  assert ff.wait()==0
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)
