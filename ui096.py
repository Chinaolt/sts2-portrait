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
 tap('#portraits button:nth-child(2)')
 e=page.evaluate
 for w,h in [(320,630),(390,844),(430,932)]:
  page.set_viewport_size(dict(width=w,height=h))
  assert e("document.documentElement.scrollWidth<=innerWidth&&el('portraits').scrollWidth<=el('portraits').clientWidth+1")
 tap('#lobby .primary')
 print(e("[selectedRole,run.hp,run.deck.length,run.owned,rewards.length,commonPotions.length]"),flush=True)
 assert e("isSilent()&&run.hp===70&&run.deck.length===12&&run.owned.includes('RingOfTheSnake')&&rewards.every(d=>hunterKeys.includes(d[5]))&&commonPotions.length===48&&commonPotions.includes('CunningPotion')&&!commonPotions.includes('BloodPotion')")
 tap('#route button');tap('#options button:last-child')
 e("run.potions=['PoisonPotion','GhostInAJar','CunningPotion']")
 tap('#route button')
 assert e("hand.length===7"),e('lastFault')
 for w,h in [(320,630),(390,844),(430,932)]:
  page.set_viewport_size(dict(width=w,height=h))
  assert e("document.documentElement.scrollWidth<=innerWidth&&el('cards').getBoundingClientRect().right<=innerWidth+1"),w
 e("drink(0)");tap("#options button");assert e("foes[0][4].includes('PoisonPower')")
 e("drink(0)");wait();assert e("playerState[4].includes('IntangiblePower')")
 e("drink(0)");wait();assert e("hand.filter(k=>k==='Shiv+').length===3")
 e("quickSL()");wait()
 assert e("hand.length===7&&isSilent()&&run.potions.length===3")
 e("fight('NibbitsNormal',true,['Acrobatics','Survivor','Neutralize','DefendSilent','StrikeSilent','Tactician','Reflex','Anger','StrikeSilent'])");wait()
 e("act('0,0');void 0")
 page.wait_for_selector("#pile[open]")
 assert page.locator('#list .tile').count()==7
 tapChoice=page.locator('#list [data-pos="4"]')
 tapChoice.tap();tap('#pickCards')
 assert e("playerState[3]===3&&discardKeys.includes('Tactician')"),e('lastFault')
 assert e("Object.keys(ancientGifts).every(k=>{const groups=Array.from({length:12},()=>rollAncient(k));return groups.every(g=>new Set(g).size===3)&&new Set(groups.map(g=>g.join())).size>1})")
 e("fight('NibbitsNormal',true,['ToolsOfTheTrade','StrikeSilent','DefendSilent','DefendSilent','DefendSilent','Tactician',...Array(6).fill('DefendSilent')])");wait()
 e("act('0,0')");wait()
 e("act('end');void 0")
 page.wait_for_selector("#pile[open]")
 page.locator('#list [data-pos="0"]').tap();tap('#pickCards')
 assert e("playerState[3]===4&&discardKeys.includes('Tactician')"),e('lastFault')
 e("sandbox=false;beginHive()");wait()
 tap("#route button")
 assert e("run.ancientChoices.length===3")
 old=e("run.ancientChoices")
 e("el('choice').close();quickSL()");wait()
 assert e("run.ancientChoices")==old
 assert not errors,errors
 print('PASS 096')
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
