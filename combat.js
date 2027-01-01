function layoutHand(active){
 const box=el("cards"),cards=[...box.children],n=cards.length,W=box.clientWidth-6;
 if(!n||W<=0)return;
 const width=Math.min(93,Math.round(W*.215)),gap=Math.min(width+4,(W-width)/Math.max(1,n-1))*(active<0&&n>=5 ? .93 : 1);
 const narrow=gap<width*.80,focus=active>=0&&active<n;
 const start=(box.clientWidth-width-gap*(n-1))/2;
 cards.forEach((b,i)=>{
  const right=focus&&i>active,fold=narrow&&i!==active&&(focus||i!==n-1);
  b.style.width=width+"px";
  b.style.left=start+i*gap+"px";
  b.style.zIndex=focus?20-Math.abs(active-i):i+1;
  b.classList.toggle("fold",fold);b.classList.toggle("rightEdge",right);
  b.dataset.label=cn(b.dataset.key);
  b.style.setProperty("--edge",Math.floor(gap)+"px")
 })
}
new ResizeObserver(()=>layoutHand(chosen)).observe(el("cards"));
function statusRow(raw,owner){
 const row=document.createElement("span");row.className="statusRow";
 for(const item of split(raw)){
  const [key,n]=item.split(":"),[name,text]=powerInfo(key,n,owner)||[key,"暂无说明"];
  const chip=document.createElement("span");
  chip.className="powerChip";
  chip.dataset.power=key;chip.dataset.bad=+n<0||/^(Vulnerable|Weak|Frail|Constrict|Tangled|NoDraw|Ringing|Poison|Shrink)Power$/.test(key);
  chip.textContent=key==="OrbitPower"?n+"/4":n;chip.dataset.tip=owner+"　"+name+" "+n+"\n"+text;
  const icon=artImage("power",key,"powerArt");if(icon)chip.prepend(icon);else chip.prepend(name.slice(0,2)+" ");chip.setAttribute("aria-label",chip.dataset.tip);row.append(chip)
 }
 return row
}
const tip=document.createElement("div");tip.id="powerTip";tip.hidden=true;document.body.append(tip);
let scanId=null,hideTimer,statusHold;
for(const type of ["pointerup","pointercancel","scroll"])document.addEventListener(type,()=>clearTimeout(statusHold),true);
document.addEventListener("click",e=>{if(e.target.closest(".powerChip"))e.stopPropagation()},true);
function inspectEffect(e){
 const chip=document.elementFromPoint(e.clientX,e.clientY)?.closest(".powerChip");
 if(!chip){if(scanId==null)tip.hidden=true;return false}
 clearTimeout(hideTimer);tip.textContent=chip.dataset.tip;tip.hidden=false;
 const r=chip.getBoundingClientRect();
 tip.style.left=Math.max(6,Math.min(innerWidth-tip.offsetWidth-6,r.left+r.width/2-tip.offsetWidth/2))+"px";
 tip.style.top=(r.top>tip.offsetHeight+15?r.top-tip.offsetHeight-10:r.bottom+10)+"px";return true
}
document.addEventListener("pointerdown",e=>{
 if(e.target.closest(".powerChip,.lifeBar")){
  const node=e.target.closest(".powerChip,.lifeBar");
  if(!busy&&e.isPrimary){
   clearTimeout(statusHold);statusHold=setTimeout(()=>{
    if(busy||!node.isConnected)return;
    tip.hidden=true;
    const panel=el("effects");
    if(!panel.open)panel.showModal();
    const owner=node.closest(".foe");
    const section=el("details").querySelectorAll("section")[owner?Number(owner.dataset.index):foes.length];
    section?.scrollIntoView({block:"nearest"})
   },460)
  }
  if(node.matches(".powerChip")){scanId=e.pointerId;inspectEffect(e);e.stopPropagation()}
 }
 else tip.hidden=true
},true);
document.addEventListener("pointermove",e=>{
 if(scanId===e.pointerId||(!e.buttons&&e.pointerType==="mouse"))inspectEffect(e)
},true);
for(const name of ["pointerup","pointercancel"])document.addEventListener(name,e=>{
 if(scanId!==e.pointerId)return;scanId=null;hideTimer=setTimeout(()=>tip.hidden=true,1550)
},true);
document.addEventListener("click",e=>{if(e.target.closest(".powerChip")){e.preventDefault();e.stopImmediatePropagation()}},true);
async function burnGroup(group,log){
 const speed=playback.speed/1.4;
 await Promise.all(group.map(async([,key,id])=>{
   const r=log.positions?.get(id)||handButton(id)?.getBoundingClientRect()||el("exhaust").getBoundingClientRect();
   const layer=document.createElement("div");layer.className="burnLayer";
   layer.style.cssText="width:"+r.width+"px;height:"+r.height+"px;left:"+r.left+"px;top:"+r.top+"px";
   const face=document.createElement("div");frame(face,card(key));layer.append(face);document.body.append(layer);
   const runFX=(node,frames,ms,delay=0)=>node.animate(frames,{duration:ms/speed,delay:delay/speed,fill:"both",easing:"ease-in-out"}).finished;
   try{
    runFX(layer,[{opacity:.94},{opacity:.45,offset:.35},{opacity:0}],1410);
    const edge=document.createElement("div");edge.className="fireEdge";layer.append(edge);
    for(let t=0;t<18;t++){
     const flame=document.createElement("i");edge.append(flame);
     flame.style.cssText="left:"+t*5.6+"%;height:"+(20+Math.random()*24)+"px;animation-delay:-"+Math.random()+"s";
     const spark=document.createElement("b");edge.append(spark);spark.style.left=t*5.6+"%";
     runFX(spark,[{opacity:0},{opacity:1,offset:.22},{opacity:0,transform:"translate("+(Math.random()*54-27)+"px,-80px)"}],420,t*40)
    }
    await Promise.all([runFX(edge,[{top:"100%",opacity:0},{opacity:1,offset:.12},{opacity:1,offset:.82},{top:"-3%",opacity:0}],1410),
     runFX(face,[{clipPath:"inset(0 0 0 0)"},{clipPath:"inset(0 0 100% 0)",filter:"sepia(1) brightness(.55)"}],1410)])
   }finally{layer.remove()}
  }))
 await el("exhaust").animate([{filter:"brightness(2.7)",transform:"scale(1.12)"},{filter:"brightness(1)",transform:"none"}],270/speed).finished
}
