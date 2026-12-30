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
 for i in range(10):tap("#ascent button:last-child")
 tap('#lobby button:has-text("测试 A10")')
 e=page.evaluate
 print(e("[asc(),slots(),run.deck.length,run.removal,commonPotions.length]"))
 assert e("asc()===10&&slots()===2&&run.deck.includes('AscendersBane')&&run.removal===100&&commonPotions.length===48")
 tap("#route button");tap("#options button:last-child")
 assert e('''()=>{
  const rand=gameRandom;
  try{
   gameRandom=()=>.45;
   if(afterFight("Monster")||run.potionOdds!==50||!afterFight("Monster")||run.potionOdds!==40||!afterFight("Elite")||run.potionOdds!==30)return false;
   run.potionOdds=40;
   for(const [roll,rank] of [[.649,0],[.65,1],[.899,1],[.9,2]]){gameRandom=()=>roll;if(potions[rollPotion()][2]!==rank)return false}
   run.rare=-5;gameRandom=()=>.8;drops("Monster");if(run.rare!==-3.5)return false;
   drops("Shop",5);if(run.rare!==-3.5)return false;
   run.act=3;gameRandom=()=>.1;const c=drops("Monster",1)[0];
   return c.natural&&prepareOffer([c]).keys[0].endsWith("+")
  }finally{gameRandom=rand;run.rare=-5;run.act=1}
 }''')
 e("shop()");assert e("el('options').querySelectorAll('.ware').length===14&&el('options').children.length===2")
 e("el('choice').close();run.potions=['EnergyPotion','FirePotion']")
 tap("#route button")
 assert e("result==='play'"),e("lastFault")
 e("drink(0)");wait();assert e("playerState[3]===5"),e("lastFault")
 e("drink(0)");wait()
 if page.locator('#choice[open]').count():tap("#options button")
 assert e("!run.potions.length")
 e("quickSL()");wait()
 assert e("asc()===10&&run.potions.length===2&&playerState[3]===3")
 e("grant('Glitter',()=>{});void 0")
 assert e("[1,2,3].every(()=>prepareOffer(drops('Monster')).keys.every(k=>k.includes('@Glam')))")
 e("fight('KnightsElite',true,['StrikeIronclad@Glam',...Array(11).fill('DefendIronclad')])");wait()
 hp=e("+foes[0][1]");e("act('0,0')");wait();assert e("+foes[0][1]")==hp-12
 e("act('end')");wait()
 assert e("playerState[4].includes('HexPower')&&document.querySelectorAll('#cards .hexTag').length===5")
 e("act('end')");wait()
 assert e("el('exhaust').querySelector('b').textContent==='5'")
 e("sandbox=false;run.hp=30;beginHive()");wait()
 tap("#route button")
 assert e("run.hp===70"),e("run.hp")
 e("el('choice').close();beginGlory()");wait()
 assert e("new Set(Object.values(nodes).filter(n=>n.type==='Boss').map(n=>n.boss)).size===2"),e("el('body').textContent")
 jump("Boss");kill()
 assert e("!run.finished")
 tap("#route button");kill()
 assert e("run.finished")
 assert not errors,errors
 print("PASS 095")
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
