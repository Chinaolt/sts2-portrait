from pathlib import Path
import sys,textwrap
body="""
 page.goto(url)
 def wait():page.wait_for_function("!busy")
 def tap(sel):
  page.locator(sel).first.tap();wait()
 tap("#lobby .primary");tap("#lobby .primary");tap("#lobby .primary")
 tap("#route button");tap("#options button:last-child")
 page.evaluate("run.potions=['block','energy'];current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');fight('NibbitsWeak',false,['Unmovable','IronWave+','Breakthrough','Bash','DefendIronclad',...basic])")
 wait()
 state="JSON.stringify([hand,run.potions,run.counts,foes,playerState,[...combatInventory],battleStart.seed])"
 first=page.evaluate(state)
 def action(cmd):page.evaluate("c=>act(c)",cmd)
 def line():
  tap("#belt button");tap("#inspect button")
  action('dev,energy,0,6');action('0,0');action('dev,VulnerablePower,1,2')
  page.evaluate("select(0);numbers(0)")
  print(page.locator('#message').inner_text(),page.locator('#heroPowers').inner_text(),flush=True)
  assert page.locator('#message .gain').all_text_contents()==['14','10']
  page.evaluate("select(1);numbers(0)")
  assert page.locator('#message .gain').all_text_contents()==['13']
  assert page.locator('#cards .card:nth-child(2) .gain').inner_text()=='13'
  page.screenshot(path='../'+('phone075' if 'apk' in sys.argv else 'pc075')+'.png')
  page.emulate_media(reduced_motion="reduce")
  for _ in range(3):action('end')
  page.emulate_media(reduced_motion="no-preference")
  return page.evaluate(state)
 second=line()
 tap('#cycle button:has-text("快速 SL")')
 assert page.evaluate(state)==first
 assert line()==second
 page.reload();tap('#lobby button:has-text("继续战斗")')
 assert page.evaluate(state)==first
 page.evaluate("window.popups=0;const ob=new MutationObserver(ms=>{if(el('changeStage'))popups++});ob.observe(document.body,{childList:true})")
 action("dev,up,3");assert page.evaluate("hand[3]==='Bash+'&&!!document.querySelector('#cards .forgeStar')")
 action("dev,down,3");assert page.evaluate("hand[3]==='Bash'&&popups===0&&!!document.querySelector('#cards .forgeStar')")
 page.evaluate("()=>{post=async()=>{throw Error('test075')}}")
 action("end");tap('#options button:has-text("报告错误日志")')
 with page.expect_download() as dl:tap('#options button:has-text("导出")')
 assert 'test075' in dl.value.path().read_text(encoding='utf8')
 print('PASS previews, opening, potion restore, turn replay, reload, hand FX, log')
 browser.close()
"""
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
