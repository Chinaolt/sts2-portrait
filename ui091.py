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
 tap("#lobby .primary");tap("#lobby .primary")
 assert not page.evaluate("run.original")
 tap("#lab");assert not page.is_visible("#jumpPort");tap("#jumpRoom");tap("#route button")
 assert page.locator("#paper button:disabled").count()
 page.evaluate("run.hp=25;run.deck.push('SpoilsMap');run.potions=['energy'];run.boss='CeremonialBeastBoss'")
 jump("Boss");kill()
 assert page.locator("#options button").count()==1
 tap("#options button")
 assert page.evaluate("isHive()&&run.hp===31&&run.gold===699&&run.deck.length===10&&run.potions.length===1&&run.weak.length===2&&mapLayout(nodes).rows===16")
 page.reload();tap("#lobby .primary")
 assert page.evaluate("isHive()&&!isPort()")
 page.evaluate("run.ancient='Tezcatara';run.boss='KaiserCrabBoss'")
 tap("#route button");tap("#options button")
 assert page.evaluate("has('VeryHotCocoa')&&run.hp===80")
 page.screenshot(path='hive-mobile.png' if 'apk' in sys.argv else '../hive-map.png')
 tap("#route button")
 assert page.evaluate("playerState[3]===7"),page.evaluate("[playerState,lastFault]")
 tap("#end");tap("#cycle .devopen:nth-child(2)");wait()
 assert page.evaluate("playerState[3]===7")
 kill()
 jump("Elite");kill()
 jump("Boss")
 assert page.evaluate("foes.length===2"),page.evaluate("[lastFault,foes]")
 page.screenshot(path="hive-crab-mobile.png" if 'apk' in sys.argv else "../hive-crab.png")
 page.evaluate("act('dev,block,1,20')")
 page.evaluate("act('dev,block,0,15')")
 assert page.locator(".guarded").count()==2
 page.screenshot(path="../guard091.png")
 tap("#end");kill()
 tap("#options button")
 assert page.evaluate("isGlory()&&mapLayout(nodes).rows===15")
 page.reload();tap("#lobby .primary")
 tap("#route button");tap("#options button:last-child")
 jump("Boss");kill()
 assert page.evaluate("run.finished")
 tap("#options button")
 assert not errors,errors
 print("PASS hive map, legacy transition, save, ancient, SL, elite and boss")
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
