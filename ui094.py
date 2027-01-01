from pathlib import Path
import sys,textwrap
body="""
 page.goto(url)
 def wait():page.wait_for_function("!busy")
 def tap(sel):
  print(sel,flush=True);page.locator(sel).first.tap();wait()
 page.set_default_timeout(40000)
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
  tap("#options button:last-child")
 tap("#lobby .primary");assert not page.is_checked("#original")
 tap("[data-act=underdocks]")
 page.screenshot(path="dock-start-mobile.png" if "apk" in sys.argv else "../dock-start.png")
 tap("#lobby .primary");tap("#lobby .primary")
 assert page.evaluate("isDocks()&&run.weak.length===3&&run.normal.length===10&&run.elites.length===3&&run.boss in underdocks.BossEncounters")
 tap("#route button");assert "暗港" in page.locator("#options button:last-child").inner_text()
 tap("#options button:last-child")
 def preview():
  snap="JSON.stringify([run,current,randomState,el('options').innerHTML])"
  before=page.evaluate(snap)
  tap(".routeLink")
  assert page.evaluate("document.querySelectorAll('.routePaper button').length===Object.keys(nodes).length&&!!document.querySelector('.routePaper .here')&&document.querySelector('.routeScroll').clientHeight>100")
  tap(".routeHead button")
  assert page.evaluate(snap)==before
 def room(js):
  page.evaluate("el('choice').close();current=Object.values(nodes).find(n=>n.type==='Unknown').id;"+js)
 room("startEvent('Trial')")
 def hold(sel):
  b=page.locator(sel).first.bounding_box()
  page.mouse.move(b['x']+22,b['y']+16);page.mouse.down();page.wait_for_timeout(600);page.mouse.up()
 assert page.evaluate("references('将一张小刀加入手牌')[0][5]==='Shiv'&&references('加入2张晕眩')[0][5]==='Dazed'")
 before=page.evaluate("run.deck.length")
 hold("#options button")
 print(page.locator("#inspect").text_content())
 assert page.locator("#inspect .refGrid .frame").count()==2
 assert page.evaluate("run.deck.length")==before
 tap("#inspect button")
 room("fight('NibbitsNormal',true,['BurningPact','HowlFromBeyond','Anger','Anger','DefendIronclad','DefendIronclad','DefendIronclad'])")
 wait();hold("#cards .card:nth-child(2)")
 assert '消耗' in page.inner_text('#related')
 tap('#focus button')
 def act(cmd):
  page.evaluate("act("+repr(cmd)+")");wait()
 act('0,0,0');act('end')
 assert page.evaluate("foes.every(x=>+x[1]===+x[2]-18)")
 room("fight('NibbitsWeak',true,['Cascade','Anger','Anger','Anger','Anger','StrikeIronclad','Anger','Anger'])")
 wait();page.evaluate("window.removed094=[];const orig094=showChanges;showChanges=a=>{removed094.push(...a.filter(x=>!x[1]));return orig094(a)};void 0")
 act('dev,hp,1,1');act('0,0')
 assert page.evaluate("result==='win'&&!removed094.length")
 room("fight('BattlewornDummyEventV1Encounter',false,['Anger','Anger','Anger','Anger','Anger'])")
 wait()
 for i in range(3):act('end')
 assert '未获得奖励' in page.inner_text('#body'),page.inner_text('#body')
 room("fight('BattlewornDummyEventV1Encounter',false,['Anger','Anger','Anger','Anger','Anger'])")
 wait();act('dev,hp,1,1');act('0,0')
 assert '领取训练奖励' in page.inner_text('#body')
 assert not errors,errors
 print('PASS 094')
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
