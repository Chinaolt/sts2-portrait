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
  tap("#options button:first-child")
 tap("#lobby .primary");assert not page.is_checked("#original")
 tap("#lobby .primary");tap("#lobby .primary")
 assert not page.evaluate("run.original")
 tap("#lab");assert not page.is_visible("#jumpPort");tap("#jumpRoom");tap("#route button")
 assert page.locator("#paper button:disabled").count()
 tap("#lab");tap("#jumpHive");tap("#options button")
 assert page.evaluate("isHive()")
 def event(key,idx=0):
  page.evaluate("k=>{current=Object.keys(nodes).find(id=>nodes[id].type==='Unknown')||Object.keys(nodes)[0];run.gold=500;startEvent(k)}",key)
  assert page.locator("#title").inner_text().startswith("？"),key
  tap(f"#options button:nth-child({idx+1})")
  print(key,flush=True)
 event("Amalgamator");assert page.evaluate("run.deck.includes('UltimateStrike')")
 event("Bugslayer");assert page.evaluate("run.deck.includes('Exterminate')")
 event("InfestedAutomaton");event("ColorfulPhilosophers")
 event("ColossalFlower",1);tap("#options button:last-child");tap("#options button:last-child")
 assert page.evaluate("has('PollinousCore')")
 event("SpiritGrafter");event("LostWisp")
 event("TheLanternKey",1);assert page.evaluate("run.gold===600")
 event("ZenWeaver");assert page.evaluate("run.deck.includes('Enlightenment')")
 event("FieldOfManSizedHoles",1);tap("#list button");assert page.locator("#pickCards").is_disabled()
 tap("#list button:nth-child(2)");tap("#pickCards")
 assert page.evaluate("run.deck.includes('Normality')")
 event("TheLanternKey");kill()
 assert page.evaluate("run.deck.includes('LanternKey')")
 assert not errors,errors
 print("PASS 10 events, knight and card removal")
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
