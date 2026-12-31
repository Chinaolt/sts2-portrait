function enchantKey(k){return k.replace("+","").split("@")[1]}
function markEnchantment(node,k){
 const tag=document.createElement("span");tag.className="enchant";
 tag.textContent=enchantNames[enchantKey(k)]||enchantKey(k);
 node.classList.add("enchanted");node.append(tag);
 node.setAttribute("aria-label",node.getAttribute("aria-label")+" · "+tag.textContent)
}
function detail(k,hex=false){
 const base=k.replace("+",""),toggle=el("upPreview");
 toggle.checked=k.endsWith("+");el("compare").hidden=!canUpgrade(base);
 function display(){
  const key=base+(toggle.checked?"+":""),data=card(key),b=document.createElement("div");
  frame(b,data);el("large").replaceChildren(b);
  const starFee=starCosts[plain(key)+(key.endsWith("+")?"+":"")];
  set("caption",[data[0],data[7]||tiers[data[1]],data[3]==="—"?"不可打出":data[3]+" 费",starFee==null?"":"★ "+starFee].filter(Boolean).join(" · "));
  set("description",key.includes("@SoulsPower")?data[4]:detailText[plain(key)+(key.endsWith("+")?"+":"")]||data[4]);
  if(hex)el("description").textContent+="\n恶咒 · 虚无。幽灵骑士存活时，回合结束仍留在手牌中的这张牌会被消耗。";
  const tag=enchantKey(key);
  const text={SoulsPower:"移除消耗。",Steady:"保留。",Spiral:"额外打出一次。",PerfectFit:"洗牌时放到抽牌堆顶。",Adroit:"获得 1 点格挡。",Momentum:"本场战斗中，每次打出后伤害增加 5 点。",Sharp:"伤害增加 2 点。",Sharp3:"伤害增加 3 点。",Nimble:"格挡增加 2 点。",Swift:"每场首次打出时抽 2 张牌。",Swift1:"每场首次打出时抽 1 张牌。",Sown:"每场首次打出时获得 1 点能量。",Slither:"抽到时费用随机变为 0 到 3。",RoyallyApproved:"固有、保留。",Glam:"每场战斗可以重放一次。"};
  set("enchantInfo",tag?(enchantNames[tag]||tag)+" · "+(text[tag]||""):"")
  explainInto(el("related"),el("description").textContent+" "+el("enchantInfo").textContent,plain(key))
 }
 toggle.onchange=display;display();
 el("focus").showModal();el("focus").scrollTop=0
}
function longPress(node,key){
 let timer,x,y;
 const stop=()=>clearTimeout(timer);
 node.addEventListener("pointerdown",e=>{
  stop();node.held=false;
  if(!e.isPrimary||e.button!==0||busy&&!node.closest("#pile[open]"))return;
  x=e.clientX;y=e.clientY;
  timer=setTimeout(()=>{
   if(!node.isConnected||busy&&!node.closest("#pile[open]"))return;
   node.held=true;typeof key==="function"?key():detail(key,!!node.querySelector(".hexTag"))
  },460)
 });
 node.addEventListener("pointermove",e=>{if(Math.hypot(e.clientX-x,e.clientY-y)>=9)stop()});
 for(const type of ["pointerup","pointercancel","lostpointercapture","pointerleave"])node.addEventListener(type,stop);
 node.addEventListener("contextmenu",e=>e.preventDefault());
 node.addEventListener("click",e=>{if(node.held){e.preventDefault();e.stopImmediatePropagation();node.held=false}},true)
}
function deckView(list,title,options={}){
 if(busy&&!options.forced)return;
 const dialog=el("pile"),max=options.max||1,chosen=new Set(),search=el("findCard"),confirm=el("pickCards");
 const source=list.map((key,i)=>({key,i,d:card(key)})),collator=new Intl.Collator("zh-Hans-u-co-pinyin");
 const cost=d=>d[3]==="X"?10:d[3]==="—"?11:Number(d[3]);
 const positions=new Map();
 if(title==="抽牌堆"){
  (sandbox?battleStart.deck:run.deck).forEach((k,i)=>{
   if(!positions.has(k))positions.set(k,[]);
   positions.get(k).push(i)
  })
 }
 for(const a of source)a.order=positions.get(a.key)?.shift()??(positions.size?10000+a.i:a.i);
 const compares=[(a,b)=>a.order-b.order,(a,b)=>collator.compare(a.d[0],b.d[0])||(a.d[1]||0)-(b.d[1]||0),(a,b)=>cost(a.d)-cost(b.d),(a,b)=>collator.compare(a.d[2],b.d[2])];
 let sort=0,direction=1;
 set("pileTitle",title+" · "+list.length+" 张");el("sortBar").replaceChildren();
 search.value="";search.hidden=list.length<10;
 confirm.hidden=!options.pick;
 function update(){
  set("pileHint",(options.hint||(options.pick?"点击选牌":"点牌查看详情"))+" · 长按查看升级");
  confirm.disabled=chosen.size<(options.min??1);
  set("pickCards",(options.confirm||"确认选择")+"　"+chosen.size+" / "+max);
  for(const b of el("list").children)if(options.pick)b.setAttribute("aria-pressed",String(chosen.has(+b.dataset.pos)))
 }
 function draw(){
  const query=search.value.trim(),grid=el("list");grid.replaceChildren();
  [...el("sortBar").children].forEach((b,i)=>{b.setAttribute("aria-pressed",String(i===sort));b.lastChild.textContent=i===sort?(direction>0?"↑":"↓"):"↕"});
  const rows=source.filter(a=>(a.d[2]+a.d[4]+a.d[0]+(enchantNames[enchantKey(a.key)]||"")).includes(query)).sort((a,b)=>direction*compares[sort](a,b)||a.i-b.i);
  if(!rows.length)set("list",query?"未找到匹配的牌":"当前为空");
  for(const {key,i,d} of rows){
   const b=button(grid,"",()=>{
    if(!options.pick)return detail(key);
    if(chosen.has(i))chosen.delete(i);
    else {if(max===1)chosen.clear();if(chosen.size<max)chosen.add(i)}
    update()
   },"tile");
   b.dataset.pos=i;frame(b,d);longPress(b,key);
   const desc=document.createElement("span");desc.className="summary";desc.textContent=d[4];b.append(desc);
   if(key.endsWith("+"))b.classList.add("plus")
  }
  update();grid.scrollTop=0
 }
 ["获得顺序","类型","耗能","拼音顺序"].forEach((label,i)=>{
  const b=button(el("sortBar"),label,()=>{direction=sort===i?-direction:1;sort=i;draw()});
  b.append(document.createElement("span"))
 });
 confirm.onclick=()=>{if(chosen.size<(options.min??1))return;dialog.close();options.pick([...chosen])};
 el("closePile").onclick=()=>{dialog.close();options.cancel?.()};
 dialog.oncancel=options.cancel?e=>{e.preventDefault();dialog.close();options.cancel()}:null;
 el("closePile").hidden=el("closePile").disabled=!!options.required;
 if(options.required)dialog.oncancel=e=>e.preventDefault();
 search.oninput=draw;draw();dialog.showModal();el("list").scrollTop=0
}


