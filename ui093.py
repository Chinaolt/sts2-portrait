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
 room("startEvent('BrainLeech')")
 preview();tap("#options button")
 assert page.locator(".rewardCard").count()==3
 print("colorless",page.evaluate('samples.filter(c=>c[0]==="无色").length'))
 preview();tap("#options .secondary")
 room("startEvent('ColorfulPhilosophers')")
 before=page.evaluate("run.deck.length")
 tap("#options button")
 for i in range(3):
  assert page.locator('.rewardCard[data-rank="'+str(i)+'"]').count()==3
  tap(".rewardCard" if i==1 else "#options .secondary")
 assert page.evaluate("run.deck.length")==before+1
 room("shop()");preview()
 for m,h in [(80,30),(103,40),(120,115)]:
  room(f"run.max={m};run.hp={h};campUsed=[];camp()")
  tap('#options button:has-text("休息")')
  assert page.evaluate("run.hp")==min(m,h+m*30//100)
 room("battleStart={};lootPanel('Monster',20,null,()=>{})")
 preview();tap(".lootRow");preview()
 room("fight('NibbitsNormal',true,['Offering','Anger','Anger','Anger','Anger','Stomp','DefendIronclad','DefendIronclad'])")
 wait();page.evaluate("act('0,0')");wait()
 assert '5/3' in page.inner_text("#energy"),page.inner_text("#energy")
 for width,height in [(320,640),(412,915),(360,740)]:
  page.set_viewport_size(dict(width=width,height=height))
  page.wait_for_timeout(200)
  box=page.locator('#cards .card').first.bounding_box()
  page.mouse.move(box["x"]+8,box["y"]+box["height"]*.5)
  page.mouse.down();page.mouse.move(width//2,height*.3,steps=4)
  assert page.locator("#arrow").is_visible(),(width,height)
  page.mouse.move(width//2,height-2);page.mouse.up()
 page.evaluate("act('dev,ThornsPower,0,15')");wait()
 page.evaluate("act('dev,hp,1,1')");wait()
 page.evaluate("window.phases=[];const oldDefeat093=defeat,oldTitle093=phaseTitle;defeat=n=>{phases.push('dead');return oldDefeat093(n)};phaseTitle=(...a)=>{phases.push(a[0]);return oldTitle093(...a)}")
 page.evaluate("act('end')");wait()
 phases=page.evaluate("phases")
 assert phases.index('dead')<phases.index('玩家回合'),phases
 assert not errors,errors
 print("PASS 093 routes, events, rest, loot, energy")
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
