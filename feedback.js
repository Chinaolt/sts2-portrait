const signs={Attack:"⚔",Buff:"⬆",Debuff:"⬇",DebuffStrong:"⬇",CardDebuff:"⬇",StatusCard:"▥",Defend:"⬟",Sleep:"ᴢ",Summon:"✚",Stun:"✷",Escape:"↗",Unknown:"？","-":"—"};
function intentIcon(value){
 return split(value,";").map(part=>{
  const [key,n,times]=part.split(":"),amount=times>1?Number(n)/times+"×"+times:n||"";
  const id=key==="Attack"?"attack"+Math.min(5,1+Math.floor(Number(n||0)/6)):key==="DebuffStrong"?"debuff":key;
  const src=artURL("intent","intent"+id);
  return '<i class="intent '+key+'" aria-label="'+(intentNames[key]||key)+' '+amount+'" title="'+(intentNames[key]||key)+' '+amount+'">'+(src?'<img class="intentArt" alt="" src="'+src+'">':signs[key]||"？")+amount+'</i>'
 }).join("")
}
function powerInfo(k,n,owner){
 if(k==="OrbitPower")return ["环绕轨道","本张已累计花费 "+n+"/4 点能量，再花费 "+(4-Number(n))+" 点返还 1 点能量。各张独立计数。"];
 const entry=powerText[k];if(!entry)return;
 return [entry[0],entry[1].replaceAll("{易伤率}",owner.startsWith("敌方")&&!sandbox&&has("PaperPhrog")?75:50)
 .replaceAll("{增减}",n<0?"减少":"增加").replaceAll("{绝对值}",Math.abs(n))
 .replaceAll("{缩小时限}",n<0?"缩小甲虫存活时":n+" 回合内").replaceAll("#",n)]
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
  clearTimeout(node.hitTimer);node.classList.remove("hitNow");void node.offsetWidth;node.classList.add("hitNow");
  node.hitTimer=setTimeout(()=>node.classList.remove("hitNow"),durationFor(125))
 }
 for(const dir of dirs){
  const a=document.createElement("span");
  a.className="powerArrow "+dir;a.textContent=dir==="up"?"⬆":"⬇";
  a.setAttribute("aria-hidden","true");node.append(a);setTimeout(()=>a.remove(),durationFor(520))
 }
 return !!damage||dirs.size>0
}
function feedback(frame,action){return playback.run(frame,action)}
async function syncEffects(f,action,prev,log){
 const next=split(f[14]).map(x=>x.split("~")),ids=split(f[22]);
 const targets=[el("self"),...document.querySelectorAll(".foe")];
 let show=false;
 for(let i=0;i<prev.length;i++){
  const old=prev[i],row=i?next[ids.indexOf(foeIds[i-1])]:[null,f[2],f[3],f[4],f[6]];
  if(!row&&f[1]==="loss")continue;
  if(!row&&i){defeat(targets[i]);continue}
  const hurt=!row&&!log.hit.has(i)||row&&(+row[1]<old[0]||action!=="end"&&+row[3]<old[2]&&!action.startsWith("dev"));
  if(impact(targets[i],hurt,old[4],row?.[4]))show=true
 }
 if(show)await wait(505)
}

