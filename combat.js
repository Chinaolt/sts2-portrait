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
  chip.textContent=name+" "+n;chip.dataset.tip=owner+"　"+name+" "+n+"\n"+text;
  chip.setAttribute("aria-label",chip.dataset.tip);row.append(chip)
 }
 return row
}
const tip=document.createElement("div");tip.id="powerTip";tip.hidden=true;document.body.append(tip);
let scanId=null,hideTimer;
function inspectEffect(e){
 const chip=document.elementFromPoint(e.clientX,e.clientY)?.closest(".powerChip");
 if(!chip){if(scanId==null)tip.hidden=true;return false}
 clearTimeout(hideTimer);tip.textContent=chip.dataset.tip;tip.hidden=false;
 const r=chip.getBoundingClientRect();
 tip.style.left=Math.max(6,Math.min(innerWidth-tip.offsetWidth-6,r.left+r.width/2-tip.offsetWidth/2))+"px";
 tip.style.top=(r.top>tip.offsetHeight+15?r.top-tip.offsetHeight-10:r.bottom+10)+"px";return true
}
document.addEventListener("pointerdown",e=>{
 if(e.target.closest(".powerChip")&&inspectEffect(e)){scanId=e.pointerId;e.stopPropagation()}
 else tip.hidden=true
},true);
document.addEventListener("pointermove",e=>{
 if(scanId===e.pointerId||(!e.buttons&&e.pointerType==="mouse"))inspectEffect(e)
},true);
for(const name of ["pointerup","pointercancel"])document.addEventListener(name,e=>{
 if(scanId!==e.pointerId)return;scanId=null;hideTimer=setTimeout(()=>tip.hidden=true,1550)
},true);
document.addEventListener("click",e=>{if(e.target.closest(".powerChip")){e.preventDefault();e.stopImmediatePropagation()}},true);
async function burnGroup(group){
 const speed=playback.speed/(2*.7);
 {
  const batch=group,cols=Math.min(batch.length,Math.max(3,Math.ceil(Math.sqrt(batch.length)))),rows=Math.ceil(batch.length/cols);
  await Promise.all(batch.map(async([,key,id],i)=>{
   const src=el("cards").querySelector('[data-uid="'+id+'"]');
   const [x,y]=center(src||el("cards")),w=Math.min(116,(innerWidth-28)/cols-6,innerHeight*.43/rows);
   const row=Math.floor(i/cols),size=Math.min(cols,batch.length-row*cols);
   const target=innerWidth*(playback.active?.current==="exchange"&&cols===1?.31:.5)+(i%cols-(size-1)/2)*(w+6),top=innerHeight*.52+(row-(rows-1)/2)*(w/.64+18);
   const layer=document.createElement("div");layer.className="burnLayer";
   layer.style.cssText="width:"+w+"px;left:"+target+"px;top:"+top+"px";
   const face=document.createElement("div");frame(face,card(key));layer.append(face);document.body.append(layer);
   const runFX=(node,frames,ms,delay=0)=>playback.track(node.animate(frames,{duration:ms/speed,delay:delay/speed,fill:"both",easing:"ease-in-out"})).finished;
   try{
    src?.classList.add("spent");
    await runFX(layer,[{transform:"translate(-50%,-50%) translate("+(x-target)+"px,"+(y-top)+"px) scale(.56)"},{transform:"translate(-50%,-50%)"}],325);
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
 }
 await el("exhaust").animate([{filter:"brightness(2.7)",transform:"scale(1.12)"},{filter:"brightness(1)",transform:"none"}],270/speed).finished
}
