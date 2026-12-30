function defeat(node){
 if(!node||node.classList.contains("knockedOut"))return;
 const r=node.getBoundingClientRect();
 node.classList.add("knockedOut");
 sfx.play(sfx.foe(foes[Number(node.dataset.index)]?.[0],"die")||"enemy_fade_low",.62,180);
 if(quietFX())return;
 const line=floating("slashFX finisher","",r.left+r.width/2,r.top+r.height/2,
  [{scale:"0 1"},{scale:"1 1",opacity:1,offset:.58},{scale:"1 1",opacity:0}],235);
 line.style.cssText+=";width:"+Math.hypot(r.width,r.height)+"px;translate:-50% -50%;rotate:"+Math.atan2(r.height,r.width)+"rad;transform-origin:left center;z-index:37";
 for(const dir of [-1,1]){
  const half=node.cloneNode(true);
  half.className="foe fracture";half.inert=true;
  half.style.cssText="position:fixed;z-index:21;pointer-events:none;margin:0;left:"+r.left+"px;top:"+r.top+"px;width:"+r.width+"px;height:"+r.height+"px;clip-path:polygon(0 0,100% 100%,"+(dir<0?"0 100%":"100% 0")+")";
  document.body.append(half);
  playback.trackTrail(tween(half,[{opacity:1},{opacity:1,filter:"brightness(1.65)",offset:.27},{opacity:0,transform:"translate("+dir*18+"px,"+(14-dir*13)+"px) rotate("+dir*9+"deg)"}],465).finally(()=>half.remove()))
 }
}
async function createdFace(key,pile,index,total,paired){
 if(quietFX())return;
 const dest=el(pile==="hand"?"cards":pile),r=dest.getBoundingClientRect();
 const face=document.createElement("div");face.className="castCard created";face.dataset.to=pile;
 frame(face,card(key),({hand:"手牌",draw:"抽牌堆",discard:"弃牌堆",exhaust:"消耗堆"})[pile]);
 const width=Math.min(95,innerWidth*.83/total);
 face.style.width=width+"px";
 face.style.left=innerWidth*(paired?.735:.5)+(index-(total-1)/2)*width+"px";
 document.body.append(face);
 const [x,y]=center(face),tx=pile==="hand"?r.left+r.width*(1-(total-index-.5)/Math.max(1,total+el("cards").children.length)):r.left+r.width/2;
 try{
  await tween(face,[{opacity:0,transform:"scale(.45)"},{opacity:1,transform:"scale(1.04)",offset:.21},{opacity:1,transform:"scale(1)",offset:.55},{opacity:.25,transform:"translate("+(tx-x)+"px,"+(r.top+r.height/2-y)+"px) scale("+(pile==="hand"?.63:.16)+")"}],paired?960:545);
  await tween(dest,[{filter:"brightness(1.6)"},{filter:"none"}],100)
 }finally{face.remove()}
}
async function flyCreated(items,log,paired=false){
 log.generatedIds??=new Set();
 const list=items.filter(([,k,uid])=>!log.generatedIds.has(uid));
 await Promise.all(list.map(async([,k,uid],i)=>{
  log.generated.add(k);log.generatedIds.add(uid);
  const pile=log.piles.get(uid);if(!pile)return;
  await createdFace(k,pile,i,list.length,paired);
  if(pile==="hand")playback.move(["hand",k,uid]);
  else countPile(pile,playback.active.state.counts[pile]+1)
 }))
}
async function flyOpening(frame,initial){
 const f=frame.split("|"),old=inventory(initial.split("|")),places=pileIndex(f),entries=[...inventory(f)];
 const cards=entries.filter(([id])=>!old.has(id));
 const available=entries.filter(([id])=>old.has(id));
 for(const [before,k] of battleStart.intro||[]){
  if(before)continue;
  const i=available.findLastIndex(([,key])=>key===k);
  if(i>=0)cards.push(...available.splice(i,1))
 }
 await Promise.all(cards.map(([id,k],i)=>createdFace(k,places.get(id),i,cards.length,false)));
 return new Set(cards.map(([id])=>id))
}
