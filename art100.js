const artKey=s=>String(s).replace(/[^a-z0-9]/gi,"").toLowerCase();
const artBase=location.protocol==="file:"?"./":location.hostname==="portrait.invalid"?"/":location.pathname+"/";
function artURL(group,id){
 if(group==="pose")id=({DevotedSculptor:"devotedscultpor",LivingFog:"livingsmog",Flyconid:"flyingmushrooms",TrackerRubyRaider:"rubyraidertracker",DecimillipedeSegmentBack:"decimillipede3",DecimillipedeSegmentFront:"decimillipede2",DecimillipedeSegmentMiddle:"decimillipede1",MysteriousKnight:"flailknight"})[id]||id;
 if(group==="relic"&&id==="YummyCookie")id+=""+(selectedRole==="Necrobinder"?"necro":selectedRole);
 if(group==="potion"){
  if(id==="ArtifactPower")return artURL("power",id);
  id=({StrengthPower:"StrengthPotion",block:"BlockPotion",DexterityPower:"DexterityPotion",energy:"EnergyPotion"})[id]||id
 }
 if(group==="event"&&id==="TheLanternKey")return artURL("card","LanternKey");
 const key=group+"-"+artKey(id);
 return artwork.has(key)?artBase+"art-"+key+".webp":""
}
function artImage(group,id,style="picture"){
 const src=artURL(group,id);if(!src)return null;
 const img=document.createElement("img");img.className=style;img.alt="";img.draggable=false;img.loading="lazy";img.decoding="async";img.src=src;
 img.onerror=()=>img.remove();return img
}
function picture(node,group,id,style){
 const img=artImage(group,id,style);if(!img)return;
 node.replaceChildren(img);return img
}
function artCard(node,id){
 const frame=node.querySelector(".art");
 if(!frame)return;
 const img=picture(frame,"card",id,"cardArt");
 if(img)frame.removeAttribute("aria-label");
 const color=moreKeys[id]||(hunterKeys.includes(id)?"Silent":regentKeys.includes(id)?"Regent":node.style.getPropertyValue("--outer")==="#bc3836"?"Ironclad":"Colorless");
 const cost=node.querySelector(".cap em");
 if(cost&&cost.textContent!=="—"&&!cost.textContent.includes("★")){
  const file=artURL("ui",color+"energyicon");
  if(file){cost.classList.add("energyArt");cost.style.setProperty("--coin","url("+file+")")}
 }
}
function creatureArt(btn,key,i){
 const part=key==="Crusher"||key==="Rocket";
 const tag=btn.querySelector(".sigil"),pic=artImage("pose",part?"KaiserCrab":key,"foePic")||(nodes[current]?.type==="Boss"?artImage("boss",(nodes[current].boss||run.boss)+"icon","foePic"):null);
 if(part&&pic){pic.classList.add("crabPart",key);pic.alt="帝皇蟹"}
 if(pic){tag.textContent=String.fromCharCode(65+i);tag.append(pic);tag.classList.add("posed")}
}
function eventArt(title){
 el("sceneArt")?.remove();
 const key=title.startsWith("？")?Object.keys(events).find(k=>title.includes(events[k])):null;
 const pic=key?artImage("event",key):null;
 if(pic){pic.id="sceneArt";el("body").before(pic)}
}
function drawAllies(raw){
 const box=el("friends"),state=split(raw||"").map(x=>x.split("~")),cool=Math.max(0,Number(state.find(x=>x[0]==="Soldier")?.[1]||0));
 const old=new Map([...box.children].map(b=>[b.dataset.pet,+b.dataset.hp]));
 box.replaceChildren();
 if(!sandbox&&has("Wuppy")&&!state.some(x=>x[0]==="Wuppy"))state.push(["Wuppy",run.counts.Wuppy||0,run.wuppyMax||60,0,""]);
 for(const [k,h,max,guard,rawStatus] of state){
  if(k==="Soldier")continue;
  const statuses=split(rawStatus||"",";").map(s=>{const [power,n]=s.split(":");const [name,text]=powerInfo(power,n,"友方")||[power,""];return name+" "+n+"　"+text});
  const name=({Osty:"奥斯提",Wuppy:"瓦皮",Byrdpip:"异鸟宝宝",ByrdineMonster:"小异鸟",PaelsLegion:"佩尔的士兵"})[k]||monsterNames[k]||k;
  const alive=+h>0,hasLife=+max<9999&&k!=="PaelsLegion"&&k!=="Byrdpip";
  const value=k==="PaelsLegion"?(cool?"休眠 "+cool+" 回合":"就绪"):k==="Byrdpip"?"扑击 "+(run.counts.Byrdpip||0)+"/6":hasLife?(alive?"♥ "+h+(k==="Osty"?"":" / "+max):"倒下")+(+guard?"　⬟ "+guard:""):"同行";
  const note=k==="Osty"?"替你承受攻击伤害，召唤可增加生命。":k==="Byrdpip"?"每打出一次异鸟扑击，进度增加 1。满 6 次后可在休息处进化。":relicData[k]?.[2]||"";
  const tip=[value,note,...statuses].filter(Boolean).join("\n");
  const show=()=>{if(!busy)inspectBox(name,tip,[back])};
  const b=button(box,"",()=>{if(!b.held)show()},"ally");b.dataset.pet=k;b.dataset.hp=h;b.setAttribute("aria-label",name+" "+value);b.title=tip;
  const img=k==="Byrdpip"?artImage("relic",k):artImage("pose",k==="ByrdineMonster"?"Byrdine":k);if(img)b.append(img);
  const label=document.createElement("span"),v=document.createElement("b");v.textContent=value;label.append(name,v);b.append(label);
  if(hasLife){
   b.classList.toggle("fallen",!alive);
   if(k!=="Osty")b.style.setProperty("--life",Math.max(0,h*100/Math.max(1,max))+"%");
   if(old.get(k)>+h){b.classList.add("petHurt");sfx.play(!alive&&k==="Osty"?"osty_die":"hitimpact_base_light",.5,180)}
  }
  longPress(b,show)
 }
 box.hidden=!box.childElementCount
}
