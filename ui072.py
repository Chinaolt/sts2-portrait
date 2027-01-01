from playwright.sync_api import sync_playwright
from pathlib import Path
import subprocess,sys,os
os.chdir(Path(__file__).resolve().parent/'Lite')
s=subprocess.Popen([sys.executable,'server.py','--test'],stdout=subprocess.PIPE,text=True)
try:
 url=s.stdout.readline().strip()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel="msedge",headless=True)
  page=browser.new_page(viewport={"width":360,"height":740},has_touch=True)
  page.on('pageerror',lambda e:print('ERR',e))
  page.on('console',lambda m:print(m.text) if m.type=="error" else None)
  page.set_default_timeout(30000)
  page.goto(url);page.evaluate("if(!el('lobby').hidden){el('lobby').hidden=true;fresh()}")
  def tap(sel):
   page.locator(sel).first.tap()
   page.wait_for_function("!busy")
  page.locator("#route button").first.wait_for()
  errors=[]
  page.on("pageerror",lambda e:errors.append(str(e)))
  page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
  tap("#route button");tap("#options button:last-child")
  def fight(deck):
   page.evaluate("d=>fight('NibbitsNormal',true,d)",deck+['Bash']*5)
   page.wait_for_function('!busy')
  def card(name):
   return page.locator('#cards [data-key="'+name+'"]:not(.reserved)').first
  def air():
   box=page.locator('#foes').bounding_box()
   page.touchscreen.tap(box['x']+3,box['y']+box['height']-6)
  page.evaluate("run.owned.push('Whetstone','MoltenEgg','HappyFlower','PenNib','LavaLamp','GamblingChip','OldCoin','Vajra','SilverCrucible','Anchor');relicStrip()")
  assert page.evaluate('el("trinkets").scrollWidth>el("trinkets").clientWidth')
  b=page.locator('#trinkets button').first.bounding_box()
  page.mouse.move(b['x']+15,b['y']+12);page.mouse.down();page.wait_for_timeout(530);page.mouse.up()
  assert page.locator('#inspect').is_visible()
  tap('#inspect button')
  page.evaluate("run.owned=['BurningBlood','Whetstone','MoltenEgg','HappyFlower','PenNib']")
  fight(['TwinStrike','DefendIronclad','StrikeIronclad','DefendIronclad','Bash'])
  page.evaluate("playback.speed=.5")
  card('TwinStrike').tap();page.locator('.foe').first.tap()
  card('DefendIronclad').tap();air()
  card('StrikeIronclad').tap();page.locator('.foe').last.tap()
  print('queue',page.evaluate('[busy,pending,aimed]'),flush=True)
  print(page.evaluate("[hand,castingId,playerState]"),flush=True)
  assert page.locator('#pending .queued').count()==2
  page.screenshot(path='../quick072.png')
  page.locator('#pending .queued').last.tap()
  assert page.evaluate("pending.length===1&&!handButton('3').classList.contains('reserved')")
  card('StrikeIronclad').tap();page.locator('.foe').last.tap()
  page.wait_for_function("!busy")
  assert page.evaluate("hand.length===2&&playerState[2]===5&&playerState[3]===0&&!pending.length")
  page.evaluate("playback.speed=1.5")
  print("PASS FIFO",flush=True)
  fight(['DefendIronclad','Inflame','TwinStrike','Anger','Bash'])
  b=card('DefendIronclad').bounding_box();page.mouse.move(b['x']+20,b['y']+24);page.mouse.down();page.mouse.move(90,200,steps=7);page.mouse.up()
  page.wait_for_function("!busy")
  assert page.evaluate("playerState[2]===5")
  card("Inflame").tap();page.locator(".foe").last.tap();page.wait_for_function("!busy")
  assert page.evaluate("playerState[4].includes('StrengthPower')")
  print("PASS air",flush=True)
  page.evaluate("world();findRelic=()=>has('OldCoin')?!has('Anchor')?'Anchor':'MoltenEgg':'OldCoin';current=Object.keys(nodes).find(k=>nodes[k].type==='Elite');reward()")
  page.screenshot(path='../loot072.png')
  assert page.locator('.lootRow').count()>=3
  gold=page.evaluate('run.gold');tap('.lootRow');assert page.evaluate('run.gold')>gold
  tap('.lootRow');tap('#options button:first-child')
  page.evaluate('changeTail')
  assert page.evaluate('run.owned.length')==6
  tap('.lootRow:has-text("卡牌奖励")');tap('#options .secondary');tap('#options button:last-child')
  page.evaluate("enter(Object.values(nodes).find(n=>n.type==='Treasure'))")
  page.screenshot(path='../chest072.png')
  tap('#options button:first-of-type')
  page.wait_for_timeout(600);page.screenshot(path='../opened072.png')
  assert page.locator('.chestArt.opened .relicIcon').count()==1
  tap('#options button:first-of-type')
  assert page.evaluate('run.owned.length')==7
  page.evaluate("world();run.owned.push('SilverCrucible');run.silver=3;current=Object.keys(nodes).find(k=>nodes[k].type==='Monster');reward()")
  tap('#options button:last-child')
  assert page.evaluate('run.silver===2')
  assert not errors,errors
  print("PASS relic strip, loot and chest")
  browser.close()
finally:
 subprocess.run(["taskkill","/PID",str(s.pid),"/T","/F"],capture_output=True)
