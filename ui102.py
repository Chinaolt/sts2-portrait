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
  if 'apk' not in sys.argv:page.screenshot(path='../'+name+'102.png')
 e("front(2,3)")
 page.wait_for_selector(".heroPose")
 snap("select")
 tap('#lobby .primary')
 tap('#route button');tap('#options button:last-child')
 def battle(cards,mob='NibbitsNormal'):
  e("current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');fight('"+mob+"',false,["+cards+",...Array(10).fill('DefendNecrobinder')])");wait()
  assert e("result==='play'&&!lastFault"),e("lastFault.slice(0,350)")
 def act(s):
  e("act('"+s+"')");wait()
  assert e("!lastFault"),e('lastFault.slice(0,240)')
 battle("'Orbit','Orbit','DefendRegent','FoolishShot','Zap'")
 act("dev,energy,0,9")
 act("0,0");act("0,0");act("0,0")
 print(e("[el('profession').innerText,el('heroPowers').innerText]"))
 assert e("el('heroPowers').children.length===2&&el('heroPowers').innerText.includes('3/4')&&el('heroPowers').innerText.includes('1/4')")
 act("0,0");act("0,0")
 snap("status")
 def hold(css):
  b=page.locator(css).first.bounding_box()
  page.mouse.move(b['x']+b['width']/2,b['y']+b['height']/2);page.mouse.down();page.wait_for_timeout(580);page.mouse.up()
 hold('#heroPowers .powerChip')
 assert e("el('effects').open")
 hold('#details [data-power=OrbitPower]')
 assert e("el('inspect').open")
 e("el('inspect').close();el('effects').close();world()")
 battle("'Tyranny','StrikeNecrobinder'")
 act("0,0")
 page.emulate_media(reduced_motion='no-preference')
 e("playback.speed=1.5;window.fireSeen=false;new MutationObserver(()=>{if(document.querySelector('.burnLayer'))window.fireSeen=true}).observe(document.body,{childList:true});void act('end')")
 page.wait_for_selector('#pile[open] .tile')
 page.locator('#list .tile').first.tap()
 tap('#pickCards')
 print(e("[window.fireSeen,el('exhaust').textContent,lastFault.slice(0,120)]"))
 assert e("window.fireSeen&&el('exhaust').querySelector('b').textContent==='1'")
 page.emulate_media(reduced_motion='reduce')
 e("world()")
 battle("'StrikeNecrobinder'","TestSubjectBoss")
 for n in [1,2,3]:
  act("dev,hp,1,1")
  if n>1:act("dev,add,StrikeNecrobinder")
  act("0,0" if n==1 else "5,0")
  if n<3:
   assert e("result==='play'")
   act('end')
   assert e("foes[0][2]==="+str((n+1)*100)) or e("Number(foes[0][2])==="+str((n+1)*100))
 assert e("result==='win'")
 assert not errors,errors
 print('PASS 102')
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
