// Each response owns one immutable result and one transient display state.
const playback={
 speed:[.5,1,1.5].includes(+localStorage.combatSpeed063)?+localStorage.combatSpeed063:1,
 active:null,
 async run(frame,action){
  if(this.active)throw Error("Playback already active");
  const f=Object.freeze(frame.split("|")),log=traceFor(f);
  const state={units:[playerState.slice(),...foes.map(x=>[+x[1],+x[2],+x[3],0,x[4]])],
   cards:new Map(handIds.map((id,i)=>[id,hand[i]])),energy:playerState[3],
   counts:Object.fromEntries(["draw","discard","exhaust"].map(id=>[id,+el(id).querySelector("b").textContent]))};
  log.positions=new Map([...el('cards').children].map(b=>[b.dataset.uid,b.getBoundingClientRect()]));
  log.stack=[];log.generated=new Set();log.fromDraw=new Set([...combatInventory.keys()].slice(hand.length,hand.length+state.counts.draw));log.piles=pileIndex(f);log.action=action;
  const session=this.active={result:f,state,queue:[],animations:new Set(),trails:[]};
  const enqueue=(name,execute)=>session.queue.push({name,execute});
  const events=items=>{
   for(const step of planActions(items))enqueue(step.kind,()=>performAction(step,state.units,log))
  };
  if(action==="end"&&f[19]){
   let cut=log.before.length;
   while(cut&&log.before[cut-1][0]==="drop")cut--;
   events(log.before.slice(0,cut));
   enqueue("enemyTitle",()=>{log.title=phaseTitle("敌方回合")});
   events(log.before.slice(cut));
   enqueue("enemy",async()=>{await log.title;log.enemy=true;await replay(f[19],state.units,log);
    await Promise.allSettled([...session.trails])})
  }else events(log.before);
  events(log.after);
  const freshCards=[...inventory(f)].filter(([id])=>!combatInventory.has(id));
  if(freshCards.length&&!action.startsWith("dev,down,"))enqueue("create",()=>flyCreated(freshCards.filter(([id])=>!log.generatedIds?.has(id)).map(([id,k])=>["born",k,id]),log));
  const edits=combatChanges(f,action);if(edits.length)enqueue("cardChange",()=>showChanges(edits.filter(([before,after])=>before&&(!after||plain(before)!==plain(after)))));
  enqueue("sync",()=>syncEffects(f,action,state.units,log));
  try{
   for(const step of session.queue){
    session.current=step.name;
    await step.execute()
   }
   await Promise.allSettled([log.title,...session.trails,...[...session.animations].map(a=>a.finished)])
  }finally{
   for(const a of session.animations)a.finish();
   for(const cast of log.stack)cast.node?.remove();
   this.active=null
  }
 },
 trackTrail(promise){this.active.trails.push(promise)},
 track(a){
  const set=this.active?.animations;
  if(set){set.add(a);a.finished.then(()=>set.delete(a),()=>set.delete(a))}
  return a
 },
 move([kind,key,id]){
  const s=this.active.state;
  if(kind==="draw"||kind==="hand")s.cards.set(id,key);
  else s.cards.delete(id);
  const pile={draw:"draw",drop:"discard",burn:"exhaust"}[kind];
  if(pile){

   s.counts[pile]=Math.max(0,s.counts[pile]+(kind==="draw"?-1:1));
   for(const [name,n] of Object.entries(s.counts))el(name).querySelector("b").textContent=n
  }
  drawHand([...s.cards.keys()],[...s.cards.values()])
 }
};
const durationFor=ms=>quietFX()?0:2*ms/playback.speed;
function speedButton(){
 const btn=el("speed");
 document.documentElement.style.setProperty("--pace",2/playback.speed);
 btn.textContent=playback.speed+"×";
 btn.onclick=()=>{
  playback.speed=({1:1.5,1.5:0.5,0.5:1})[playback.speed]||1;
  localStorage.setItem("combatSpeed063",playback.speed);speedButton()
 }
}
speedButton();
function drawHand(ids,keys,final=false,costs=[],gold=[],starFees=[]){
 const box=el("cards"),old=new Map([...box.children].map(b=>[b.dataset.uid,b]));
 if(!box.children.length)box.textContent="";
 keys.forEach((key,i)=>{
  const uid=ids[i],d=card(key).slice();
  let btn=old.get(uid);
  if(btn&&btn.dataset.key!==key){btn.remove();btn=null}
  if(!btn){
   btn=button(box,"",()=>armNode(btn),"card");
   btn.dataset.uid=uid;btn.dataset.key=key;
   longPress(btn,key);bindQuickCard(btn)
  }
  old.delete(uid);btn.dataset.slot=i;
  if(box.children[i]!==btn)box.insertBefore(btn,box.children[i]||null);
  if(!final&&btn.firstChild)return;
  const plus=key.endsWith("+"),id=plain(key);
  const txt={Pyre:"能量 +"+(plus?2:1),MasterOfStrategy:"抽 "+(plus?4:3),BattleTrance:"抽 "+(plus?4:3),Inflame:"力量 "+(plus?3:2),DemonForm:"力量 "+(plus?4:3),Barricade:"留格挡"};
  if(d[3]!=="—"&&costs[i])d[3]=costs[i];
  if(starFees[i]==="X"||Number(starFees[i])>=0)d[8]=starFees[i];
  frame(btn,d,txt[id]||(d[3]==="—"?"不可打出":d[7]||tiers[d[1]]||d[0]));
  if(playerState[4]?.includes("HexPower")&&!["Dazed","Clumsy","AscendersBane"].includes(id)){
   const badge=document.createElement("span");badge.className="hexTag";badge.textContent="虚无";btn.append(badge)
  }
  btn.classList.toggle("sparkSkill",(playerState[4]?.includes("VitalSparkPower")||foes.some(f=>f[4]?.includes("VitalSparkPower")))&&(d[6]||d[0])==="技能");btn.classList.toggle("plus",plus);btn.classList.remove("spent");
  btn.classList.toggle("condition",gold[i]==="1");
  if(gold[i]==="1")btn.setAttribute("aria-label",btn.getAttribute("aria-label")+" · 条件已满足");
  if(d[2].length>3)btn.querySelector("b").style.fontSize="clamp(10px,20cqw,14px)";
  btn.classList.toggle("unplayable",final&&allowed[i]!=="1")
 });
 old.forEach(btn=>btn.remove());layoutHand(-1);if(accepting&&!final){showAim();refreshPending()}
 if(!keys.length&&final)set("cards","手牌已空")
}
