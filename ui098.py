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
 tap('#portraits button:nth-child(3)')
 e=page.evaluate
 for w,h in [(320,630),(390,844),(430,932)]:
  page.set_viewport_size(dict(width=w,height=h))
  assert e("document.documentElement.scrollWidth<=innerWidth")
 tap('#lobby .primary')
 print(e("[selectedRole,run.hp,run.deck.length,run.owned,rewards.length,commonPotions.length]"),flush=True)
 assert e("isRegent()&&run.hp===75&&run.deck.length===10&&run.owned.includes('DivineRight')&&rewards.length===80&&rewards.every(d=>regentKeys.includes(d[5]))&&commonPotions.length===48&&commonPotions.includes('StarPotion')&&!commonPotions.includes('CunningPotion')")
 tap('#route button');tap('#options button:last-child')
 e("run.gold=1500;run.potions=[]")
 jump('Shop')
 for w,h in [(320,630),(390,844),(430,932)]:
  page.set_viewport_size(dict(width=w,height=h))
  page.wait_for_timeout(100)
  assert e("el('choice').scrollWidth<=el('choice').clientWidth+1&&document.querySelectorAll('.market .frame').length===7&&document.querySelectorAll('.ware').length===14")
  if w==390 and 'apk' not in sys.argv:page.screenshot(path='../market098.png')
 tap('#choice .routeLink');tap('.routeHead button')
 tap(".market .stockRelic");tap("#inspect .secondary")
 assert e("run.gold===1500")
 tap(".market .half");tap("#inspect .primary")
 assert e("run.deck.length===11&&run.gold<1500")
 tap(".market .stockPotion");tap("#inspect .primary")
 assert e("run.potions.length===1")
 tap(".market .purge");tap('#closePile')
 assert e("run.deck.length===11")
 tap(".market .purge");tap('#list [data-pos="0"]');tap('#pickCards')
 assert e("run.deck.length===10")
 e("el('choice').close();run.max=900;run.hp=900;run.deck=Array(15).fill('DefendRegent');fight('KnowledgeDemonBoss',false)");wait()
 for i in range(9):
  e("act('end');void 0")
  if i%4==0:
   page.wait_for_selector("dialog.knowledge[open]")
   if i==0 and 'apk' not in sys.argv:page.screenshot(path='../curse098.png')
   k=['MindRot','Sloth','WasteAway'][i//4]
   tap('[data-curse="'+k+'"]')
   assert e("playerState[4].includes('"+k+"Power')"),e('lastFault')
  else:wait()
 assert e("hand.length===4&&playerState[3]===2")
 assert not errors,errors
 print('PASS 098')
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
