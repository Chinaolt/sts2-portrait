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
 page.screenshot(path="dock-map-mobile.png" if "apk" in sys.argv else "../dock-map.png")
 tap("#route button")
 assert page.evaluate("currentMob in underdocks.WeakEncounters")
 old=page.evaluate("[currentMob,hand]")
 page.reload();tap("#lobby .primary")
 assert page.evaluate("[currentMob,hand]")==old
 tap("#end");kill()
 jump("Elite");assert page.evaluate("currentMob in underdocks.EliteEncounters")
 kill()
 jump("Boss");assert page.evaluate("currentMob in underdocks.BossEncounters")
 tap("#end");kill()
 assert "暗港" in page.locator("#title").inner_text()
 tap("#options button")
 assert page.evaluate("isHive()&&run.firstAct==='underdocks'")
 page.reload();tap("#lobby .primary")
 assert page.evaluate("isHive()&&run.firstAct==='underdocks'")
 assert not errors,errors
 print("PASS docks to hive")
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
