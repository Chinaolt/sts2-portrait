// Preserve engine order. Each target participates at most once per strike.
function planActions(events){
 const plan=[];
 for(let i=0;i<events.length;){
  const first=events[i++],kind=first[0],items=[first],seen=new Set([first[1]]);
  while(events[i]?.[0]===kind){
   if(kind==="hit"){if(seen.has(events[i][1]))break;seen.add(events[i][1])}
   else if(!["drop","burn","born"].includes(kind))break;
   items.push(events[i++])
  }
  plan.push({kind,items})
 }
 // Merge only the generation and exhaustion of this cast, never adjacent casts.
 for(let i=0;i<plan.length-1;i++){
  const a=plan[i],b=plan[i+1],c=plan[i+2];
  if(a.kind==="born"&&b.kind==="finish"&&c?.kind==="burn"&&b.items[0][3]==="Exhaust"&&c.items.some(x=>x[2]===b.items[0][2])){
   plan.splice(i,3,{kind:"exchange",items:[a,b,c]})
  }else if((a.kind==="burn"&&b.kind==="born")||(a.kind==="born"&&b.kind==="burn")){
   plan.splice(i,2,{kind:"exchange",items:[a,b]})
  }
 }
 return plan
}
function pileIndex(f){
 const ids=[...inventory(f).keys()],out=new Map();
 for(const [i,pile] of ["hand","draw","discard","exhaust"].entries())
  for(const id of ids.splice(0,split(f[i+7]).length))out.set(id,pile);
 return out
}
async function animateEvents(events,units,log){
 for(const step of planActions(events))await performAction(step,units,log)
}
function countPile(pile,n){
 playback.active.state.counts[pile]=Math.max(0,n);
 el(pile).querySelector("b").textContent=Math.max(0,n)
}
async function shuffleMotion(){
 const counts=playback.active.state.counts;
 if(!counts.discard)return;
 sfx.play("cardmvmt_a_layer2_discardtodraw");set("message","洗牌");
 if(!quietFX()){
  const [x,y]=center(el("discard")),[tx,ty]=center(el("draw"));
  for(let i=0;i<Math.min(4,counts.discard);i++){
   floating("flyingCard reshuffle","↻",x-27,y-36,[{transform:"scale(.5)"},{transform:"translate("+(tx-x)/2+"px,-59px) rotate(-20deg)"},{transform:"translate("+(tx-x)+"px,"+(ty-y)+"px) scale(.45)"}],305);
   await wait(45)
  }
  await wait(280)
 }
 countPile("draw",counts.draw+counts.discard);countPile("discard",0)
}
function unitNode(id,log){
 return id===log.hero?el("self"):el("foes").children[foeIds.indexOf(id)]
}
async function tween(node,frames,ms){
 if(!node||quietFX())return;
 await playback.track(node.animate(frames,{duration:durationFor(ms),easing:"ease-in-out"})).finished
}
async function startCard(item,log){
 const [,key,id,auto,target]=item,prev=log.stack.at(-1);
 sfx.cardPlay(key);
 const slot=el("cards").querySelector('[data-uid="'+id+'"]');
 if(slot)(log.positions??=new Map()).set(id,slot.getBoundingClientRect());
 const fromExhaust=!slot&&auto==="1"&&key.startsWith("HowlFromBeyond")&&log.action==="end"&&!prev;
 const src=slot||el(fromExhaust?"exhaust":"draw"),[x,y]=center(src);
 if(fromExhaust)countPile("exhaust",playback.active.state.counts.exhaust-1);
 const cast={key,id,target,round:0,auto:auto==="1"};
 log.stack.push(cast);
 prev?.node?.classList.add("waiting");
 const trigger=cast.auto&&log.lastDraw===id&&playback.active.state.units[0][4].includes("HellraiserPower");
 const reason=fromExhaust?"消耗堆":trigger?"地狱狂徒":prev?cn(prev.key):log.action==="end"&&playerState[4].includes("StampedePower")?"惊逃":"";
 set("message",(cast.auto?(reason?reason+" · ":"")+"自动打出 ":"打出 ")+cn(key));
 if(trigger)await tween(document.querySelector('[data-power="HellraiserPower"]'),[{filter:"brightness(1)"},{filter:"brightness(2.6)",transform:"scale(1.18)"},{filter:"brightness(1)"}],125);
 if(!quietFX()){
  const node=cast.node=document.createElement("div");
  node.className="castCard";node.dataset.uid=id;node.dataset.auto=auto;
  frame(node,card(key),cast.auto?"自动打出":"打出");
  document.body.append(node);
  const arena=el("foes").getBoundingClientRect();
  const space=arena.height-Math.max(0,...[...el("foes").children].map(n=>n.offsetHeight))-16;
  if(space<95)node.classList.add("compact");
  node.style.top=(arena.bottom-node.offsetHeight/2-4)+"px";
  const [cx,cy]=center(node);
  slot?.classList.add("spent");
  await tween(node,[{transform:"translate("+(x-cx)+"px,"+(y-cy)+"px) scale(.65)"},{transform:"translate(0,0) scale(1)"}],155)
 }
 playback.move(item);
 if(cast.auto&&!slot&&playback.active.state.counts.draw>0&&log.fromDraw.has(id))countPile("draw",playback.active.state.counts.draw-1);
 if(target&&cast.auto&&!quietFX()&&unitNode(target,log)){
  const [a,b]=center(cast.node),[tx,ty]=center(unitNode(target,log));
  const ray=document.createElement("div");ray.className="aimRay";
  ray.style.cssText="left:"+a+"px;top:"+b+"px;width:"+Math.hypot(tx-a,ty-b)+"px;rotate:"+Math.atan2(ty-b,tx-a)+"rad";
  document.body.append(ray);
  try{await tween(unitNode(target,log),[{filter:"brightness(1)"},{filter:"brightness(2)",outline:"3px solid #ffdc84"},{filter:"brightness(1)"}],185)}finally{ray.remove()}
 }
}
async function finishCard(item,log){
 const [,key,id,pile,last]=item,cast=log.stack.pop();
 if(!cast)return;
 const dest=last==="1"?({Discard:"discard",Draw:"draw",Hand:"cards"})[pile]:null;
 try{
  if(dest==="discard"&&cast.node){
   const origin=center(cast.node);
   await tween(cast.node,[{transform:"scale(1)"},{transform:"scale(.1)",opacity:0}],85);
   playback.trackTrail(flareTrail(document.body,origin,center(el(dest)),415))
  }else if(dest&&cast.node){
   const [x,y]=center(cast.node),[tx,ty]=center(el(dest));
   await tween(cast.node,[{transform:"none"},{transform:"translate("+(tx-x)+"px,"+(ty-y)+"px) scale(.19)",opacity:0}],195)
  }else if(!dest)await tween(cast.node,[{opacity:1},{opacity:0,transform:"scale(.72)"}],120);
  if(dest==="cards")playback.move(["hand",key,id]);
  else if(dest)countPile(dest,playback.active.state.counts[dest]+1)
 }finally{cast.node?.remove();log.stack.at(-1)?.node?.classList.remove("waiting")}
}
function showStatus(item,units,log){
 const [,id,key,delta]=item,i=id===log.hero?0:foeIds.indexOf(id)+1;
 if(!i&&id!==log.hero)return;
 const old=units[i],node=unitNode(id,log);if(!old||!node)return;
 const powers=new Map(split(old[4]?.replaceAll(";",",")).map(x=>x.split(":")));
 const amount=Number(powers.get(key)||0)+Number(delta);
 if(amount)powers.set(key,amount);else powers.delete(key);
 const raw=[...powers].map(pair=>pair.join(":")).join(",");
 sfx.play(key==="DoomPower"?"doom_apply":+delta<0||/Weak|Vulnerable|Frail|Poison|Constrict|Hex|NoDraw/.test(key)?"debuff_layer1":"buff_layer1",.44,210);
 impact(node,false,old[4],raw);old[4]=raw;
 const row=statusRow(raw,i?"敌方 · "+node.querySelector("strong").textContent:"我方 · "+roleName());
 if(i)node.querySelector(".statusRow")?.replaceWith(row);
 else{row.id="heroPowers";el("heroPowers")?.replaceWith(row)}
}
async function performAction({kind,items},units,log){
 const item=items[0],[,key,id]=kind==='exchange'?[]:item,s=playback.active.state,cast=log.stack.at(-1);


 if(kind==="turn"){
  log.title=phaseTitle("玩家回合",item[3]);log.enemy=false;s.energy=+key;units[0][2]=+id;
  set("energy","能量 "+key+"/"+playback.active.result[18]);heroBar(playerState[0],playerState[1],id);
  set("turn",el("turn").textContent.replace(/回合 \d+/,"回合 "+item[3]));return
 }
 if(kind==="balance"){s.energy=Number(key);set("energy","能量 "+s.energy+"/"+playback.active.result[18]);return}
 if(kind==="energy"){s.energy=Math.max(0,s.energy-Number(key));set("energy","能量 "+s.energy+"/"+el("energy").textContent.split("/").at(-1));return}
 if(kind==="status"){showStatus(item,units,log);await wait(260);return}
 if(kind==="block"){
  sfx.play("block_gain_hit",.59,95);
  const i=key===log.hero?0:foeIds.indexOf(key)+1;
  if(!i&&key!==log.hero)return;
  const old=units[i];old[2]+=Number(id);
  if(!i)heroBar(...old);
  else unitNode(key,log).querySelector(".lifeBar").outerHTML=lifeBar(...old);
  await wait(100);return
 }
 if(kind==="shuffle")return shuffleMotion();
 if(kind==="play"){await log.title;await startCard(item,log);log.lastDraw=null;return}
 if(kind==="finish")return finishCard(item,log);
 if(kind==="hit"){
  const round=cast?++cast.round:1;
  if(cast)set("message",cn(cast.key)+(plain(cast.key)==="Shiv"&&items.length>1?" · 刀扇命中 "+items.length+" 名敌人":" · 第 "+round+" 击"));
  const spin=cast&&plain(cast.key)==="Whirlwind";
  if(spin&&!quietFX()){
   const [x,y]=center(el("foes"));
   floating("windSweep","",x,y,[{transform:"translate(-85%,-50%) scaleX(.25)",opacity:0},{opacity:1,offset:.28},{transform:"translate(-15%,-50%) scaleX(1.2)",opacity:0}],245)
  }
  for(const hit of items)hitMotion(hit,units,log,round);
  await wait(spin?150:195);return
 }
 if(kind==="exchange"){
  await Promise.all(items.map(step=>step.kind==="born"?flyCreated(step.items,log,true):performAction(step,units,log)));
  return
 }
 if(kind==="born"){sfx.play("cardmvmt_slide",.45);return flyCreated(items,log)}
 if(kind==="draw"){
  sfx.play("card_deal",.37,76);
  if(!s.counts.draw&&s.counts.discard)await shuffleMotion();
  set("message","抽牌 · "+cn(key));log.lastDraw=id;
  if(!quietFX()){cardMotion(item,log);await wait(190)}
  playback.move(item);log.fromDraw.delete(id);
  await wait(35);return
 }
 if(kind==="burn"||kind==="drop"){
  sfx.play(kind==="burn"?"card_exhaust":"cardmvmt_a_layer2_todiscard",.5,105);
  set("message",(kind==="burn"?"消耗":"弃牌")+" × "+items.length+"　"+items.map(e=>cn(e[1])).join("、"));
  if(!quietFX()){
   if(kind==="burn"){
    void burnGroup(items,log).catch(console.error);
    if(log.action==="end"&&log.after.includes(item))await wait(320)
   }
   else{for(const e of items){cardMotion(e,log);await wait(54)}await wait(300)}
  }
  for(const e of items)playback.move(e)
 }
}


