from pathlib import Path
import sys,textwrap
body="""
 page.goto(url)
 def wait():page.wait_for_function("!busy")
 def tap(sel):
  page.locator(sel).first.tap();wait()
 page.set_default_timeout(10000)
 page.emulate_media(reduced_motion="reduce")
 errors=[]
 page.on("pageerror",lambda e:errors.append(str(e)))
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
 page.evaluate("run.flights=2")
 jump("Elite");kill()
 assert page.evaluate("run.path.length===1")
 jump("Boss");kill()
 assert page.evaluate("run.finished&&run.flights===2")
 tap("#options button");tap("#new");tap("#options button")
 tap('#lobby button:has-text("设置")');tap("#original");page.reload()
 tap("#lobby .primary");assert page.is_checked("#original")
 tap("#lobby .primary");tap("#lobby .primary")
 jump("Boss");kill();tap("#options button")
 assert page.evaluate("run.act===2")
 jump("Boss");kill()
 assert page.evaluate("run.finished")
 assert not errors,errors
 print("PASS settings, map jumps, kills, both endings")
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
