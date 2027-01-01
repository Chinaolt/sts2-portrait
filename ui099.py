from pathlib import Path
import sys,textwrap
body="""
 page.goto(url)
 def wait():page.wait_for_function("!busy")
 def tap(sel):
  print(sel,flush=True);page.locator(sel).first.tap();wait()
 page.set_default_timeout(11000)
 page.emulate_media(reduced_motion="reduce")
 errors=[]
 page.on("pageerror",lambda e:(print(e,flush=True),errors.append(str(e))))
 def jump(kind):
  tap("#lab");tap("#jumpRoom")
  assert not page.locator("#paper button:disabled").count()
  tap("#paper button[data-type="+kind+"]")
 def kill():
  tap("#cycle .devopen");tap("#killAll")
  print(page.locator("#title").inner_text(),flush=True)
  assert page.evaluate("result==='win'&&foes.length===0"),page.evaluate("lastFault")
  if page.locator("#choice[open]").count():tap("#options button:last-child")
 tap("#lobby .primary");assert not page.is_checked("#original")
 tap("[data-act=underdocks]")
 tap("#lobby .primary")
 e=page.evaluate
 e("jobs.forEach(j=>{setRole(j.id);if(rewards.length!==80||commonPotions.length!==48||!j.brews.every(k=>commonPotions.includes(k))||j.deck.some(k=>!db[k]))throw Error(j.id+':'+rewards.length+','+commonPotions.length)})")
 for pos,role,health in [(4,'Necrobinder',66),(5,'Defect',75),(6,'Fool',77)]:
  e("front(2)")
  tap('#portraits button:nth-child('+str(pos)+')')
  tap('#lobby .primary')
  assert e("selectedRole")==role and e("run.hp")==health and e("run.owned[0]===job().starter&&run.deck.length===10")
  tap('#route button');tap('#options button:last-child')
  e("run.potions=job().brews.slice();current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');fight('NibbitsNormal',false,[...startDeck().slice(selectedRole==='Fool'?-1:-2),...startDeck().slice(0,selectedRole==='Fool'?-1:-2)])");wait()
  print(role,e("[el('profession').textContent,hand,playerState[4],lastFault?.slice?.(0,70)]"),flush=True)
  assert e("hand.length===5&&(!el('profession').hidden||!el('friends').hidden)&&result==='play'"),e('lastFault')
  for width in [320,390]:
   page.set_viewport_size(dict(width=width,height=740))
   assert e("document.documentElement.scrollWidth<=innerWidth&&el('profession').getBoundingClientRect().right<=innerWidth+1")
  if role=='Necrobinder':
   e("drink(0)");tap("#options button");assert e("foes[0][4].includes('DoomPower:33')")
   e("drink(0)");wait();assert e("hand.filter(k=>k==='Soul').length===2")
   e("drink(0)");wait();assert e("el('friends').textContent.includes('16')")
  if role=='Defect':
   e("drink(0)");wait();assert e("playerState[4].includes('FocusPower:2')")
   e("drink(0)");wait();assert e("el('profession').textContent.includes('/5')")
   e("drink(0)");wait();assert e("document.querySelectorAll('.DarkOrb').length===5")
  if role=='Fool':
   e("drink(0)");wait();assert e("playerState[4].includes('AimPower:27')")
   e("drink(0)");wait();assert e("hand.length===8&&hand.slice(-3).every(k=>!!db[plain(k)])")
   e("drink(0)");wait();assert e("hand.includes('Joy')")
  e("quickSL()");wait()
  assert e("run.potions.length===3&&selectedRole===run.role")
  e("act('0,0')");wait()
  if role=='Necrobinder':assert e("el('friends').textContent.includes('6')&&stats[0].startsWith('D:6:12')")
  if role=='Defect':assert e("document.querySelectorAll('.LightningOrb').length===2")
  if role=='Fool':assert e("foes[0][4].includes('ImpaledPower')&&el('profession').textContent.includes('0 / 1')")
  e("act('0,0')");wait()
  e("act('end')");wait()
  assert e("el('turn').textContent.endsWith('2')&&result==='play'"),e('lastFault')
  if role=='Necrobinder':assert e("playerState[0]===66")
  if role=='Defect':assert e("document.querySelectorAll('.LightningOrb').length===1")
 e("fight('NibbitsNormal',true,['WahCho','Coda','WahChoKi','Coda',...Array(7).fill('DefendFool')])");wait()
 e("act('0,0')");wait()
 assert e("document.querySelectorAll('.sung').length===2&&allowed[0]==='1'")
 e("act('1,0')");wait()
 assert e("document.querySelectorAll('.sung').length===3")
 e("setRole('Defect');run.role='Defect';run.owned=['CrackedCore'];run.deck=watchDeck(['GeneticAlgorithm','GeneticAlgorithm',...Array(8).fill('DefendDefect')]);fight('NibbitsNormal',false,run.deck.slice())");wait()
 e("act('0,0')");wait();e("act('dev,win,all')");wait()
 assert e("run.deck[0]==='GeneticAlgorithm~3'&&run.deck[1]==='GeneticAlgorithm'"),e("run.deck")
 e("el('choice').close();fight('NibbitsNormal',false,run.deck.slice())");wait()
 assert e("stats[0]==='B:4:4'&&stats[1]==='B:1:1'"),e("lastFault")
 e("setRole('Necrobinder');run.role='Necrobinder';run.owned=['BoundPhylactery'];run.deck=watchDeck(['ForbiddenGrimoire',...Array(9).fill('DefendNecrobinder')]);fight('NibbitsNormal',false,run.deck.slice())");wait()
 e("act('0,0')");wait();e("act('dev,win,all')");wait()
 tap('#list [data-pos="0"]');tap('#pickCards')
 assert e("run.deck.length===9&&el('choice').open")
 assert not errors,errors
 print('PASS 099')
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
