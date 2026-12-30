// Web Audio playback is independent of battle simulation, its RNG and animation speed.
const sfx=(()=>{
 let ctx,master,epoch=0,volume=Number(localStorage.getItem("sfxLevel")??60);
 if(!Number.isFinite(volume)||volume<0||volume>100)volume=60;
 let muted=localStorage.getItem("sfxMute")==="1";
 if(location.hostname==="127.0.0.1")try{
  const saved=desktopSlot(undefined,"/sound");
  if(/^(100|\d{1,2}),[01]$/.test(saved)){volume=Number(saved.split(",")[0]);muted=saved.endsWith(",1")}
 }catch{}
 function persist(){
  if(location.hostname==="127.0.0.1")try{desktopSlot(volume+","+(muted?"1":"0"),"/sound")}catch{}
 }
 const cache=new Map(),voices=new Set(),last=new Map(),cycle=new Map();
 const index=Object.keys(soundIndex),norm=s=>s.toLowerCase().replace(/[^a-z0-9]/g,"");
 const aliases={Crusher:"kaisercrablh",Rocket:"kaisercrabrh",KinPriest:"thekin",KinFollower:"kinminion",Twins:"twotailrats",TwigSlimeS:"twigslimes",TwigSlimeM:"twigslime",LeafSlimeS:"leafslime",LeafSlimeM:"leafslime",MysteriousKnight:"flailknight",TheInsatiable:"insatiable",InfestedPrism:"infestedprism",DecimillipedeSegmentFront:"decemillipede",DecimillipedeSegmentMiddle:"decemillipede",DecimillipedeSegmentBack:"decemillipede"};
 function foe(key,action){
  if(!key||key.startsWith("Tide"))return;
  const who=aliases[key]||norm(key).replace(/^(axe|brute|crossbow|assassin|tracker)rubyraider$/,"rubyraiders$1");
  if(key==="Crusher"&&action==="attack")return "kaiser_crab_lh_attack_scissor";
  if(key==="Rocket"&&action==="attack")return "kaiser_crab_rh_v1_attack_missile";
  const match={attack:/attack|_atk|_bite|_slash|_spit|_slam|_beam|_swipe/,cast:/_cast|_hiss|_buff|_debuff|_roar/,hurt:/_hurt/,die:/_die|_explode/}[action];
  return index.find(k=>match.test(k)&&norm(k.replace(/^(?:act\d[b]?|e_a\d)_/,"")).startsWith(who))
 }
 function stop(){
  epoch++;last.clear();
  for(const source of voices)try{source.stop()}catch{}
  voices.clear()
 }
 function update(){
  const off=muted||!volume;
  if(master)master.gain.setTargetAtTime(off?0:volume/100,ctx.currentTime,.01);
  if(off)stop();
  const b=el("soundToggle");
  b.textContent=off?"🔇":"🔊";b.setAttribute("aria-pressed",String(!off));b.title=off?"开启音效":"静音";
  const label=el("soundLabel");if(label)label.textContent="音效音量　"+volume+"%"+(muted?" · 已静音":"");
  if(el("soundMute"))el("soundMute").textContent=off?"开启音效":"静音";
  if(el("soundRange"))el("soundRange").value=volume
 }
 function unlock(){
  if(muted||!volume)return;
  try{
   if(!ctx){
    ctx=new AudioContext({sampleRate:24000});
    master=ctx.createGain();master.gain.value=volume/100;
    const limiter=ctx.createDynamicsCompressor();limiter.threshold.value=-9;limiter.ratio.value=9;
    master.connect(limiter).connect(ctx.destination)
   }
   if(ctx.state!=="running")ctx.resume().catch(()=>{})
  }catch{}
 }
 function load(id){
  const old=cache.get(id);
  if(old){cache.delete(id);cache.set(id,old);return old}
  const task=fetch(artBase+"sfx-"+id+".mp3").then(r=>{if(!r.ok)throw Error(r.status);return r.arrayBuffer()}).then(data=>ctx.decodeAudioData(data)).catch(()=>{cache.delete(id);return null});
  cache.set(id,task);
  if(cache.size>14)cache.delete(cache.keys().next().value);
  return task
 }
 function play(key,level=.62,gap=64){
  const clips=soundIndex[key];
  if(!clips||!ctx||muted||!volume||document.hidden)return;
  const start=performance.now(),serial=epoch;
  if(start-(last.get(key)??-1000)<gap)return;
  last.set(key,start);
  const i=cycle.get(key)||0;cycle.set(key,(i+1)%clips.length);
  const [id,pos,len]=clips[i];
  load(id).then(audio=>{
   if(!audio||epoch!==serial||document.hidden||performance.now()-start>520||ctx.state!=="running")return;
   if(voices.size>=10){const old=voices.values().next().value;old.stop();voices.delete(old)}
   const src=ctx.createBufferSource(),gain=ctx.createGain();
   src.buffer=audio;gain.gain.value=level;
   src.connect(gain).connect(master);voices.add(src);
   src.onended=()=>{voices.delete(src);gain.disconnect();src.disconnect()};
   src.start(0,pos/24000,len/24000)
  }).catch(()=>{})
 }
 function toggle(){
  if(volume===0){volume=60;muted=false}else muted=!muted;
  localStorage.setItem("sfxMute",muted?"1":"0");localStorage.setItem("sfxLevel",volume);
  persist();unlock();update();play("ui_click_layer1_rr1_v1_unm",.52)
 }
 function settings(box){
  const row=document.createElement("div");row.className="soundOptions";
  row.innerHTML='<label id="soundLabel" for="soundRange"></label><input type="range" min="0" max="100" step="5" id="soundRange" aria-label="音效音量"><button id="soundMute"></button>';
  box.append(row);el("soundMute").onclick=toggle;
  el("soundRange").onchange=persist;
  el("soundRange").oninput=e=>{
   volume=Number(e.target.value);muted=false;
   localStorage.setItem("sfxLevel",volume);localStorage.setItem("sfxMute","0");unlock();update();play("card_select",.72,130)
  };
  update()
 }
 const attacks={Ironclad:"ironclad_attack_blade",Silent:"silent_attack_blade",Regent:"regent_attack_magic",Necrobinder:"necrobinder_attack_blade",Defect:"defect_attack_drill",Fool:"fool_shot_bow"};
 const special={Whirlwind:"ironclad_whirlwind",BloodWall:"ironclad_bloodwall",Hellraiser:"ironclad_hellraiser",Shiv:"dagger_throw",DaggerThrow:"dagger_throw",DaggerSpray:"silent_dagger_spray",FanOfKnives:"silent_fanofknives",SovereignBlade:"regent_sovblade_attack_magic",GuidingStar:"regent_guiding_star",Hyperbeam:"defect_hyperbeam",Unleash:"osty_attack_whoosh",Bodyguard:"necrobinder_summon_layer1",Zap:"lightning_orb_channel",Dualcast:"lightning_orb_evoke"};
 function cardPlay(k){
  const id=plain(k),d=card(k),type=d[6]||d[0],text=d[4]||"";
  const orb=Object.entries({闪电:"lightning",冰霜:"frost",黑暗:"dark",等离子:"plasma",玻璃:"glass"}).find(([name])=>text.includes("生成")&&text.includes(name));
  const sound=special[id]||(orb?orb[1]+"_orb_channel":null)||(/铸造/.test(text)?"regent_forge_magic":/召唤.*奥斯提/.test(text)?"necrobinder_summon_layer1":/发射.*箭矢/.test(text)?"fool_shot_bow":type==="攻击"?attacks[selectedRole]:type==="能力"?"ui_gain_power_fire":selectedRole.toLowerCase()+"_cast_whoosh");
  play(soundIndex[sound]?sound:"cardmvmt_a_layer2_play",.64)
 }
 function hit(id,shield,loss,log){
  const hero=id===log.hero;
  const monster=hero?null:foes[foeIds.indexOf(id)]?.[0];
  if(+shield)play(+loss?"block_break_high":"block_hit_low",.7);
  if(+loss){
   play("hitimpact_base_"+(+loss>=18?"heavy":+loss>=7?"medium":"light"),.72,42);
   const hurt=hero?selectedRole.toLowerCase()+"_hurt_"+(+loss>=15?"high":+loss>=7?"mid":"low"):foe(monster,"hurt");
   if(hurt&&soundIndex[hurt])play(hurt,.45,460)
  }
 }
 function enemy(k,intent){
  const atk=intent.includes("Attack");
  if(k==="TestSubject"&&intent==="-"){play("act1_vine_shambler_die_roar",.52);return}
  play(foe(k,atk?"attack":"cast")||(atk?"blunt_attack":intent.includes("Debuff")?"debuff_layer1":intent.includes("Defend")?"block_gain_whoosh":"buff_layer1"),.73)
 }
 function warm(){
  if(!ctx||muted||!volume)return;
  const keys=["enemy_turn","buff_layer1","cardmvmt_a_layer2_todiscard","card_deal","card_exhaust","player_turn","block_gain_hit","hitimpact_base_light",attacks[selectedRole]];
  for(const [key] of foes)keys.push(foe(key,"attack"));
  for(const id of new Set(keys.filter(k=>soundIndex[k]).map(k=>soundIndex[k][0][0])))load(id)
 }
 for(const ev of ["pointerdown","touchend","keydown","click"])document.addEventListener(ev,unlock,true);
 document.addEventListener("click",e=>{
  const btn=e.target.closest("button");
  if(!btn||btn.disabled||btn.closest("#cards,#foes,#soundToggle,#soundMute,#end"))return;
  play(btn.closest("#route")?"ui_map_select":btn.id==="deck"?"ui_deck_open_v1_layer1":"ui_click_layer1_rr1_v1_unm",.34)
 },true);
 document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()});
 el("soundToggle").onclick=toggle;update();
 return {play,enemy,foe,hit,cardPlay,settings,warm,stop}
})();
