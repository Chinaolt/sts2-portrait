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
 def snap(name):
  page.wait_for_timeout(350)
  if 'apk' not in sys.argv:page.screenshot(path='../'+name+'102.png')
 e("front(2,3)")
 page.wait_for_selector(".heroPose")
 snap("select")
 tap('#lobby .primary')
 tap('#route button');tap('#options button:last-child')
 def battle(cards,mob='NibbitsNormal'):
  e("current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');fight('"+mob+"',false,["+cards+",...Array(10).fill('DefendNecrobinder')])");wait()
  assert e("result==='play'&&!lastFault"),e("lastFault.slice(0,350)")
 def act(s):
  e("act('"+s+"')");wait()
  assert e("!lastFault"),e('lastFault.slice(0,240)')
 e("run.deck=['StrikeNecrobinder@Sharp','StrikeNecrobinder','StrikeNecrobinder','DefendNecrobinder','Unleash'];startEvent('Amalgamator')")
 assert e("!!el('eventBar')&&el('eventBar').textContent.includes('金币')")
 tap('#options button')
 assert e("el('list').children.length===3")
 tap('#list button:nth-child(2)');tap('#list button:nth-child(3)');tap('#pickCards')
 assert e("run.deck.includes('StrikeNecrobinder@Sharp')&&run.deck.includes('UltimateStrike')")
 e("run.owned.push('Toolbox','StoneCracker');current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');fight('NibbitsNormal',false,['PhotonCut',...Array(12).fill('DefendNecrobinder')])")
 page.wait_for_selector('#pile[open]')
 print(e("el('pile').innerText.slice(0,75)"))
 page.locator('#closePile').tap()
 page.wait_for_function("el('list').children.length===3")
 page.locator('#list button').first.tap();tap('#pickCards')
 assert e("hand.length===6"),e("lastFault||hand")
 count=7 if e("hand[0].endsWith('+')") else 6
 e("void act('0,0')")
 page.wait_for_selector('#pile[open]')
 assert e("el('list').children.length")==count,e("el('pile').innerText")
 page.locator('#list button').first.tap();tap('#pickCards')
 assert e("hand.length")==count-1
 e("world();run.owned=['WhisperingEarring']")
 battle("'StrikeNecrobinder'")
 assert e("el('turn').textContent.includes('2')"),e("el('turn').textContent")
 e("world();run.owned=['BoundPhylactery']")
 battle("'StrikeNecrobinder'","TestSubjectBoss")
 for n in [1,2,3]:
  act("dev,hp,1,1")
  if n>1:act("dev,add,StrikeNecrobinder")
  act("0,0" if n==1 else "5,0")
  if n<3:
   assert e("result==='play'")
   act('end')
   assert e("el('foes').querySelector('.foePic').src.includes('testsubject"+str(n+1)+"')"),e("el('foes').querySelector('.foePic').src")
   assert e("foes[0][2]==="+str((n+1)*100)) or e("Number(foes[0][2])==="+str((n+1)*100))
 assert e("result==='win'")
 e("el('choice').close();world();run.deck=watchDeck(['Bash','DefendIronclad','SpoilsMap','LanternKey']);run.owned=['BurningBlood'];startEvent('SunkenStatue')")
 tap('#options button:last-child')
 assert e("has('SwordOfStone')")
 assert e("Array.from({length:20},()=>rollAncient('Orobas')).every(a=>a.filter(k=>['TouchOfOrobas','ArchaicTooth'].includes(k)).length===1)")
 e("run.deck.shift();grant('DingyRug',()=>{})")
 assert e("rollAncient('Orobas').includes('TouchOfOrobas')&&Array.from({length:10},()=>drops('Boss')).flat().some(d=>d[0]==='无色')")
 e("grant('TouchOfOrobas',()=>{});run.finished=false;run.act=1;beginHive()")
 wait()
 assert e("has('BlackBlood')&&Object.values(nodes).some(x=>x.spoils===600)&&Object.values(nodes).some(x=>x.history)"),e("el('body').innerText")
 e("enter(Object.values(nodes).find(x=>x.history),true)")
 tap('#options button:first-child')
 assert e("has('HistoryCourse')&&!run.deck.includes('LanternKey')")
 e("beginGlory()")
 wait()
 assert e("run.act===3&&!run.deck.includes('SpoilsMap')&&!Object.values(nodes).some(x=>x.spoils||x.history)")
 assert not errors,errors
 print('PASS 104')
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
