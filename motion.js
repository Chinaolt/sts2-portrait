let handIds=[];
const quietFX=()=>matchMedia("(prefers-reduced-motion: reduce)").matches;
function traceFor(fields){
 const log={before:[],actors:{},after:[],order:foeIds,hero:fields[25]||"0",hand:split(fields[26]),hit:new Set()};
 let queue=log.before;
 for(const raw of split(fields[24],"/")){
  const event=raw.split(":"),[type,v]=event;
  if(type==="order")log.order=split(v);
  else if(type==="actor")queue=log.actors[v]=[];
  else if(type==="next")queue=log.after;
  else if(type!=="enemy")queue.push(event)
 }
 return log
}
function center(node){
 const r=node.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]
}
function floating(className,text,x,y,frames,duration){
 const item=document.createElement("span");item.className=className;item.textContent=text;
 item.style.left=x+"px";item.style.top=y+"px";document.body.append(item);
 const anim=playback.track(item.animate(frames,{duration:durationFor(duration),easing:"ease-out",fill:"forwards"}));
 anim.finished.then(()=>item.remove(),()=>item.remove());return item
}
function cardMotion([what,k,id],log){
 const drawing=what==="draw",index=(drawing?log.hand:handIds).indexOf(id);
 const source=drawing?el("cards").children[index]:el("cards").querySelector(`[data-uid="${id}"]`),r=el("cards").getBoundingClientRect();
 const dest=el(what==="burn"?"exhaust":drawing?"draw":"discard");
 const [x,y]=center(dest);
 const pos=source?center(source):[r.left+r.width*((Math.max(0,index)+.5)/Math.max(1,log.hand.length)),r.top+r.height/2];
 pos[0]=Math.max(r.left+28,Math.min(r.right-28,pos[0]));
 const [sx,sy]=drawing?[x,y]:pos,[tx,ty]=drawing?pos:[x,y];
 if(!drawing)source?.classList.add("spent");
 const fly=(a,b,s,rot)=>"translate("+a+"px,"+b+"px) rotate("+rot+"deg) scale("+s+")";
 floating("flyingCard "+what,cn(k),sx-27,sy-36,[
  {transform:fly(0,0,drawing?.22:1,-8),opacity:.8},
  {transform:fly((tx-sx)*.45,(ty-sy)*.45-42,1.05,what==="burn"?15:-5),opacity:1},
  {transform:fly(tx-sx,ty-sy,drawing?1:.15,what==="burn"?60:4),opacity:drawing?.85:0}
 ],345);
 dest.animate([{filter:"brightness(1)"},{filter:"brightness(2)"},{filter:"brightness(1)"}],{duration:durationFor(330)})
}
function hitMotion([,id,shield,loss],prev,log,round){
 const i=id===log.hero?0:foeIds.indexOf(id)+1;
 if(!i&&id!==log.hero)return;
 const node=i?el("foes").children[i-1]:el("self"),old=prev[i];if(!node||!old)return;
 log.hit.add(i);
 old[0]=Math.max(0,old[0]-Number(loss));old[2]=Math.max(0,old[2]-Number(shield));
 if(i){
  node.querySelector("meter").value=old[0];node.querySelector("small").textContent=old[0]+" / "+old[1]+(old[2]?"　格挡 "+old[2]:"")
 }else{set("hero","生命 "+old[0]+"/"+old[1]);set("shield","格挡 "+old[2])}
 if(quietFX())return;
 const [x,y]=center(node),tilt=round%2?32:-32;
 const slash=floating("slashFX","",x,y,[{transform:"translate(-50%,-50%) rotate("+tilt+"deg) scaleX(0)"},{transform:"translate(-50%,-50%) rotate("+tilt+"deg) scaleX(1)",opacity:1,offset:.4},{opacity:0,transform:"translate(-50%,-50%) rotate("+tilt+"deg) scaleX(.65)"}],225);
 slash.style.width=Math.min(124,node.clientWidth*.92)+"px";
 const label=(+shield?"◇"+shield+" ":"")+(+loss?"−"+loss:+shield?"":"0");
 floating("hitNumber"+(+shield&&!+loss?" guarded":""),label,x,y-16,[{transform:"translate(-50%,0) scale(.5)"},{transform:"translate(-50%,-18px) scale(1.15)",opacity:1,offset:.38},{transform:"translate(-50%,-56px)",opacity:0}],410);
 impact(node,true,"","")
}
async function animateEvents(events,prev,log,auto=false){
 let label=auto?log.label||"":log.label||"",round=0;
 for(let i=0;i<events.length;){
  const item=events[i++],[kind,key,id]=item;
  if(kind==="energy"){
   const s=playback.active.state;
   s.energy=Math.max(0,s.energy-Number(key));
   set("energy","能量 "+s.energy+"/"+el("energy").textContent.split("/").at(-1));continue
  }
  if(kind==="block"){
   const idx=key===log.hero?0:foeIds.indexOf(key)+1;
   if(!idx&&key!==log.hero)continue;
   const old=prev[idx];old[2]+=Number(id);
   if(idx===0)set("shield","格挡 "+old[2]);
   else el("foes").children[idx-1].querySelector("small").textContent=old[0]+" / "+old[1]+"　格挡 "+old[2];
   continue
  }
  if(kind==="play"){
   label=log.label=cn(key);round=0;
   const played=el("cards").children[handIds.indexOf(id)];
   if(auto){
    set("message",(playerState[4].includes("StampedePower")?"惊逃 · ":"")+"自动打出 "+label);
    if(!quietFX()){played?.animate([{transform:"translateY(0)"},{transform:"translateY(-10px)",filter:"brightness(1.7)"},{transform:"translateY(0)"}],{duration:durationFor(300)});await wait(310)}
   }
   playback.move(item);continue
  }
  if(kind==="hit"){
   const group=[item],seen=new Set([key]);
   while(events[i]?.[0]==="hit"&&!seen.has(events[i][1])){seen.add(events[i][1]);group.push(events[i++])}
   round++;
   if(label&&!log.enemy)set("message",label+" · 第 "+round+" 击");
   for(const hit of group)hitMotion(hit,prev,log,round);
   if(!quietFX())await wait(255);
   continue
  }
  const group=[item];while(events[i]?.[0]===kind)group.push(events[i++]);
  const verb={burn:"消耗",drop:"弃牌",draw:"抽牌"}[kind];if(!verb)continue;
  set("message",verb+" × "+group.length+"　"+group.map(e=>cn(e[1])).join("、"));
  if(!quietFX()){
   if(kind==="burn")await burnGroup(group);
   else for(const e of group){cardMotion(e,log);await wait(68)}
   if(kind!=="burn")await wait(275)
  }
  for(const e of group)playback.move(e)
 }
}

