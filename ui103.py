from pathlib import Path
import sys,textwrap
body='''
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
 page.evaluate("""() => {
  window.played=[];
  const proto=AudioBufferSourceNode.prototype,base=proto.start;
  proto.start=function(when,pos,dur){
   const data=this.buffer.getChannelData(0),rate=this.buffer.sampleRate;
   let peak=0;for(let n=Math.round(pos*rate);n<Math.min(data.length,Math.floor((pos+dur)*rate));n+=7)peak=Math.max(peak,Math.abs(data[n]));
   const name=Object.keys(soundIndex).filter(k=>soundIndex[k].some(([,a,b])=>a===Math.round(pos*24000)&&b===Math.round(dur*24000)));
   played.push([name.join('/'),peak,this.context.state]);return base.apply(this,arguments)
  }
 }""")
 tap('#lobby button:has-text("设置")')
 page.locator('#soundRange').fill('45')
 page.wait_for_timeout(390)
 if 'apk' not in sys.argv:page.screenshot(path='../volume103.png')
 tap('#soundMute')
 assert page.evaluate("localStorage.sfxMute==='1'")
 tap('#soundMute')
 tap('#lobby button:has-text("返回")')
 tap("#lobby .primary");assert not page.is_checked("#original")
 tap("[data-act=underdocks]")
 tap("#lobby .primary")
 e=page.evaluate
 def snap(name):
  page.wait_for_timeout(350)
  if 'apk' not in sys.argv:page.screenshot(path='../'+name+'103.png')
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
 battle("'StrikeNecrobinder','DefendNecrobinder','DefendNecrobinder'")
 page.wait_for_timeout(450)
 act("0,0");act("0,0")
 page.wait_for_timeout(300)
 snap("audio")
 act('end')
 page.wait_for_timeout(650)
 print(e('played.map(x=>x[0])'),flush=True)
 assert e("played.every(x=>x[1]>.0001&&x[2]==='running')")
 for key in ['battle_start_1','necrobinder_attack_blade','block_gain_hit','nibbit_attack','card_deal']:
  assert e("played.some(x=>x[0].includes('"+key+"'))"),key
 tap('#soundToggle')
 n=e('played.length')
 e("sfx.play('card_select')")
 page.wait_for_timeout(330)
 assert e('played.length')==n
 tap('#soundToggle')
 page.set_viewport_size(dict(width=320,height=630))
 assert e('document.documentElement.scrollWidth<=320')
 snap("narrow")
 assert e("sfx.foe('Crusher','attack')==='kaiser_crab_lh_attack_scissor'&&sfx.foe('Rocket','attack')==='kaiser_crab_rh_v1_attack_missile'")
 if 'apk' not in sys.argv:assert e("desktopSlot(undefined,'/sound')==='45,0'")
 print(e("""async()=>{
  const ctx=new AudioContext({sampleRate:24000}),all=Object.values(soundIndex).flat();
  let n=0;
  for(const id of new Set(all.map(x=>x[0]))){
   const r=await fetch(artBase+'sfx-'+id+'.mp3');
   if(!r.ok||!r.headers.get('content-type').includes('audio/mpeg'))throw Error('Bad mime '+id);
   const b=await ctx.decodeAudioData(await r.arrayBuffer()),a=b.getChannelData(0);
   for(const [bank,pos,len] of all)if(id===bank){
    if(pos+len>a.length)throw Error('Truncated '+id);
    let peak=0;for(let j=pos;j<pos+len;j+=9)peak=Math.max(peak,Math.abs(a[j]));
    if(peak<.001)throw Error('Empty '+id+'@'+pos);n++
   }
  }
  await ctx.close();return n
 }"""))
 assert not errors,errors
 print("PASS 103")
 browser.close()
'''
if 'apk' in sys.argv:
 s=Path("apk_test.py").read_text(encoding="utf8").split(" src=Path")[0]
 exec(s+' url="https://portrait.invalid/index.html"\n'+body)
else:
 s=Path("ui073.py").read_text(encoding="utf8").split("  page.goto(url)")[0]
 exec(s+textwrap.indent(body," ")+"\nfinally:\n subprocess.run(['taskkill','/PID',str(s.pid),'/T','/F'],capture_output=True)")
