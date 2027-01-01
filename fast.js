// The server still receives exactly one command at a time.
const pending=[];
let accepting=false,aimed=null,castingId=null;
function zone(x,y){
 const r=el("foes").getBoundingClientRect();
 return x>=r.left&&x<=r.right&&y>=r.top&&y<el("cards").getBoundingClientRect().top
}
function handButton(uid){return [...el("cards").children].find(n=>n.dataset.uid===uid)}
function refreshPending(){
 const rail=el("pending");rail.replaceChildren();
 for(const [i,q] of pending.entries()){
  const b=button(rail,"",()=>{pending.splice(pending.indexOf(q),1);refreshPending()},"queued");
  frame(b,card(q.key),q.target?"→ "+q.name:"待打出");
  b.dataset.order=i+1;b.title="取消排队 · "+cn(q.key)
 }
 for(const node of el("cards").children)node.classList.toggle("reserved",pending.some(q=>q.uid===node.dataset.uid))
}
function canUseNode(node){
 return node&&node.dataset.uid!==castingId&&!node.matches(".reserved,.spent")&&(!busy?allowed[handIds.indexOf(node.dataset.uid)]==="1":accepting)
}
function armNode(node){
 if(!busy)return select(handIds.indexOf(node.dataset.uid));
 if(!canUseNode(node))return;
 aimed=aimed===node.dataset.uid?null:node.dataset.uid;
 showAim()
}
function showAim(){
 const b=handButton(aimed),key=b?.dataset.key;
 const targeted=key&&attack(key);
 for(const node of el("cards").children)node.setAttribute("aria-pressed",String(node===b));
 for(const foe of el("foes").children){
  foe.disabled=!key;foe.classList.toggle("aim",!!targeted)
 }
 el("self").disabled=!key||!!targeted;
 el("fight").classList.toggle("freeAim",!!key&&!targeted);
 layoutHand(b?+b.dataset.slot:-1)
}
function submitNode(node,foe){
 if(!canUseNode(node))return;
 const uid=node.dataset.uid,key=node.dataset.key,targeted=attack(key);
 if(targeted&&(!foe||foe.classList.contains("knockedOut")))return;
 if(!busy)return play(handIds.indexOf(uid)+","+(targeted?foe.dataset.index:0));
 pending.push({uid,key,target:targeted?foe.dataset.uid:null,name:targeted?String.fromCharCode(65+Number(foe.dataset.index)):""});
 aimed=null;showAim();refreshPending()
}
function resetPending(){
 pending.length=0;aimed=null;refreshPending();el("fight").classList.remove("freeAim")
}
function drainPending(){
 if(result!=="play"||el("fight").hidden){resetPending();return}
 const keep=aimed;aimed=null;
 while(pending.length){
  const q=pending.shift(),i=handIds.indexOf(q.uid),j=q.target?foeIds.indexOf(q.target):0;
  refreshPending();
  if(i<0||j<0||allowed[i]!=="1"){
   set("message",cn(q.key)+" · "+(j<0?"目标已离场":i<0?"已离开手牌":"当前不可打出"));continue
  }
  play(i+","+j);
  if(busy&&handButton(keep)&&keep!==castingId){aimed=keep;showAim()}
  return
 }
 refreshPending();
 if(keep&&handIds.includes(keep))select(handIds.indexOf(keep))
}
function bindQuickCard(btn){
 let start,drag,ignore=0;
 const clear=()=>{
  el("arrow").hidden=true;el("arrow").setAttribute("hidden","");
  document.querySelectorAll(".onTarget").forEach(n=>n.classList.remove("onTarget"));
  start=null;drag=false
 };
 btn.addEventListener("click",e=>{if(performance.now()<ignore||btn.classList.contains("reserved")){e.preventDefault();e.stopImmediatePropagation()}},true);
 btn.onpointerdown=e=>{
  if(!e.isPrimary||e.button!==0||!canUseNode(btn))return;
  const r=btn.getBoundingClientRect();
  start={x:e.clientX,y:e.clientY,c:r.left+r.width/2,t:r.top+8};drag=false;btn.setPointerCapture(e.pointerId)
 };
 function point(e){
  const foe=document.elementFromPoint(e.clientX,e.clientY)?.closest(".foe");
  const targeted=attack(btn.dataset.key);
  document.querySelectorAll(".onTarget").forEach(n=>n.classList.remove("onTarget"));
  if(targeted)foe?.classList.add("onTarget");
  if(!busy)numbers(targeted&&foe?+foe.dataset.index:-1);
  el("arrow").removeAttribute("hidden");
  el("curve").setAttribute("d","M"+start.c+" "+start.t+" Q"+start.c+" "+(e.clientY+start.t)*.5+" "+e.clientX+" "+e.clientY);
  return foe
 }
 btn.onpointermove=e=>{
  if(!start||!e.isPrimary||btn.held)return;
  if(!drag&&Math.hypot(e.clientX-start.x,e.clientY-start.y)<9)return;
  if(!drag){if((busy?aimed:handIds[chosen])!==btn.dataset.uid)armNode(btn);drag=true}
  point(e)
 };
 btn.onpointerup=e=>{
  if(!start||btn.held||!drag)return clear();
  const foe=point(e);ignore=performance.now()+400;clear();
  if(zone(e.clientX,e.clientY)&&(!attack(btn.dataset.key)||foe))submitNode(btn,foe);
  else if(busy){aimed=null;showAim()}else select(-1)
 };
 btn.onpointercancel=btn.onlostpointercapture=clear
}
el("fight").addEventListener("click",e=>{
 if(e.target.closest("#cards,#pending"))return;
 const node=handButton(busy?aimed:handIds[chosen]);
 const foe=e.target.closest(".foe");

 if(node&&zone(e.clientX,e.clientY)&&(!attack(node.dataset.key)||foe)){
  e.stopImmediatePropagation();submitNode(node,foe);return
 }
 if(busy){e.preventDefault();e.stopImmediatePropagation()}
},true);
el("pile").addEventListener("close",()=>{if(!busy&&pending.length)resetPending()});

