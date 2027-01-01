const changes={
 StrikeIronclad:[1,"造成 9 点伤害。"],DefendIronclad:[1,"获得 8 点格挡。"],Bash:[2,"造成 10 点伤害，施加 3 层易伤。"],
 Anger:[0,"造成 8 点伤害，并复制一张到弃牌堆。"],Feed:[1,"造成 12 点伤害。斩杀时永久增加 4 点最大生命。消耗。"],
 Bludgeon:[3,"造成 42 点伤害。"],PommelStrike:[1,"造成 10 点伤害，抽 2 张牌。"],
 ShrugItOff:[1,"获得 11 点格挡，抽 1 张牌。"],Impervious:[2,"获得 40 点格挡。消耗。"],BattleTrance:[0,"抽 4 张牌。此后本回合不能再抽牌。"],
 DemonForm:[3,"你的每个回合开始时，获得 4 点力量。"],Barricade:[2,"你的回合开始时保留格挡。"],Inflame:[1,"获得 3 点力量。"],
 Pyre:[2,"每回合开始时多获得 2 点能量。"],Clash:[0,"手牌全为攻击牌时可打出，造成 18 点伤害。"],
 MasterOfStrategy:[0,"抽 4 张牌。消耗。"],FlashOfSteel:[0,"造成 8 点伤害，抽 1 张牌。"],Shiv:[0,"造成 6 点伤害。消耗。"]
};
Object.assign(changes,upgrades);
function upgraded(k){
 if(!k?.endsWith("+"))return;
 const id=k.slice(0,-1),d=card(id),v=changes[plain(id)];if(!v||!d)return;
 return [d[0],d[1],d[2]+"+",v[0],v[1],k,d[6],d[7]]
}
const canUpgrade=k=>!!k&&!k.endsWith("+")&&!!changes[plain(k)];
function smith(){
 const options=run.deck.map((k,i)=>[k,i]).filter(([k])=>canUpgrade(k)).map(([k,i])=>[
  (i+1)+" · "+cn(k)+" → "+cn(k+"+")+"　"+card(k+"+")[3]+" 费\n"+card(k+"+")[4],
  ()=>menu("确认强化 "+cn(k)+"？","原牌　"+card(k)[3]+" 费　"+card(k)[4]+"\n强化　"+card(k+"+")[3]+" 费　"+card(k+"+")[4],[["强化并离开",()=>{run.deck[i]=k+"+";campDone("smith")},"primary"],["重选",smith]])]);
 menu("锻造","本次可永久强化一张。",options.concat([["返回休息处",camp]]))
}
let stats=[],playerState=[];
function numbers(target){
 const selected=hand[chosen];
 document.querySelectorAll(".card").forEach((b,i)=>{
  const row=stats[i];if(!row||row==="-")return;
  const [kind,base,...vals]=row.split(":"),v=kind==="B"||target<0?vals.at(-1):vals[target];
  if(v===undefined)return;
  const label=kind==="B"?"格挡":"伤害";
  const text=card(hand[i])[4],printed=text.match(new RegExp("(\\d+)\\s*点"+label));
  const baseline=printed?Number(printed[1]):Number(base);
  const style=+v>baseline?"gain":+v<baseline?"cut":"";
  const value='<span class="'+style+'">'+Number(v)+'</span>';
  b.querySelector("small").innerHTML=label+" "+value+(plain(hand[i])==="EvilEye"&&b.classList.contains("condition")?"×2":"");
  if(chosen===i){
   const targetName=target>=0&&kind==="D"?String.fromCharCode(65+target)+" · ":"";
   const hint=allowed[i]==="1"?targetName+cn(selected):"不可打出 · "+cn(selected);
   const desc=card(selected)[4].replace(/\d+(?= 点(伤害|格挡))/,value);
   el("message").innerHTML=hint+"　"+desc;
  }
 })
}
function bindDrag(btn){
 let index;
 let start=null,drag=false,aim=null,ignore=0;
 btn.addEventListener("click",e=>{if(performance.now()<ignore){e.stopImmediatePropagation();e.preventDefault()}},true);
 btn.onpointerdown=e=>{
  index=+btn.dataset.slot;
  if(!e.isPrimary||busy||e.button!==0||allowed[index]!=="1")return;
  const r=btn.getBoundingClientRect();start={x:e.clientX,y:e.clientY,sx:r.left+r.width/2,sy:r.top+8};drag=false;btn.setPointerCapture(e.pointerId)
 };
 function point(e){
  const hit=document.elementFromPoint(e.clientX,e.clientY)?.closest(".foe,#self");
  aim=hit&&!hit.disabled?hit:null;
  document.querySelectorAll(".onTarget").forEach(n=>n.classList.remove("onTarget"));
  if(aim)aim.classList.add("onTarget");
  numbers(aim?.classList.contains("foe")?+aim.dataset.index:-1);
  el("arrow").removeAttribute("hidden");
  el("curve").setAttribute("d","M"+start.sx+" "+start.sy+" Q"+start.sx+" "+(e.clientY+start.sy)*.5+" "+e.clientX+" "+e.clientY)
 }
 btn.onpointermove=e=>{
  if(!start||!e.isPrimary||btn.held)return;
  if(!drag&&Math.hypot(e.clientX-start.x,e.clientY-start.y)<9)return;
  if(!drag){if(chosen!==index)select(index);drag=true}
  point(e)
 };
 function end(e,cancel){
  if(btn.held){start=null;return}
  if(!start)return;
  if(drag){
   if(!cancel)point(e);ignore=performance.now()+330;
   el("arrow").setAttribute("hidden","");aim?.classList.remove("onTarget");
   if(!cancel&&aim&&aim.matches(attack(hand[index])?".foe":"#self"))play(index+","+(aim.dataset.index||0));else select(-1)
  }
  start=null;drag=false;aim=null
 }
 btn.onpointerup=e=>end(e,false);btn.onpointercancel=e=>end(e,true);btn.onlostpointercapture=e=>end(e,true)
}
const wait=ms=>new Promise(resolve=>setTimeout(resolve,durationFor(ms)));
async function replay(sequence,previous,log){
 if(!sequence)return;
 const originals=[...document.querySelectorAll(".foe")];
 const order=log.order.map(id=>foeIds.indexOf(id));
 const enemies=order.map(i=>originals[i]),targets=[el("self"),...enemies];
 const state=[previous[0],...order.map(i=>previous[i+1])];
 const prior=el("fight").inert;el("fight").inert=true;
 try{
 for(const item of split(sequence,"/")){
  const [actor,intent,steps]=item.split("!"),source=enemies[+actor];if(actor==="-1"){
   const [hp,block]=steps.slice(2).split("~").map(Number),old=state[0];
   set("message",(intent==="Constrict"?"紧缠":"回合结束")+" · 格挡抵消 "+Math.max(0,old[2]-block)+" · 损失 "+Math.max(0,old[0]-hp)+" 生命");
   set("hero","生命 "+hp+"/"+old[1]);set("shield","格挡 "+block);
   impact(el("self"),hp<old[0]||block<old[2],old[4],steps.split("~")[2]);old[0]=hp;old[2]=block;old[4]=steps.split("~")[2];await wait(820);el("self").classList.remove("hitNow");continue
  }
  if(!source)continue;
  const who=String.fromCharCode(65+order[+actor])+" "+source.querySelector("strong").textContent;
  source.classList.add("acting");set("message",who+" · "+intentText(intent));
  await wait(300);
  const events=log.actors[actor]||[];
  await animateEvents(events,previous,log);
  let hit=events.some(a=>a[0]==="hit");
  for(const diff of split(steps)){
   const [id,raw]=diff.split("="),t=targets[id];if(!t)continue;
   const [hp,block,power]=raw.split("~"),old=state[id];
   const damaged=+hp<old[0]||+block<old[2]&&intent.includes("Attack");
   hit=hit||id==="0"&&damaged;
   if(id==="0"){set("hero","生命 "+hp+"/"+old[1]);set("shield","格挡 "+block)}
   else{t.querySelector("meter").value=hp;t.querySelector("small").textContent=hp+" / "+old[1]+(+block?"　格挡 "+block:"")}
   if(power!==old[4]||+block>old[2])t.classList.add("spellNow");
   impact(t,damaged,old[4],power);
   Object.assign(old,[+hp,old[1],+block,0,power])
  }
  if(!hit&&intent.includes("Attack"))el("self").classList.add("hitNow");
  if(!steps&&!intent.includes("Attack"))source.classList.add("spellNow");
  await wait(480);
  targets.forEach(n=>n.classList.remove("hitNow","spellNow","acting"))
 }
 }finally{el("fight").inert=prior}
}
const props={hp:"当前生命",max:"生命上限",block:"格挡",energy:"能量",StrengthPower:"力量",DexterityPower:"敏捷",VulnerablePower:"易伤",WeakPower:"虚弱",FrailPower:"脆弱",ArtifactPower:"人工制品",BarricadePower:"壁垒",DemonFormPower:"恶魔形态",PyrePower:"薪火之源",NoDrawPower:"无法抽牌"};
function listOptions(id,values,prefer){
 const node=el(id);node.replaceChildren();
 for(const [key,label] of values)node.add(new Option(label,key));
 if(values.some(x=>String(x[0])===String(prefer)))node.value=prefer
}
const val=id=>el(id).value;
function inFight(){return !el("fight").hidden}
function holder(){return val("zone")==="hand"?hand:run.deck}
let editIndex=0;
function editList(){
 const list=holder();editIndex=Math.max(0,Math.min(list.length-1,editIndex));
 el("printCard").disabled=list.length>=(val("zone")==="hand"?10:70);
 editButtons()
}
function editButtons(){
 const list=holder(),k=list[editIndex];
 el("up").disabled=!canUpgrade(k);el("down").disabled=!k?.endsWith("+");
 el("browseEdit").disabled=!k;set("browseEdit",k?"选择已有卡牌 · "+cn(k):"暂无卡牌");
 el("delete").disabled=!k||val("zone")==="deck"&&list.length<=1;
 set("devInfo",(val("zone")==="hand"?"手牌变动仅限本场，手牌上限 10 张。":"牌组变动永久保存，从下场战斗生效。")+"\n"+(k?card(k)[4]:""))
}
function showDevTab(statsTab){
 el("devCards").hidden=statsTab;el("devStats").hidden=!statsTab;
 el("editCards").classList.toggle("active",!statsTab);el("editStats").classList.toggle("active",statsTab);
 if(statsTab)propList();else editList()
}
function propList(){
 const enemy=+val("subject")>0;
 listOptions("prop",Object.entries(props).filter(([key])=>!inFight()?["hp","max"].includes(key):!enemy||!["energy","PyrePower","NoDrawPower","BarricadePower","DemonFormPower"].includes(key)),val("prop"));readProp()
}
function readProp(){
 const id=+val("subject"),k=val("prop"),f=foes[id-1];
 const a=!inFight()?[run.hp,run.max,0,0,""]:id===0?playerState:[+f[1],+f[2],+f[3],0,f[4]];
 const current={hp:a[0],max:a[1],block:a[2],energy:a[3]}[k]??Object.fromEntries(a[4].split(/[,;]/).map(x=>x.split(":")))[k]??0;
 el("value").min=["hp","max"].includes(k)?1:0;el("value").max=k==="hp"?a[1]:1000;
 el("value").value=current;
 set("devInfo","当前"+props[k]+"　"+current+"\n"+(k.endsWith("Power")?"填 0 移除状态。施加减益会受人工制品影响。":"设置绝对值。当前生命不能超过生命上限。"))
}
function developer(reopen=false){
 if(busy||!run)return;
 const fighting=inFight();
 listOptions("zone",fighting?[["hand","当前手牌"],...sandbox?[]:[["deck","永久牌组"]]]:[["deck","永久牌组"]],reopen===true?val("zone"):undefined);

 listOptions("subject",[[0,"我方 · 铁甲战士"],...(fighting?foes.map((f,i)=>[i+1,String.fromCharCode(65+i)+" · "+monsterNames[f[0]]]):[])],reopen===true?val("subject"):0);
 el("practice").hidden=fighting;showDevTab(reopen===true&&!el("devStats").hidden);
 if(!el("dev").open)el("dev").showModal()
}
el("editCards").onclick=()=>showDevTab(false);el("editStats").onclick=()=>showDevTab(true);
el("subject").onchange=propList;el("prop").onchange=readProp;
el("zone").onchange=editList;
el("practice").onclick=()=>{el("dev").close();trials()};
async function devCommand(cmd){
 el("dev").close();await act("dev,"+cmd);
 if(!el("choice").open&&result==="play")developer(true)
}
el("printCard").onclick=()=>deckView(Object.keys(db),"开发者 · 印卡",{hint:"选择要添加的牌",pick:([i])=>{modifyCard("add",Object.keys(db)[i])}});
el("browseEdit").onclick=()=>deckView(holder(),"开发者 · 选择卡牌",{pick:([i])=>{editIndex=i;editButtons()}});
el("delete").onclick=()=>deckView(holder(),"开发者 · 删除卡牌",{hint:"选择要删除的牌",confirm:"确认删除",pick:([i])=>{editIndex=i;modifyCard("delete")}});
for(const op of ["up","down"])el(op).onclick=()=>modifyCard(op);
function modifyCard(op,key){
 const i=editIndex,list=holder();
 if(val("zone")==="hand")return devCommand(op+","+(op==="add"?key:i));
 if(op==="add")list.push(key);
 if(op==="up")list[i]+="+";
 if(op==="down")list[i]=list[i].slice(0,-1);
 if(op==="delete")list.splice(i,1);
 save();editList()
};
el("apply").onclick=()=>{
 const input=el("value");input.required=true;if(!input.reportValidity())return;
 const k=val("prop"),n=+input.value;
 if(inFight())return devCommand(k+","+val("subject")+","+n);
 run[k]=n;run.hp=Math.min(run.hp,run.max);save();world();readProp()
};

