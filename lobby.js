let firstAct="forest";
function chooseFirstAct(box){
 const row=document.createElement("div");row.className="firstAct";row.setAttribute("role","group");row.setAttribute("aria-label","选择第一幕");
 const label=document.createElement("small");label.textContent="第一幕";row.append(label);
 for(const [id,title] of [["forest","密林"],["underdocks","暗港"]]){
  const b=button(row,title,()=>{firstAct=id;for(const item of row.querySelectorAll("button"))item.setAttribute("aria-pressed",String(item===b))});
  b.dataset.act=id;b.setAttribute("aria-pressed",String(firstAct===id))
 }
 box.append(row)
}
let originalEnabled=false;
try{originalEnabled=(location.hostname==="portrait.invalid"?localStorage.getItem("original"):desktopSlot(undefined,"/original"))==="1"}catch{}
function contentOption(box){
 const line=document.createElement("label");line.className="contentOption";
 line.innerHTML='<input type="checkbox" id="original">是否开启原创内容';
 const toggle=line.firstChild;toggle.checked=originalEnabled;
 toggle.onchange=()=>{
  originalEnabled=toggle.checked;
  const v=originalEnabled?"1":"0";
  try{if(location.hostname==="portrait.invalid")localStorage.setItem("original",v);else desktopSlot(v,"/original")}
  catch{line.append("（仅本次有效）")}
 };
 box.append(line)
}
const jobs=[
 ["Ironclad","铁甲战士","⚔","#f17552","红色",80,"BurningBlood",5,4,["Bash"],["BloodPotion","SoldiersStew","Ashwater"]],
 ["Silent","静默猎手","☾","#8fcd8a","绿色",70,"RingOfTheSnake",5,5,["Neutralize","Survivor"],["PoisonPotion","GhostInAJar","CunningPotion"]],
 ["Regent","储君","♛","#ffba58","橙色",75,"DivineRight",4,4,["FallingStar","Venerate"],["StarPotion","KingsCourage","CosmicConcoction"]],
 ["Necrobinder","亡灵契约师","✥","#dd97dd","紫色",66,"BoundPhylactery",4,4,["Bodyguard","Unleash"],["PotionOfDoom","PotOfGhouls","BoneBrew"]],
 ["Defect","故障机器人","◉","#62cefa","蓝色",75,"CrackedCore",4,4,["Zap","Dualcast"],["FocusPotion","PotionOfCapacity","EssenceOfDarkness"]],
 ["Fool","愚者","✧","#dfdbbd","金色",77,"SongBow",5,4,["FoolishShot"],["PrecisionPotion","BottledSong","CrystallineEuphoria"]]
].map(([id,name,icon,tint,color,hp,starter,hits,blocks,extra,brews])=>({id,name,icon,tint,color,hp,starter,brews,deck:[...Array(hits).fill("Strike"+id),...Array(blocks).fill("Defend"+id),...extra]}));
const roster=jobs.map(({name,icon,tint,hp,starter})=>[name,icon,tint,hp+" / "+hp+"　　◆　99 金币",relicData[starter][0],relicData[starter][2]]);
function front(screen=0,index=0,level=0){
 const panel=el("lobby");panel.hidden=false;panel.className="page"+screen;
 panel.style.setProperty("--tone",roster[index][2]);panel.style.setProperty("--scenery","url("+artURL("pose","mainmenubottom")+")");
 panel.innerHTML='<div class="vista"><svg viewBox="0 0 400 800" preserveAspectRatio="xMidYMid slice"><circle cx="272" cy="200" r="116" fill="#ffe5a0" opacity=".68"/><path fill="#446066" d="M0 315L71 239 87 260 111 242 170 355 330 285 400 250V800H0Z"/><path fill="#1c3741" d="M0 300L48 363 76 339 166 402 400 287V800H0Z"/><path fill="#122431" d="M129 595L211 319 202 308 233 290 240 236 221 212 255 202 269 120 260 116 278 104 283 28 293 102 312 105 302 125 317 193 339 184 324 214 340 269 380 254 357 293 400 479V800H0V435Z"/><path fill="#ffd182" d="M279 145h6v24h-6zm-15 97h7v16h-7zm37-10h6v15h-6zm-28 79h10v34h-10z"/><path fill="#0c1924" d="M0 459Q107 485 210 412T400 394V800H0Z"/></svg></div>';
 const box=document.createElement("section");panel.append(box);
 const add=(text,fn,style="")=>{const b=button(box,text,fn,style);b.disabled=!fn;return b};
 if(screen===0){
  box.innerHTML='<small>'+(originalEnabled?"密林或暗港　／　巢穴　／　荣耀　＋　原创":"密林或暗港　／　巢穴　／　荣耀")+'</small><h1>杀戮尖塔 <em>Ⅱ</em></h1>';
  if(checkpoint)add(JSON.parse(checkpoint).mapOnly?(JSON.parse(checkpoint).run.act===3?"继续第三幕":"继续第二幕"):"继续战斗",quickSL,"primary");
  add("开始游戏",()=>front(1),"primary");add("图鉴",null);add("设置",()=>front(3));
  add("退出",()=>{if(location.hostname==="portrait.invalid")location.href="portrait:exit";else{window.close();if(!window.closed)panel.querySelector("small").textContent="请关闭此标签页和启动窗口"}});
  if(localStorage.getItem("fault075"))add("上次错误报告",()=>reportMenu());
  const v=document.createElement("small");v.textContent="竖屏试玩版　v1.0.3";box.append(v);return
 }
 if(screen===3){
  box.innerHTML="<h2>开局设置</h2>";
  sfx.settings(box);contentOption(box);
  const info=document.createElement("p");info.textContent="默认前往巢穴。开启后，第一幕通关也可选择原创第二幕「潮汐铸城」。仅对新开局生效。";box.append(info);
  add("返回",()=>front(),"primary");return
 }
 if(screen===1){
  box.innerHTML="<h2>选择模式</h2>";
  chooseFirstAct(box);add("单人模式",()=>front(2),"primary");add("自定义模式",null);contentOption(box);add("返回",()=>front());return
 }
 const [name,icon,color,hp,relic,desc]=roster[index];
 box.innerHTML='<h2>选择角色</h2><div class="seal"><span>'+icon+'</span></div><h1>'+name+'</h1><p>'+(hp?"♥　"+hp:"暂未开放")+'</p><div class="lore"><b>'+(relic||"未解锁")+'</b><br>'+(desc||"")+'</div><div id="portraits"></div><div id="ascent"></div>';
 picture(box.querySelector(".seal"),"pose",jobs[index].id,"heroPose");
 roster.forEach(([label,mark,tint],i)=>{
  const b=button(el("portraits"),mark,()=>{sfx.play("character_select_"+(jobs[i].id==="Fool"?"fool_a":jobs[i].id.toLowerCase()));front(2,i,level)});b.style.setProperty("--badge",tint);
  b.setAttribute("aria-pressed",String(i===index));b.setAttribute("aria-label",label);
  picture(b,"select","charselect"+jobs[i].id,"faceArt");
  const caption=document.createElement("small");caption.textContent=label;b.append(caption)
 });
 const a=el("ascent");button(a,"‹",()=>front(2,index,level-1)).disabled=!level;
 const n=document.createElement("b");n.textContent="进阶　A"+level;a.append(n);
 button(a,"›",()=>front(2,index,level+1)).disabled=level===10;
 const unlocked=roleLevel(jobs[index].id),locked=level>unlocked;
 const note=document.createElement("p");note.className="ascNote";note.textContent=levels[level].join(" · ")+(level>1?"（含此前进阶）":"");box.append(note);
 const launch=practice=>{setRole(jobs[index].id);selectedAsc=level;testAsc=practice;panel.hidden=true;fresh()};
 add(locked?"通关 A"+(level-1)+" 解锁":"出发 · "+(firstAct==="underdocks"?"暗港":"密林")+" A"+level,locked?null:()=>launch(false),"primary");
 if(locked)add("测试 A"+level+" · 不解锁进阶",()=>launch(true));
 add("返回",()=>front(1))
}
function inspectBox(title,text,opts){
 const d=el("inspect");d.replaceChildren();
 for(const [tag,copy] of [["h3",title],["p",text]]){const t=document.createElement(tag);t.textContent=copy;d.append(t)}
 if(text!=="关联卡牌与关键词"){
  const panel=document.createElement("section");explainInto(panel,text);
  if(panel.childElementCount)d.append(panel)
 }
 for(const [label,fn,style] of opts)button(d,label,()=>{d.close();fn?.()},style).disabled=!fn;
 d.showModal()
}
function belt(){
 const row=el("belt");row.replaceChildren();
 el("fight").style.setProperty("--holsters",Math.min(row.clientWidth*.63,slots()*(row.clientHeight+4))+"px");
 const colors={GlowwaterPotion:"#7fe7fe",block:"#6eccef",StrengthPower:"#ed6241",DexterityPower:"#86d45c",energy:"#ffd551",ArtifactPower:"#d780ff",Ambergris:"#e2c288",PotionShapedRock:"#bbb7b0"};
 for(let i=0;i<slots();i++){
  const k=run.potions[i],label=k?potions[k][0]:"空药水槽";
  const b=button(row,"",()=>{if(!busy&&k)inspectPotion(i)});
  b.disabled=!k;b.title=label;b.setAttribute("aria-label",label);
  b.innerHTML='<svg viewBox="0 0 42 42"><path d="M6 17Q21 9 36 17L33 38Q21 43 9 38Z" fill="#4b2f26" stroke="#b27b46"/>'+(k?'<path fill="#b67a48" d="M16 1h10v8H16z"/><path fill="#172a35" stroke="#f7dfb1" stroke-width="1.6" d="M14 7h14v4h-2v4a12 12 0 1 1-10 0v-4h-2Z"/><path fill="'+(colors[k]||'hsl('+(commonPotions.indexOf(k)*137%360)+' 74% 64%)')+'" d="M11 22Q16 19 21 22T31 22A10.4 10.4 0 1 1 11 22"/><path d="M14 22l3-4" stroke="white" stroke-width="2" stroke-linecap="round"/>':'')+'<path fill="#885131" stroke="#db9a51" d="M4 27q17 6 34 0l-1 8q-16 6-32 0Z"/><circle cx="21" cy="34" r="2" fill="#ffdf8b"/></svg>';
  if(k){picture(b,"potion",k,"potionArt");const badge=document.createElement("span");badge.textContent=label.slice(0,2);badge.className="bottleName";b.append(badge)}
 }
}
function inspectPotion(i){
 const k=run.potions[i];if(!k)return;
 const combatUse=!sandbox&&!el("fight").hidden&&result==="play"&&!el("choice").open;
 const fieldUse=!sandbox&&!combatUse&&(potions[k][5]==="AnyTime"||k==="Ambergris");
 const use=k!=="FairyInABottle"&&(combatUse||fieldUse);
 const desc=potions[k][3]||{GlowwaterPotion:"消耗所有手牌，抽10张牌。",Ambergris:"回复 50% 最大生命并获得额外回合",PotionShapedRock:"对指定敌人造成 15 点伤害",block:"获得 12 点格挡",energy:"获得 2 点能量",StrengthPower:"获得 2 点力量",DexterityPower:"获得 2 点敏捷",ArtifactPower:"获得 1 层人工制品"}[k];
 inspectBox(potions[k][0]+' · '+tiers[potions[k][2]],desc,[[use?"使用":k==="FairyInABottle"?"自动触发":"仅战斗中可用",use?()=>{
  if(!fieldUse)return drink(i);
  run.potions.splice(i,1);if(k==="EntropicBrew")gainPotions(slots());else if(k==="FruitJuice")gainMax(5);else heal(Math.floor(run.max*(k==="Ambergris"?.5:.2)));
  belt();if(el("fight").hidden){save();set("vitals","生命 "+run.hp+"/"+run.max+"　金币 "+run.gold)}else heroBar(run.hp,run.max,playerState[2])
 }:null,"primary"],["丢弃",sandbox?null:()=>{run.potions.splice(i,1);belt();if(combatUse&&k==="FairyInABottle")act("potion,DiscardFairy,0,0,0");if(!el("choice").open&&el("fight").hidden)save()}],back])
}
