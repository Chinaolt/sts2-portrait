const signs={Attack:"⚔",Buff:"⬆",Debuff:"⬇",DebuffStrong:"⬇",CardDebuff:"⬇",StatusCard:"▥",Defend:"⬟",Sleep:"ᴢ",Summon:"✚",Stun:"✷",Escape:"↗",Unknown:"？","-":"—"};
function intentIcon(value){
 return split(value,";").map(part=>{
  const [key,n,times]=part.split(":"),amount=times>1?Number(n)/times+"×"+times:n||"";
  return '<i class="intent '+key+'" aria-label="'+(intentNames[key]||key)+' '+amount+'" title="'+(intentNames[key]||key)+' '+amount+'">'+(signs[key]||"？")+amount+'</i>'
 }).join("")
}
function powerInfo(k,n,owner){
 const entry=powerText[k]||powerLabels[k];if(!entry)return;
 const desc={
  VulnerablePower:n+" 回合内，受到的攻击伤害增加 "+(owner.startsWith("敌方")&&!sandbox&&has("PaperPhrog")?75:50)+"%。",
  WeakPower:n+" 回合内，造成的攻击伤害减少 25%。",
  FrailPower:n+" 回合内，从卡牌中获得的格挡值减少 25%。",
  StrengthPower:(n<0?"减少":"增加")+"攻击牌造成的伤害值 "+Math.abs(n)+" 点。",
  DexterityPower:(n<0?"减少":"增加")+"从卡牌中获得的格挡值 "+Math.abs(n)+" 点。",
  ShrinkPower:(n<0?"缩小甲虫存活时":n+" 回合内")+"，攻击伤害减少 30%。",
  SlowPower:"本回合每打出一张牌，该敌人受到的攻击伤害增加 10%。",
  ColossusPower:n+" 回合内，你从易伤敌人处受到的伤害减少 50%。",
  ToricToughnessPower:"在下 "+n+" 个回合开始时获得格挡。",
  TangledPower:n+" 回合内，攻击牌耗能增加 1 点。",
  ThornsPower:"每次被攻击命中时，对攻击者造成 "+n+" 点伤害。"
 };
 return [entry[0],desc[k]||entry[1].replaceAll("#",n)]
}
let foeIds=[];
function impact(node,damage,before,after){
 if(!node)return false;
 const parse=s=>Object.fromEntries((s||"").split(/[,;]/).filter(Boolean).map(x=>x.split(":")));
 const old=parse(before),next=parse(after),dirs=new Set();
 for(const [key,amount] of Object.entries(next)){
  const diff=+amount-Number(old[key]||0);
  if(!diff)continue;
  if(["StrengthPower","DexterityPower"].includes(key))dirs.add(diff>0?"up":"down");
  else if(Math.abs(+amount)>Math.abs(old[key]||0))dirs.add(/Vulnerable|Weak|Frail|Constrict|Ringing|Shrink|Tangled|NoDraw|Slow|Poison|Entangle|Infested|Debuff|Confus|LoseStrength/.test(key)?"down":"up")
 }
 if(damage){
  node.classList.remove("hitNow");void node.offsetWidth;node.classList.add("hitNow");
  setTimeout(()=>node.classList.remove("hitNow"),360)
 }
 for(const dir of dirs){
  const a=document.createElement("span");
  a.className="powerArrow "+dir;a.textContent=dir==="up"?"⬆":"⬇";
  a.setAttribute("aria-hidden","true");node.append(a);setTimeout(()=>a.remove(),520)
 }
 return !!damage||dirs.size>0
}
async function feedback(frame,action){
 const f=frame.split("|"),next=split(f[14]).map(x=>x.split("~")),ids=split(f[22]);
 const prev=[playerState.slice(),...foes.map(x=>[+x[1],+x[2],+x[3],0,x[4]])];
 const log=traceFor(f);
 await animateEvents(log.before,prev,log,action==="end");
 if(action==="end")await replay(f[19],prev,log);
 await animateEvents(log.after,prev,log);
 const targets=[el("self"),...document.querySelectorAll(".foe")];
 let show=false;
 for(let i=0;i<prev.length;i++){
  const old=prev[i],row=i?next[ids.indexOf(foeIds[i-1])]:[null,f[2],f[3],f[4],f[6]];
  if(!row&&f[1]==="loss")continue;
  const hurt=!row&&!log.hit.has(i)||row&&(+row[1]<old[0]||action!=="end"&&+row[3]<old[2]&&!action.startsWith("dev"));
  if(impact(targets[i],hurt,old[4],row?.[4]))show=true
 }
 if(show)await wait(505)
}

