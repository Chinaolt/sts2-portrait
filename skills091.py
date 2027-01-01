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
 page.evaluate("fight('InfestedPrismsElite',true,['DefendIronclad','StrikeIronclad','DefendIronclad','Bash','DefendIronclad'])")
 wait()
 assert page.locator("#cards .sparkSkill").count()==3,page.evaluate("[foes,hand]")
 page.screenshot(path="../spark091.png")
 page.evaluate("world();fight('TunnelerWeak',true,['DefendIronclad','OneTwoPunch','Headbutt','Bash','Anger','StrikeIronclad'])")
 wait()
 for i in range(3):
  page.evaluate("play('0,0')");wait()
 for i in range(2):
  tap("#list button");tap("#pickCards")
 assert page.evaluate("discardKeys.join(',')==='Headbutt'"),page.evaluate("discardKeys")
 print("PASS spark and double headbutt")
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
