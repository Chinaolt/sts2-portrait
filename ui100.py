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
  if 'apk' not in sys.argv:page.screenshot(path='../'+name+'100.png')
 e("front(2,3)")
 page.wait_for_selector(".heroPose")
 snap("select")
 tap('#lobby .primary')
 print(e("Object.fromEntries(Object.entries({card:samples.map(x=>x[5]),relic:Object.keys(relicData),potion:Object.keys(potions),power:Object.keys(powerText),pose:Object.keys(monsterNames),event:Object.keys(events)}).map(([g,keys])=>[g,keys.filter(k=>!artURL(g,k))]))"),flush=True)
 tap('#route button');tap('#options button:last-child')
 e("startEvent('WuppyInTrouble')")
 snap('rescue')
 tap('#options button:first-child')
 e("run.counts.Wuppy=25;run.potions=['BoneBrew','PotOfGhouls','PotionOfDoom'];current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');fight('NibbitsNormal',false,['Bodyguard','Unleash','StrikeNecrobinder','DefendNecrobinder','StrikeNecrobinder',...Array(7).fill('DefendNecrobinder')])");wait()
 print(e("[el('friends').innerText,el('turn').textContent,lastFault?.slice?.(0,150)]"),flush=True)
 snap("battle")
 assert e("el('friends').textContent.includes('25 / 60')&&el('friends').children.length===2")
 assert e("[...document.querySelectorAll('#foes img,#friends img,#cards img,#belt img')].every(i=>i.naturalWidth>0)")
 e("act('0,0')");wait()
 assert e("document.querySelector('[data-pet=Osty]').dataset.hp==='6'")
 e("act('end')");wait()
 assert e("run.counts.Wuppy===19&&el('friends').textContent.includes('19 / 60')")
 tap('[data-pet=Wuppy]');tap('#inspect button')
 e("quickSL()");wait()
 assert e("el('friends').textContent.includes('25 / 60')")
 e("world();shop()")
 snap("market")
 assert e("document.querySelectorAll('.market .cardArt').length===7")
 e("el('choice').close();run.owned.push('PaelsLegion');run.relics.push('异鸟宝宝');run.counts.Byrdpip=2;run.counts.Wuppy=25;current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');fight('NibbitsNormal',false,['ByrdSwoop','DefendNecrobinder',...Array(9).fill('StrikeNecrobinder')])");wait()
 e("act('0,0')");wait();e("act('0,0')");wait()
 page.set_viewport_size(dict(width=320,height=630))
 snap("allies")
 print(e("[el('friends').innerText,el('friends').scrollWidth,el('friends').clientWidth,lastFault?.slice?.(0,120)]"))
 assert e("el('friends').textContent.includes('3/6')&&el('friends').textContent.includes('休眠 2 回合')&&document.documentElement.scrollWidth<=320")
 assert not errors,errors
 print('PASS 100')
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
