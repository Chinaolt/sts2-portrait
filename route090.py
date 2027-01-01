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
 page.evaluate("run.hp=25;run.deck.push('SpoilsMap');run.potions=['energy'];run.boss='CeremonialBeastBoss'")
 jump("Boss");kill()
 assert page.locator("#options button").count()==1
 tap("#options button")
 assert page.evaluate("isHive()&&run.hp===80&&run.gold===699&&run.deck.length===10&&run.potions.length===1&&run.weak.length===2&&mapLayout(nodes).rows===16")
 page.reload();tap("#lobby .primary")
 assert page.evaluate("isHive()&&!isPort()")
 page.evaluate("run.ancient='Tezcatara';run.boss='KaiserCrabBoss'")
 tap("#route button");tap("#options button")
 assert page.evaluate("has('VeryHotCocoa')")
 page.screenshot(path='hive-mobile.png' if 'apk' in sys.argv else '../hive-map.png')
 for step in range(1,16):
  page.evaluate("()=>{const links=nodes[run.path.at(-1)].links.map(k=>nodes[k]);enter(links.find(n=>['Monster','Elite','RestSite','Shop'].includes(n.type))||links[0])}")
  wait()
  for attempt in range(16):
   if page.evaluate('run.path.length')>step:break
   if page.is_visible("#choice"):
    title=page.locator("#title").inner_text()
    if title=="休息处":tap("#options button:has-text('休息')")
    elif "人形洞穴" in title or "修禅" in title:tap("#options button:enabled")
    else:tap("#options button:enabled:last-of-type")
   else:
    kill()
  assert page.evaluate("run.path.length")==step+1,step
  print("cleared",step+1,flush=True)
 assert page.evaluate("run.finished&&run.hp>0&&run.path.length===16")
 assert not errors,errors
 print("PASS connected 16-room route")
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