async function dealOpening(frame,initial){
 const f=frame.split("|"),ids=split(f[26]);
 if(!ids.length){await phaseTitle("战斗开始");await phaseTitle("玩家回合",f[0]);return}
 const cards=[...el("cards").children],left=split(f[8]).length;
 cards.forEach(b=>b.style.visibility="hidden");
 const drawn=new Set(split(initial.split("|")[24],"/").filter(x=>x.startsWith("draw:")).map(x=>x.split(":")[2]));
 let remaining=ids.filter(id=>drawn.has(id)).length;
 el("draw").querySelector("b").textContent=left+remaining;
 try{
  await phaseTitle("战斗开始");
  const added=await flyOpening(frame,initial);
  const title=phaseTitle("玩家回合",f[0]);
  for(const [i,b] of cards.entries()){
   const fromDraw=drawn.has(ids[i]);
   if(added.has(ids[i])){b.style.visibility='';if(fromDraw)el('draw').querySelector('b').textContent=left+--remaining;continue}
   const [x,y]=center(el("draw")),[tx,ty]=center(b);
   el("draw").querySelector("b").textContent=left+(fromDraw?--remaining:remaining);
   b.style.visibility="";sfx.play("card_deal",.36,80);
   await tween(b,[{opacity:0,transform:"translate("+(x-tx)+"px,"+(y-ty)+"px) scale(.32)"},{opacity:1,transform:"none"}],110)
  }
  await title
 }finally{cards.forEach(b=>b.style.visibility="")}
}
