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
 const drawing=what==="draw",index=(drawing?[...playback.active.state.cards.keys(),id]:handIds).indexOf(id);
 const source=drawing?null:el("cards").querySelector(`[data-uid="${id}"]`),r=el("cards").getBoundingClientRect();
 const dest=el(what==="burn"?"exhaust":drawing?"draw":"discard");
 const [x,y]=center(dest);
 const pos=source?center(source):[r.left+r.width*((Math.max(0,index)+.5)/Math.max(1,playback.active.state.cards.size+1)),r.top+r.height/2];
 pos[0]=Math.max(r.left+28,Math.min(r.right-28,pos[0]));
 const [sx,sy]=drawing?[x,y]:pos,[tx,ty]=drawing?pos:[x,y];
 if(!drawing)source?.classList.add("spent");
 const fly=(a,b,s,rot)=>"translate("+a+"px,"+b+"px) rotate("+rot+"deg) scale("+s+")";
 floating("flyingCard "+what,cn(k),sx-27,sy-36,[
  {transform:fly(0,0,drawing?.22:1,-8),opacity:.8},
  {transform:fly((tx-sx)*.45,(ty-sy)*.45-42,1.05,what==="burn"?15:-5),opacity:1},
  {transform:fly(tx-sx,ty-sy,drawing?1:.15,what==="burn"?60:4),opacity:drawing?.85:0}
 ],drawing?190:345);
 dest.animate([{filter:"brightness(1)"},{filter:"brightness(2)"},{filter:"brightness(1)"}],{duration:durationFor(330)})
}
function hitMotion([,id,shield,loss],prev,log,round){
 const i=id===log.hero?0:foeIds.indexOf(id)+1;
 if(!i&&id!==log.hero)return;
 const node=i?el("foes").children[i-1]:el("self"),old=prev[i];if(!node||!old)return;
 if(i&&old[0]<=0)return;
 log.hit.add(i);
 old[0]=Math.max(0,old[0]-Number(loss));old[2]=Math.max(0,old[2]-Number(shield));
 if(i){
  node.querySelector("meter").value=old[0];node.querySelector("small").textContent=old[0]+" / "+old[1]+(old[2]?"　格挡 "+old[2]:"")
 }else{set("hero","生命 "+old[0]+"/"+old[1]);set("shield","格挡 "+old[2])}
 if(i&&old[0]===0&&!split(playback.active.result[22]).includes(id))defeat(node);
 if(quietFX())return;
 const [x,y]=center(node),tilt=round%2?32:-32;
 const slash=floating("slashFX","",x,y,[{transform:"translate(-50%,-50%) rotate("+tilt+"deg) scaleX(0)"},{transform:"translate(-50%,-50%) rotate("+tilt+"deg) scaleX(1)",opacity:1,offset:.4},{opacity:0,transform:"translate(-50%,-50%) rotate("+tilt+"deg) scaleX(.65)"}],120);
 slash.style.width=Math.min(124,node.clientWidth*.92)+"px";
 const label=(+shield?"◇"+shield+" ":"")+(+loss?"−"+loss:+shield?"":"0");
 floating("hitNumber"+(+shield&&!+loss?" guarded":""),label,x+((round-1)%3-1)*Math.min(18,node.clientWidth*.18),y-10,[{transform:"translate(-50%,0) scale(.5)"},{transform:"translate(-50%,-12px) scale(1.18)",opacity:1,offset:.14},{transform:"translate(-50%,-55px) scale(.94)",opacity:1,offset:.73},{transform:"translate(-50%,-79px)",opacity:0}],475);
 impact(node,true,"","")
}
