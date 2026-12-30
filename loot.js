const glyphs=["✦","☾","✿","⚔","◆","⚗","♜","☀","✧","⚙","♠","⚡","❖","◈","✚","⚓"];
function relicIcon(k){
 const index=Object.keys(relicData).indexOf(k),name=relicData[k]?.[0]||k;
 const icon=document.createElement("span");icon.className="relicIcon";
 const symbol=({SongBow:"➶",CrackedCore:"ϟ",BoundPhylactery:"✥",DivineRight:"♛",FencingManual:"⚔",GalacticDust:"✦",LunarPastry:"☽",MiniRegent:"♟",Regalite:"◆",OrangeDough:"●",VitruvianMinion:"✣",BurningBlood:"♨",Anchor:"⚓",SilverCrucible:"♜",Vajra:"⚡",WingedBoots:"➴",Strawberry:"♥",Whetstone:"⚔",HappyFlower:"✿",OldCoin:"◎",BagOfMarbles:"⁙"})[k]||glyphs[(index+16)%16];
 icon.style.setProperty("--h",k==="BurningBlood"?12:((index+3)*137)%360);
 if(!picture(icon,"relic",k==="异鸟宝宝"?"Byrdpip":k==="小异鸟"?"Byrdine":k,"relicArt"))icon.textContent=symbol;
 const tag=document.createElement("small");tag.textContent=name.slice(0,2);icon.append(tag);
 return icon
}
function relicStrip(){
 belt();
 set("relics","遗物 "+(run.owned.length+run.relics.length));
 const bar=el("trinkets"),offset=bar.scrollLeft;bar.replaceChildren();
 for(const key of [...run.owned,...run.relics]){
  const name=relicData[key]?.[0]||key;
  const count=key==="异鸟宝宝"?(run.counts.Byrdpip||0):key==="SilverCrucible"?run.silver:run.counts[key];
  const action=()=>{
   if(busy)return;
   const text=relicData[key]?.[2]||({"天选芝士":"战斗胜利时，最大生命增加 1。","异鸟宝宝":"打出异鸟扑击 6 次后，可在休息处进化为小异鸟。","小异鸟":"异鸟扑击已变为异鸟猛击。小异鸟会在战斗中陪伴你。"}[key]||"事件遗物");
   inspectBox(name,text+(count==null?"":"\n"+(key==="Wuppy"?"剩余生命 ":"当前计数 ")+count+(key==="Wuppy"&&run.wuppyMax?"/"+run.wuppyMax:"")),[back])
  };
  const b=button(bar,"",action);b.append(relicIcon(key));b.setAttribute("aria-label",name);
  if(count!=null)b.dataset.count=count;
  let timer,x,y;
  const stop=()=>clearTimeout(timer);
  b.onpointerdown=e=>{stop();x=e.clientX;y=e.clientY;timer=setTimeout(action,420)};
  b.onpointermove=e=>{if(Math.hypot(e.clientX-x,e.clientY-y)>8)stop()};
  b.onpointerup=b.onpointercancel=b.onpointerleave=stop;b.oncontextmenu=e=>e.preventDefault()
 }
 bar.scrollLeft=offset
}
function chestArt(open){
 const box=document.createElement("div");box.className="chestArt"+(open?" opened":"");
 box.innerHTML='<svg viewBox="0 0 200 136" aria-hidden="true"><defs><linearGradient id="wood" x2="0" y2="1"><stop stop-color="#c86b35"/><stop offset="1" stop-color="#562922"/></linearGradient></defs><ellipse cx="100" cy="121" rx="90" ry="9" fill="#0005"/><g stroke="#e6ae58" stroke-width="4" stroke-linejoin="round"><path fill="url(#wood)" d="M30 63h140l-7 53H37Z"/><path fill="#321c23" d="M20 61l15-17h130l15 17-12 10H32Z"/><g class="lid"><path fill="url(#wood)" d="M22 65Q17 22 50 20h100q33 2 28 45Z"/><path d="M46 65Q42 28 65 21m89 44q4-37-19-44M24 48h152" fill="none"/></g><path d="M48 73l5 43m99-43-5 43" stroke-width="9"/><path fill="#754224" d="M84 63h32v22l-16 10-16-10Z"/></g><circle cx="100" cy="76" r="6" fill="#ffdb77"/></svg>';
 return box
}
function treasure(){
 const empty=run.emptyChest;run.emptyChest=false;
 const id=empty?null:findRelic();
 function display(open){
  const opts=open?[[id?relicName(id)+" · 拿取":"离开",id?()=>grant(id,finish):finish,"primary"]]:[["打开宝箱",()=>display(true),"primary"]];
  if(id&&open)opts.push(["离开",finish,"secondary"]);
  menu("宝箱",!open?"":id?relicData[id][2]:"白银熔炉使这个宝箱变空了。",opts);
  if(open)sfx.play("ui_treasure_a1");
  const art=chestArt(open);
  if(!open)art.onclick=()=>display(true);
  else if(id)art.append(relicIcon(id));
  el("options").prepend(art)
 }
 display(false)
}
function lootPanel(room,gold,potion,leave){
 const rows=[],used=[];
 const count=room==="Elite"?1:room==="Boss"&&has("LavaRock")?2:0;
 function item(icon,label,detail,take){
  const row={icon,label,detail,take};rows.push(row)
 }
 item("◎",(Math.floor(gold*(has("BowlerHat")?1.25:1)))+" 金币","收下金币",done=>{coins(gold);done()});
 for(let i=0;i<count;i++){
  const key=findRelic(null,used);if(!key)break;
  used.push(key);item(key,relicName(key),rankName[relicData[key][1]]+"遗物",done=>menu(relicName(key),relicData[key][2],[["拿取",()=>grant(key,done),"primary"],["返回",show]]))
 }
 if(potion)item("⚗",potions[potion][0],"药水",done=>{
  const take=()=>{run.potions.push(potion);done()};
  if(run.potions.length<slots())return take();
  menu("药水栏已满","替换一瓶已有药水，或返回。",[...run.potions.map((k,i)=>[potions[k][0],()=>{run.potions.splice(i,1);take()}]),["返回",show]])
 });
 function cards(type,label){
  const group=prepareOffer(drops(type));battleStart.perfect=false;
  item("▤",label,"选择一张",done=>{
   showOffer("卡牌奖励",group,done);
   if(has("PaelsWing"))button(el("options"),"献祭给佩尔 · "+(run.sacrifices||0)+"/2",()=>{
    el("choice").close();run.sacrifices=((run.sacrifices||0)+1)%2;
    if(run.sacrifices)done();else relicLoot(1,done)
   })
  })
 }
 cards(room,"卡牌奖励");
 if(room==="Elite"&&has("WhiteStar"))cards("Boss","白星 · 稀有卡牌");
 if(room==="Monster"&&has("PrayerWheel"))cards("Monster","转经轮 · 额外卡牌");
 function show(){
  relicStrip();
  menu("战斗胜利","生命 "+run.hp+" / "+run.max+"　金币 "+run.gold+(rows.length?"":"\n已领取全部奖励"),[
   ...rows.map(row=>[row.label,()=>row.take(()=>{rows.splice(rows.indexOf(row),1);show()}),"lootRow"]),
   [rows.length?"放弃剩余奖励":"继续",()=>{battleStart.perfect=false;leave()},rows.length?"secondary":"primary"]]);
  rows.forEach((row,i)=>{
   const b=el("options").children[i],icon=document.createElement("span"),sub=document.createElement("small");
   icon.textContent=row.icon;sub.textContent=row.detail;
   b.prepend(relicData[row.icon]?relicIcon(row.icon):row.icon==="⚗"?(artImage("potion",potion,"lootVial")||icon):icon);b.append(sub)
  })
 }
 show()
}
