from pathlib import Path
import sys,textwrap
body="""
 page.goto(url)
 def wait():page.wait_for_function("!busy")
 def tap(sel):
  page.locator(sel).first.tap();wait()
 tap("#lobby .primary");page.locator("#original").check();tap("#lobby .primary");tap("#lobby .primary")
 tap("#route button");tap("#options button:last-child")
 errors=[]
 page.on("pageerror",lambda e:errors.append(str(e)))
 page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
 page.emulate_media(reduced_motion='reduce')
 page.evaluate("current=Object.keys(nodes).find(k=>nodes[k].type==='Boss');run.path=Array(16).fill('0_0');run.hp=17;run.potions=['energy'];run.deck=watchDeck([...Array(10).fill('Bludgeon'),'SpoilsMap']);battleStart={};reward()")
 tap("#options button:last-child");tap("#options button:last-child")
 assert page.evaluate("run.act===2&&run.deck.length===10&&run.hp===80&&run.gold===699&&run.potions[0]==='energy'")
 page.reload();tap('#lobby button:has-text("继续第二幕")')
 tap("#route button");tap("#options button:last-child")
 page.screenshot(path='../port080.png' if 'apk' not in sys.argv else 'apkPort080.png')
 for step in range(1,17):
  page.evaluate("()=>{const links=nodes[run.path.at(-1)].links.map(id=>nodes[id]);enter(links.find(n=>n.type==='Monster'||n.type==='Elite')||links[0])}")
  wait()
  for i in range(24):
   if page.evaluate("run.path.length")>step:break
   if page.locator("#choice").is_visible():
    t=page.locator("#title").inner_text()
    if "未能" in t:raise Exception(page.evaluate("lastFault"))
    if t=="休息处":tap("#options button:has-text('休息')")
    elif "宝箱" in t:tap('#options button:last-of-type')
    else:tap('#options button:enabled:last-of-type')
   else:
    if step==1 and i==0:
     page.evaluate("act('end')")
     page.evaluate("quickSL()");wait()
    if step==16 and i==0:page.screenshot(path='../boss080.png')
    page.evaluate("act('dev,hp,1,1')");page.evaluate("act('dev,energy,0,5')");page.evaluate("act(hand.indexOf('Bludgeon')+',0')")
  print('room',step+1,page.evaluate('[run.path.length, currentMob, el("title").innerText]'),flush=True)
  assert page.evaluate('run.path.length')==step+1
 assert page.evaluate("run.finished&&run.hp>0")
 assert not errors,errors
 print("PASS both acts")
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