// Use full card models for references, without adding copies to the deck.
function references(text,exclude){
 const seen=new Set(),found=[];
 for(const d of Object.values(db)){
  const [type,,name,,,id]=d;
  if(!name||id===exclude||seen.has(name)||!text.includes(name))continue;
  const explicit=["衍生","诅咒","状态","任务","事件"].includes(type)||text.includes("“"+name+"”")||text.includes("张"+name)||text.includes("获得"+name)||text.includes("加入"+name)||text.includes("「"+name+"」");
  if(!explicit)continue;
  seen.add(name);found.push(card(id+(text.includes(name+"+")&&canUpgrade(id)?"+":"")))
 }
 return found.sort((a,b)=>text.indexOf(a[2])-text.indexOf(b[2]))
}
function definitions(raw){
 const text=raw.replaceAll("不能打出","不能被打出").replaceAll("消耗堆","消耗牌堆");
 const terms=Object.entries(hoverTerms).filter(([name])=>text.includes(name)&&
  (name!=="生成"||text.includes("充能球"))&&(name!=="召唤"||text.includes("奥斯提")));
 if(text.includes("★"))terms.push(["★ 辉星","与能量分别消耗。回合结束时保留剩余辉星，★X 消耗所有辉星。"]);
 if(text.includes("生成")&&!text.includes("充能球"))terms.push(["生成","在战斗中创建新牌。抽取已有的牌不算生成。"]);
 for(const [key,[name,desc]] of Object.entries(powerText)){
  if(!name||name.length<2||!text.includes(name)||!desc||desc.includes("当前战斗中的状态")||terms.some(t=>t[0]===name))continue;
  if(terms.some(t=>t[0].split(" · ")[0]===name)||desc.includes("暂无"))continue;
  const tip=powerInfo(key,1,key==="VulnerablePower"?"敌方":"我方");
  if(!tip[1]||tip[1].includes("{"))continue;
  terms.push([name+(desc.includes("#")||desc.includes("{绝对值}")?" · 1 层":""),tip[1]])
 }
 return terms
}
function explainInto(box,text,exclude){
 box.replaceChildren();box.className="tipStack";
 const cards=references(text+(text.includes("铸造")?" 君王之剑":""),exclude);
 if(exclude&&starCosts[exclude]!=null&&!text.includes("★"))text+=" ★";
 if(cards.length){
  const grid=document.createElement("div");grid.className="refGrid";box.append(grid);
  for(const d of cards){
   const face=document.createElement("div");frame(face,d);grid.append(face);
   const effect=document.createElement("span");effect.className="refEffect";effect.textContent=d[4];face.append(effect)
  }
 }
 for(const [name,desc] of definitions([text,...cards.map(d=>d[4])].join(" "))){
  const row=document.createElement("div"),label=document.createElement("b");
  label.textContent=name;row.className="tipLine";row.append(label,desc);box.append(row)
 }
}
