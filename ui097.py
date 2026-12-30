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
 e("run.potions=['StarPotion','KingsCourage','CosmicConcoction']")
 tap('#route button')
 assert e("hand.length===5&&el('stars').textContent==='★ 3'"),e('lastFault')
 e("drink(0)");wait();assert e("el('stars').textContent==='★ 6'")
 e("drink(0)");wait();assert e("hand.includes('SovereignBlade')&&stats[hand.indexOf('SovereignBlade')].startsWith('D:25:')")
 e("drink(0)");wait();assert e("hand.length===9&&hand.slice(-3).every(k=>k.endsWith('+')&&card(k)[4]!=='未收录')"),e("hand")
 e("quickSL()");wait()
 assert e("hand.length===5&&isRegent()&&run.potions.length===3&&el('stars').textContent==='★ 3'")
 e("fight('NibbitsNormal',true,['Venerate','FallingStar','Bulwark','Stardust','DefendRegent',...Array(6).fill('DefendRegent')])");wait()
 assert e("el('cards').querySelectorAll('.starCard').length===2")
 e("act('0,0')");wait()
 assert e("el('stars').textContent==='★ 2'&&allowed[0]==='1'")
 e("act('0,0')");wait()
 assert e("el('stars').textContent==='★ 0'&&playerState[3]===2")
 e("act('0,0')");wait()
 assert e("hand.includes('SovereignBlade')")
 e("act('end')");wait()
 assert e("hand.includes('SovereignBlade')")
 e("fight('NibbitsNormal',true,['Begone','Venerate','StrikeRegent','Glimmer','DefendRegent',...Array(9).fill('DefendRegent')])");wait()
 for pos in (1,0):
  e("act('0,0');void 0" if pos else "act('2,0');void 0")
  page.wait_for_selector("#pile[open]")
  page.locator('#list [data-pos="'+str(pos)+'"]').tap();tap('#pickCards')
  assert e("hand.includes('MinionStrike')"),e('lastFault')
 assert e("!hand.includes('Venerate')")
 e("fight('NibbitsNormal',true,['Tyranny','DefendRegent','DefendRegent','DefendRegent','DefendRegent','Venerate',...Array(7).fill('DefendRegent')])");wait()
 e("act('0,0')");wait()
 e("act('end');void 0")
 page.wait_for_selector("#pile[open]")
 page.locator('#list [data-pos="0"]').tap();tap('#pickCards')
 assert e("hand.length===5&&!hand.includes('Venerate')")
 e("fight('NibbitsNormal',true,['SeekingEdge','Venerate','StrikeRegent','DefendRegent','DefendRegent',...Array(9).fill('DefendRegent')])");wait()
 e("act('dev,stars,0,8')");wait()
 assert e("el('stars').textContent==='★ 8'"),e("lastFault")
 e("act('0,0')");wait()
 assert e("hand[4]==='SovereignBlade'&&!attack(hand[4])")
 e("act('4,0')");wait()
 assert e("foes.every(f=>+f[2]-f[1]===17)")
 e("fight('NibbitsNormal',true,['VoidForm',...Array(14).fill('DefendRegent')])");wait()
 e("act('0,0')");wait()
 assert e("playerState[4].includes('VoidFormPower')&&el('turn').textContent.includes('回合 2')")
 assert not errors,errors
 print('PASS 097')
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
