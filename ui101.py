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
 e=page.evaluate
 def snap(name):
  page.wait_for_timeout(350)
  if 'apk' not in sys.argv:page.screenshot(path='../'+name+'101.png')
 e("front(2,3)")
 page.wait_for_selector(".heroPose")
 snap("select")
 tap('#lobby .primary')
 tap('#route button');tap('#options button:last-child')
 e("current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');startEvent('ColorfulPhilosophers')")
 print(e("el('options').innerText"),flush=True)
 assert e("el('options').children.length===3&&!el('options').innerText.includes(roleName())")
 tap('#options button')
 for n in range(3):
  assert e("document.querySelectorAll('.rewardCard[data-rank=\\""+str(n)+"\\"]').length===3")
  tap('.rewardCard' if n!=1 else '#options .secondary')
 e("run.deck=['ByrdonisEgg'];current=Object.keys(nodes).find(k=>nodes[k].type==='RestSite')||run.path[0];campUsed=[];camp()")
 tap('#options button:has-text("孵化")')
 e("campUsed=[];camp()")
 tap('#options button:has-text("强化卡牌")')
 tap('#options button:has-text("异鸟扑击")')
 tap('#options button:has-text("强化并离开")')
 assert e("run.deck[0]==='ByrdSwoop+'")
 def battle(cards,mob='NibbitsNormal'):
  e("current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');fight('"+mob+"',false,["+cards+",...Array(10).fill('DefendNecrobinder')])");wait()
  assert e("result==='play'&&!lastFault"),e("lastFault.slice(0,350)")
 e("run.counts.Byrdpip=5;run.potions=[]")
 battle("'ByrdSwoop+','Alchemize','Splash+'","KaiserCrabBoss")
 snap("crab")
 assert e("document.querySelectorAll('.crabPart').length===2&&document.querySelector('.crabPart').naturalWidth>0")
 e("act('0,0')");wait()
 assert e("run.counts.Byrdpip===6")
 e("act('0,0')");wait()
 print(e("[run.potions,hand,lastFault?.slice(0,150)]"),flush=True)
 assert e("run.potions.length===1&&!!potions[run.potions[0]]")
 e("void act('0,0')")
 page.wait_for_selector('#pile[open] .tile')
 assert e("document.querySelectorAll('#list .tile.plus').length===3")
 next(t for t in page.locator('#list .tile').all() if not t.inner_text().startswith('X')).tap()
 tap('#pickCards')
 print(e("[hand,el('cards').lastElementChild.innerText,lastFault?.slice(0,150)]"),flush=True)
 assert e("hand.at(-1).endsWith('+')&&roleOf(plain(hand.at(-1)))!==selectedRole&&el('cards').lastElementChild.innerText.replace('★','').startsWith('0')")
 e("world();campUsed=[];camp()")
 tap('#options button:has-text("进化异鸟宝宝")')
 assert e("run.deck[0]==='GodByrd+'&&run.relics.includes('小异鸟')")
 battle("'GodByrd+'")
 e("act('0,0')");wait()
 assert e("el('friends').textContent.includes('小异鸟')&&playerState[4].includes('GodByrdPower:40')"),e("[el('friends').innerText,playerState]")
 e("world();run.potions=[]")
 battle("'StrikeNecrobinder'","SoulNexusElite")
 e("act('dev,hp,1,1')");wait()
 e("act('0,0')");wait()
 assert e("result==='win'&&!lastFault"),e("lastFault?.slice(0,300)")
 assert not errors,errors
 print('PASS 101')
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
