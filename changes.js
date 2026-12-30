// Deck mutations can come from rewards, events, relics, shops or the editor.
let changeTail=Promise.resolve(),combatInventory=new Map();
function watchDeck(deck){
 let pending;
 function changed(a,b){
  if(a===b||a&&b&&untrained(a)===untrained(b))return;
  if(!pending){
   const batch=pending=[];
   queueMicrotask(()=>pending=null);
   changeTail=changeTail.then(()=>showChanges(batch)).catch(console.error)
  }
  pending.push([a,b])
 }
 return new Proxy(deck,{
  get(items,key,receiver){
   if(key==="splice")return (i,n,...insert)=>{
    const removed=items.splice(i,n,...insert);
    for(let j=0;j<Math.max(insert.length,removed.length);j++)changed(removed[j],insert[j]);
    return removed
   };
   return Reflect.get(items,key,receiver)
  },
  set(items,key,value){
   if(/^\d+$/.test(key))changed(items[key],value);
   return Reflect.set(items,key,value)
  }
 })
}
function inventory(f){
 return new Map(split(f[28]).map(token=>{const [key,id]=token.split(":");return [id,key]}))
}
function combatChanges(f,action){
 if(!f[28])return [];
 const next=inventory(f),changes=[],added=[];
 const played=new Set(split(f[24],"/").filter(x=>x.startsWith("play:")||x.startsWith("burn:")).map(x=>x.split(":")[2]));
 for(const [id,key] of next){
  const before=combatInventory.get(id);
  if(!before)added.push(key);
  else if(before!==key)changes.push([before,key])
 }
 // Changing piles keeps the same instance. Played powers leave combat normally.
 const gone=f[1]!=='play'?[]:[...combatInventory].filter(([id])=>!next.has(id)&&!played.has(id)).map(([,key])=>key);

 if(action.startsWith('dev,down,')&&gone.length===1&&added.length===1)return changes;
 return changes.concat(gone.map(k=>[k,null]),added.map(k=>[null,k]))
}
const showChange=(before,after)=>showChanges([[before,after]]);
async function showChanges(pairs){
 if(!pairs.length)return;
 const stage=document.createElement("dialog");
 stage.id="changeStage";stage.oncancel=e=>e.preventDefault();
 const cols=Math.ceil(Math.sqrt(pairs.length)),rows=Math.ceil(pairs.length/cols);
 stage.style.gridTemplateColumns="repeat("+cols+",auto)";
 stage.style.setProperty("--size",Math.min(172,innerWidth*.87/cols,(innerHeight*.87/rows-38)*.63)+"px");
 document.body.append(stage);
 try{
  stage.showModal();
  await Promise.all(pairs.map(([a,b])=>animatePiece(stage,a,b,pairs.length)))
 }finally{stage.close();stage.remove()}
}
async function animatePiece(stage,before,after,count){
 const kind=!before?"加入":!after?"移除":after===before+"+"?"升级":before===after+"+"?"降级":"变化";
 sfx.play(({"升级":"card_smith","移除":"slash_attack","加入":"cardmvmt_a_layer2_selecttodeck"})[kind]||"cards_card_transform_magic",.66,220);
 stage.dataset.kind=kind;
 const piece=document.createElement("div");piece.className="piece";stage.append(piece);
 piece.innerHTML='<div class="caption"></div><div class="face"></div>';
 const face=piece.lastChild,title=piece.firstChild;
 title.textContent=kind;piece.dataset.kind=kind;
 function paint(key){
  face.className="face";frame(face,card(key));
  face.classList.toggle("plus",key.endsWith("+"))
 }
 paint(before||after);
 const play=(node,frames,ms,easing="ease-in-out")=>node.animate(frames,{duration:ms*2/playback.speed,easing,fill:"forwards"}).finished;
 const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms*2/playback.speed));
  if(quietFX()){if(after)paint(after);title.textContent=kind+" · "+cn(before||after);await pause(650);return}
  await play(piece,[{opacity:0,transform:"scale(.84)"},{opacity:1,transform:"scale(1)"}],145);
  await pause(count>1?410:330);
  if(kind==="加入"){
   const target=el("deck"),rect=target.getBoundingClientRect();
   const marker=document.createElement("span");
   marker.textContent="牌组";
   marker.style.cssText="position:fixed;display:grid;place-items:center;border:1px solid #ffe8a3;color:#fff0b1;background:#2e2931;border-radius:9px;font-size:13px;font-weight:bold;left:"+rect.left+"px;top:"+rect.top+"px;width:"+rect.width+"px;height:"+rect.height+"px";
   if(!stage.querySelector(".deckMark")){marker.className="deckMark";stage.prepend(marker)}
   const [x,y]=center(el("deck")),[a,b]=center(piece);
   await play(piece,[{transform:"scale(1)",opacity:1},{transform:"scale(.12)",opacity:0,filter:"brightness(3)"}],125);
   await flareTrail(stage,[a,b],[x,y]);
   if(marker.isConnected)await play(marker,[{filter:"brightness(2)",transform:"scale(1.15)"},{filter:"brightness(1)",transform:"scale(1)"}],110)
  }else if(kind==="移除"){
   const other=face.cloneNode(true),line=document.createElement("div");
   piece.append(other,line);line.className="cut";
   face.style.clipPath="polygon(0 0,100% 0,100% 100%)";
   other.style.clipPath="polygon(0 0,0 100%,100% 100%)";
   const w=face.offsetWidth,h=face.offsetHeight;
   line.style.width=Math.hypot(w,h)+"px";line.style.rotate=Math.atan2(h,w)+"rad";
   await play(line,[{transform:"scaleX(0)"},{transform:"scaleX(1)"} ],125,"linear");
   await Promise.all([play(line,[{opacity:1},{opacity:0}],165),...[face,other].map((node,i)=>play(node,[{opacity:1,transform:"none"},{opacity:.98,offset:.34,transform:i?"translate(-9px,10px)":"translate(9px,-10px)"},{opacity:0,transform:i?"translate(-32px,38px) rotate(-9deg)":"translate(32px,-38px) rotate(9deg)"}],210))])
  }else if(kind==="升级"||kind==="降级"){
   const up=kind==="升级";
   const sparks=stars(piece,up);
   await play(face,[{filter:"none"},{filter:up?"brightness(1.9)":"brightness(.5) saturate(.3)"}],135);
   paint(after);piece.classList.add(up?"forged":"cooled");
   title.textContent=up?"升级成功":"降级";
   await Promise.all([sparks,play(face,[{filter:up?"brightness(1.9)":"brightness(.5)"},{filter:"none"}],270)]);
   await pause(170)
  }else{
   const white=document.createElement("div");white.className="flash";piece.append(white);
   await play(white,[{opacity:0},{opacity:1}],160);paint(after);await pause(50);
   await play(white,[{opacity:1},{opacity:0}],180);await pause(340)
  }
  await play(piece,[{opacity:1},{opacity:0}],100)
}
