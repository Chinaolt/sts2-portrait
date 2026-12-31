const powerLabels={...translated,RingingPower:["昏眩","本回合最多打出一张牌。"],PyrePower:["薪火之源","每回合额外获得能量。"],DemonFormPower:["恶魔形态","回合开始时按层数获得力量。"],BarricadePower:["壁垒","回合开始时保留格挡。"],NoDrawPower:["无法抽牌","本回合不能再抽牌。"],ShrinkPower:["缩小","攻击效果降低。"],ArtifactPower:["人工制品","抵消负面状态。"],IllusionPower:["幻象","影响受到的伤害。"],InfestedPower:["寄生","与感染牌和扭动虫相关。"],MinionPower:["爪牙","依附于首领的随从。"],PlowPower:["冲撞","由仪式兽的行动触发。"],SlipperyPower:["滑溜","限制单次受到的伤害。"],SlowPower:["缓慢","出牌会影响其受伤倍率。"],TerritorialPower:["领地意识","多尼斯异鸟的特殊状态。"],ConstrictPower:["紧缠","我方回合结束时受到等同层数的伤害，可用格挡抵消。"],TangledPower:["缠绕","影响出牌。"]};
const monsterNames={...underdocks.Monsters,BattleFriendV1:"训练假人",BattleFriendV2:"训练假人",BattleFriendV3:"训练假人",...glory.Monsters,...hive.Monsters,...tideNames,FuzzyWurmCrawler:"毛绒伏地虫",Nibbit:"小啃兽",ShrinkerBeetle:"缩小甲虫",LeafSlimeM:"树叶史莱姆（中）",LeafSlimeS:"树叶史莱姆（小）",TwigSlimeS:"树枝史莱姆（小）",TwigSlimeM:"树枝史莱姆（中）",CubexConstruct:"方柱构装体",Flyconid:"飞蝇菌子",Fogmog:"雾菇",Inklet:"墨宝",Mawler:"蛮兽",SnappingJaxfruit:"闪光贾克斯果",AxeRubyRaider:"劫掠者斧手",AssassinRubyRaider:"劫掠者刺客",BruteRubyRaider:"劫掠者暴徒",CrossbowRubyRaider:"劫掠者弩手",TrackerRubyRaider:"劫掠者追踪手",SlitheringStrangler:"蛇行扼杀者",VineShambler:"藤蔓蹒跚者",BygoneEffigy:"旧日雕像",Byrdonis:"多尼斯异鸟",PhrogParasite:"异蛙寄生虫",Wriggler:"扭动虫",EyeWithTeeth:"利齿之眼",KinPriest:"同族神官",KinFollower:"同族信徒",Vantom:"墨影幻灵",CeremonialBeast:"仪式兽"};
const names="毛绒伏地虫 小啃兽 缩小甲虫 史莱姆群 方柱构装体 飞蝇菌子 雾菇 墨宝群 蛮兽 小啃兽双组 甲虫与伏地虫 劫掠者团伙 史莱姆群 蛇行扼杀者 闪光贾克斯果 藤蔓蹒跚者 旧日雕像 多尼斯异鸟 异蛙寄生虫 仪式兽 同族小队 墨影幻灵".split(" ");
const extras=[
 ["状态",null,"呼唤",1,"回合结束时若在手牌中，失去6点生命。","Beckon"],
 ["状态",null,"灼伤","—","回合结束时在手牌中，受到2点伤害。","Burn"],
 ["状态",null,"凋萎","—","回合结束时在手牌中，受到3点伤害。","Wither"],
 ["状态",null,"狂乱逃离",1,"远离。沙坑计数加1，此牌耗能加1。","FranticEscape"],
 ["状态",null,"毒素","—","不能打出。回合结束时若仍在手牌中，受到5点伤害。","Toxic"],
 ["攻击",0,"打击",1,"造成 6 点伤害。","StrikeIronclad"],
 ["技能",0,"防御",1,"获得 5 点格挡。","DefendIronclad"],
 ["攻击",0,"痛击",2,"造成 8 点伤害，施加 2 层易伤。","Bash"],
 ["状态",null,"晕眩","—","不能打出。虚无。","Dazed"],
 ["状态",null,"感染","—","在你的回合结束时，如果这张牌在你的手牌中，你受到3点伤害。不能打出。","Infection"],
 ["状态",null,"黏液",1,"抽1张牌。消耗。","Slimed"]
];
const db=Object.fromEntries([...extras,...samples].map(v=>[v[5],v]));
const untrained=k=>k.replace(/~\d+/,"");
const plain=k=>untrained(k).replace("+","").split("@")[0];
const enchantNames={SoulsPower:"灵魂之力",Steady:"稳定",Spiral:"涡旋",PerfectFit:"完美契合",Adroit:"伶俐",Momentum:"动量 5",Sharp3:"锋利 3",RoyallyApproved:"王室认证",Swift1:"迅捷 1",Glam:"华彩",Sharp:"锋利 2",Nimble:"灵巧 2",Swift:"迅速 2",Sown:"播种",Slither:"蛇行"};
function card(k){
 if(k.includes("~")){
  const d=card(untrained(k)).slice(),gain=Number(k.match(/~(\d+)/)[1]);
  d[4]=d[4].replace(/\d+/,n=>String(Number(n)+gain));d[5]=k;return d
 }
 if(k.includes("@")){
  const d=card(plain(k)+(k.endsWith("+")?"+":"")).slice();
  if(k.includes("@SoulsPower"))d[4]=d[4].replace(/(^|。)\s*消耗。/g,"$1");
  
  d[5]=k;return d
 }
 return upgraded(k)||db[k]||["状态",null,k,"—","未收录",k]
}
const cn=k=>card(k)[2],attack=k=>plain(k)==="SovereignBlade"&&playerState[4]?.includes("SeekingEdgePower")?false:aims[plain(k)]??(card(k)[0]==="攻击"||card(k)[6]==="攻击");
let selectedRole="Ironclad",rewards;
const job=()=>jobs.find(j=>j.id===selectedRole),roleName=()=>job().name,startDeck=()=>job().deck;
const isSilent=()=>selectedRole==="Silent",isRegent=()=>selectedRole==="Regent";
const starterCards=()=>["Strike"+selectedRole,"Defend"+selectedRole];
const roleOf=k=>moreKeys[k]||(hunterKeys.includes(k)?"Silent":regentKeys.includes(k)?"Regent":"Ironclad");
const rolePool=role=>samples.filter(d=>["攻击","技能","能力"].includes(d[0])&&!d[7]&&roleOf(d[5])===role);
function setRole(role){
 selectedRole=jobs.some(j=>j.id===role)?role:"Ironclad";
 rewards=rolePool(selectedRole);
 commonPotions=Object.keys(potionPool).filter(k=>!jobs[0].brews.includes(k)).concat(job().brews);
}
setRole("Ironclad");
let selectedAsc=0,testAsc=false;
const asc=()=>run?.ascension||0;
const ascMap=(name,n)=>n?name+":"+n:name;
const goldDrop=n=>asc()>=3?Math.floor(n*.75):n;
const travelText=()=>asc()>=2?"回复已损失生命的 80%":"回复全部生命";
function rewardPool(base){
 return has("DingyRug")?[...new Map([...base,...samples.filter(d=>d[0]==="无色"&&[1,2].includes(d[1]))].map(d=>[d[5],d])).values()]:base
}
function drops(room,count=3,shopType=null){
 const list=[],elite=room==="Elite",shop=room==="Shop",scarce=asc()>=7;
 for(let i=0;i<count;i++){
  const roll=gameRandom()*100,rare=(elite?10:shop?9:3)*(scarce?.5:1)+(run.rare??-5);
  const rank=room==="Boss"||roll<rare?2:roll<rare+(elite?40:37)?1:0;
  const available=shop?rewards:rewardPool(rewards);
  const eligible=available.filter(d=>!list.some(x=>x[5]===d[5])&&(!shop||d[0]===(shopType||["攻击","攻击","技能","技能","能力"][i])));
  const d=pick(eligible.filter(d=>d[1]===rank))||pick(eligible);
  const upgradeChance=(run.act-1)*(scarce?.125:.25);
  list.push(!shop&&rank!==2&&upgradeChance>0&&canUpgrade(d[5])&&gameRandom()<upgradeChance?Object.assign([...d],{natural:true}):d);
  if(!shop)run.rare=rank===2?-5:Math.min(40,(run.rare??-5)+(scarce?.5:1))
 }
 return list
}
const split=(s,sep=",")=>s?s.split(sep):[],pick=a=>a[Math.floor(gameRandom()*a.length)];
function shuffle(a){a=[...a];for(let i=a.length-1;i>0;i--){let j=Math.floor(gameRandom()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a}
const roomText={Ancient:"涅奥",Monster:"普通战斗",Unknown:"问号事件",Treasure:"宝箱",RestSite:"休息处",Shop:"商人",Elite:"精英",Boss:"首领"};
const symbols={Ancient:"✦",Monster:"⚔",Unknown:"？",Treasure:"▣",RestSite:"♨",Shop:"＄",Elite:"★",Boss:"♛"};
let run,nodes={},busy=false,chosen=-1,hand=[],foes=[],notice="",result="",sandbox=false,current="",currentMob="",battleStart,allowed=[],frail=false;
function button(parent,text,handler,style=""){
 const b=document.createElement("button");b.textContent=text;b.className=style;b.onclick=handler;parent.append(b);return b
}
function menu(title,body,opts){
 if(busy)return;
 set("title",title);
 if(nodes?.[current]&&!sandbox&&!run.finished&&el("lobby").hidden)button(el("title"),"查看路线",previewRoute,"routeLink");
 eventArt(title);set("body",body);const box=el("options");box.replaceChildren();
 for(const [label,fn,style] of opts)button(box,label,()=>{if(busy)return;el("choice").close();fn()},style).disabled=!fn;
 if(title.startsWith("？")){
  const context=[body,...opts.map(o=>o[0])].join(" ");
  const open=()=>{
   inspectBox(title,"关联卡牌与关键词",[back]);
   const panel=document.createElement("section");el("inspect").lastElementChild.before(panel);
   explainInto(panel,context)
  };
  if(references(context).length||definitions(context).length){
   el("body").textContent+="\n长按选项查看关联说明";
   for(const b of box.children)longPress(b,open);
   button(el("body"),"查看说明",open,"tipOpen")
  }
 }
 const d=el("choice"),loot=title==="战斗胜利";
 el("eventBar")?.remove();
 d.classList.toggle("eventWindow",title.startsWith("？"));
 if(title.startsWith("？")){
  relicStrip();
  const hdr=document.createElement("header");hdr.id="eventBar";
  const stats=document.createElement("strong");stats.textContent="生命 "+run.hp+" / "+run.max+"　　金币 "+run.gold;hdr.append(stats);
  for(const id of ["belt","trinkets"]){
   const row=el(id).cloneNode(true);row.removeAttribute("id");row.classList.add("eventItems");
   [...row.children].forEach((b,i)=>{b.onclick=()=>el(id).children[i]?.click()});hdr.append(row)
  }
  d.prepend(hdr)
 }
 d.classList.toggle("lootWindow",loot);
 if(loot)d.style.setProperty("--lootTop",el("belt").getBoundingClientRect().bottom+"px");
 if(!d.open)loot?d.show():d.showModal();
 d.scrollTop=0
}
el("choice").oncancel=e=>e.preventDefault();
const back=["返回",()=>{},"secondary"];
el("deck").onclick=()=>deckView(sandbox?battleStart.deck:run.deck,"牌组");
async function post(data){
 const resp=await fetch(location.href,{method:"POST",body:data,signal:AbortSignal.timeout(18000)});
 if(!resp.ok)throw Error();return resp.text()
}
function save(){if(run.act>=2&&!run.finished)storeStart(JSON.stringify({mapOnly:true,run,nodes}));try{sessionStorage.setItem("forest5",JSON.stringify({run,nodes}))}catch{}}
async function fresh(){
 if(busy)return;storeStart(null);busy=true;const docks=firstAct==="underdocks";set("floor",docks?"生成暗港地图…":"生成密林地图…");
 try{
 const raw=await post(ascMap(docks?"underdocks":"map",selectedAsc));nodes={};
 for(const line of raw.trim().split("\n")){
  const [id,type,links]=line.split("|"),[x,y]=id.split("_").map(Number);
  nodes[id]={id,type,x,y,links:split(links)}
 }
 const initial=startDeck(),hp=job().hp;
 run={role:selectedRole,ascension:selectedAsc,practice:testAsc,potionOdds:40,chapter:firstAct,firstAct,act:1,original:originalEnabled,owned:[job().starter],counts:{},lifts:0,books:0,hp,max:hp,gold:99,deck:watchDeck(selectedAsc>=5?[...initial,"AscendersBane"]:[...initial]),path:[],weak:shuffle(pool.slice(0,4)).slice(0,3),normal:shuffle(pool.slice(4,16)),elites:shuffle(pool.slice(16,19)),boss:pick(pool.slice(19)),seen:[],rare:-5,potions:[],relics:[],removal:selectedAsc>=6?100:75,finished:false};
 if(docks)Object.assign(run,{weak:shuffle(Object.keys(underdocks.WeakEncounters)).slice(0,3),normal:shuffle(normalGroup()),elites:shuffle(eliteGroup()),boss:pick(Object.keys(underdocks.BossEncounters))});
 busy=false;save();world()
 }catch{busy=false;menu("无法生成地图","请重试。电脑版请检查本地 .NET 9 环境。",[["重试",fresh]])}finally{busy=false}
}
function world(jump=false){
 if(!jump)sfx.play("map_open",.38,900);
 jump=jump===true;
 if(busy)return;
 randomState=0;sandbox=false;chosen=-1;current="";el("world").hidden=false;el("fight").hidden=true;
 relicStrip();
 const here=nodes[run.path.at(-1)],next=run.finished?[]:here?[...here.links]:Object.keys(nodes).filter(k=>nodes[k].type==="Ancient");
 applyTheme();
 const port=isPort(),[shortName,heading]=chapterHeading(run),layout=mapLayout(nodes);
 set("turn",shortName+" · A"+asc());set("floor",here?"第 "+(here.y+1)+" / "+layout.rows+" 层":heading);
 set("vitals","生命 "+run.hp+"/"+run.max+"　金币 "+run.gold);
 if(here&&run.flights&&!run.finished)for(const n of Object.values(nodes))if(n.y===here.y+1&&!next.includes(n.id))next.push(n.id);
 drawRoute(el("paper"),layout,here,next,jump,false);
 const {xy}=layout;
 const route=el("route");route.replaceChildren();
 if(jump){
  set("floor","点选任意节点");button(route,"取消跳转",()=>world())
 }else{
 if(run.finished)button(route,run.hp?(isGlory()?"三幕通关 · 新开一局":run.act===2?"两幕通关 · 新开一局":(isDocks()?"暗港":"密林")+"通关 · 新开一局"):"本局结束 · 重新出发",fresh);
 next.map(id=>nodes[id]).sort((a,b)=>a.x-b.x).forEach(n=>button(route,(next.length>1?"第"+(n.x+1)+"列 · ":"")+(port&&n.type==="Ancient"?"抵达港口 · 领取补给":roomLabel(n)),()=>enter(n)));
 }
 el("trail").scrollTop=xy(here||{x:0,y:0})[1]-el("trail").clientHeight*.75;
}

function previewRoute(){
 const here=nodes[current],layout=mapLayout(nodes),next=[...here.links];
 if(run.flights)for(const n of Object.values(nodes))if(n.y===here.y+1&&!next.includes(n.id))next.push(n.id);
 const d=document.createElement("dialog");d.className="routePreview";
 d.innerHTML='<div class="routeHead"><b>查看路线 · 第 '+(here.y+1)+' 层</b><button>返回</button></div><div class="routeScroll"><div class="routePaper"></div></div><small>青框为当前位置　金色为下一步可选路线</small>';
 d.querySelector("button").onclick=()=>d.close();d.onclose=()=>d.remove();
 drawRoute(d.querySelector(".routePaper"),layout,here,next,false,true);
 document.body.append(d);d.showModal();
 const scroll=d.querySelector(".routeScroll");scroll.scrollTop=layout.xy(here)[1]-scroll.clientHeight*.78
}
function drawRoute(paper,layout,here,next,jump,preview){
 const {xy,height,rows,columns}=layout;
 paper.style.height=height+"px";
 paper.style.setProperty("--columns",columns-1);
 paper.innerHTML='<svg viewBox="0 0 100 '+height+'" preserveAspectRatio="none"></svg>';
 const svg=paper.firstChild;
 for(const n of Object.values(nodes)){
  const [x,y]=xy(n);
  for(const id of n.links){
   const [xx,yy]=xy(nodes[id]),line=document.createElementNS(svg.namespaceURI,"line"),active=n===here||run.path.some((key,i)=>key===n.id&&run.path[i+1]===id);
   for(const [k,v] of Object.entries({x1:x,y1:y,x2:xx,y2:yy,stroke:active?"#ddb876":"#436359","stroke-width":active?2.5:1.5,"vector-effect":"non-scaling-stroke","stroke-dasharray":active?"none":"4 3"}))line.setAttribute(k,v);
   svg.append(line)
  }
  const b=button(paper,symbols[n.type]||"·",()=>enter(n,jump));
  const marker=n.type==="Ancient"?"ancientnode"+(run.ancient||"Neow"):"map"+({Treasure:"chest",RestSite:"rest"}[n.type]||n.type);
  if(n.type==="Boss"){
   const boss=n.boss||run.boss||"";
   picture(b,"boss",boss+"icon","mapArt")||picture(b,"pose",boss.replace(/Boss$/,""),"mapArt")
  }else picture(b,"map",marker,"mapArt");
  if(n.spoils||n.history){b.textContent=n.spoils?"💰":"🔑";b.style.borderColor="#fd4"}
  b.dataset.type=n.type;b.style.left=x+"%";b.style.top=y+"px";b.title="第 "+(n.y+1)+" 层 · "+roomLabel(n)+" · 第 "+(n.x+1)+" 列";
  b.setAttribute("aria-label",b.title);b.disabled=!jump&&!next.includes(n.id);if(preview){b.onclick=null;b.inert=true;b.tabIndex=-1}
  b.className=jump?"next":n===here?"here":run.path.includes(n.id)?"visited":b.disabled?"":"next"
 }
 for(let i=0;i<rows;i++){const span=document.createElement("small");span.textContent=i+1;span.style.top=xy({x:0,y:i})[1]+"px";paper.append(span)}

}
function finish(){storeStart(null);run.path.push(current);save();world()}
function enter(n,jump=false){
 if(busy)return;
 if(!["forest","port","hive","glory","underdocks"].includes(chapterKey(run))||!Object.hasOwn(roomText,n.type))return unavailableChapter();
 current=n.id;
 if(n.spoils){for(let i=0;i<n.spoils/600;i++){const j=run.deck.findIndex(k=>plain(k)==="SpoilsMap");if(j>=0){run.deck.splice(j,1);coins(600)}}n.spoils=0}
 if(n.history&&run.deck.some(k=>plain(k)==="LanternKey")){n.history=false;return startEvent("WarHistorianRepy")}
 if(jump)run.finished=false;
 if(has("MawBank")&&!run.bankBroken&&!jump)coins(12);
 const kind=n.type,here=nodes[run.path.at(-1)];
 if(!jump&&here&&run.flights&&!here.links.includes(n.id))run.flights--;
 if(kind==="Shop"&&has("MealTicket"))heal(15);
 if(kind==="Unknown"&&has("Planisphere"))heal(5);
 if(kind==="Unknown"&&run.deck.includes("Dowsing")&&(run.questRooms=(run.questRooms||0)+1)>=4)run.deck[run.deck.indexOf("Dowsing")]="Abundance";
 if(kind==="Boss"&&has("Pantograph"))heal(25);
 if(kind==="Ancient")return (isHive()||isGlory())?hiveEntrance():isPort()?dock():neow();
 if(kind==="Monster"&&!run.normal.length)run.normal=shuffle(normalGroup());
 if(kind==="Monster")return fight(run.weak[0]||run.normal[0]);
 if(kind==="Elite")return fight(run.elites[0]);
 if(kind==="Boss")return fight(n.boss||run.boss);
 if(kind==="RestSite"){
  if(has("EternalFeather"))heal(3*Math.floor(run.deck.length/5));
  if(has("VenerableTeaSet"))run.teaReady=true;
  campUsed=[];return camp()
 }
 if(kind==="Shop")return shop();
 if(kind==="Treasure")return treasure();
 if(isPort())return dockEvent();
 if(isDocks()||isHive()||isGlory())return hiveEvent();
 startEvent()
}
function victoryExtras(raw){
 if(battleStart.stolen){
  const k=battleStart.stolen;delete battleStart.stolen;
  if(raw.split("|")[39]!=="1")return menu("夺回被偷的牌",cn(k)+" · "+card(k)[4],[["拿回 "+cn(k),()=>{run.deck.push(k);victoryExtras(raw)}],["放弃",()=>victoryExtras(raw)]])
 }
 const used=new Set();
 for(const pair of split(raw.split("|")[34])){
  const [pos,value]=pair.split(":").map(Number),key=battleStart.deck[pos];
  if(!key)continue;
  const i=run.deck.findIndex((k,j)=>!used.has(j)&&k.replace("+","")===key.replace("+",""));
  if(i<0)continue;
  used.add(i);
  if(value>0)run.deck[i]=untrained(run.deck[i]).replace(/^\w+/,name=>name+"~"+value)
 }
 function grimoire(count){
  const choices=run.deck.map((k,i)=>[k,i]).filter(([k])=>!["Greed","AscendersBane","Folly","ForbiddenGrimoire"].includes(plain(k)));
  if(!count||!choices.length||run.deck.length<=1)return reward();
  deckView(choices.map(a=>a[0]),cn("ForbiddenGrimoire")+" · 可移除一张牌",{confirm:"移除",hint:"关闭可跳过",cancel:reward,pick:([i])=>{
   run.deck.splice(choices[i][1],1);grimoire(count-1)
  }})
 }
 grimoire(Number(playerState[4].match(/ForbiddenGrimoirePower:(\d+)/)?.[1]||0))
}
function reward(){
 sfx.play("gold_medium_layer1");
 const room=nodes[current].type;
 if(room==="Elite"&&has("SwordOfStone")&&(run.counts.SwordOfStone=(run.counts.SwordOfStone||0)+1)>=5){
  run.owned[run.owned.indexOf("SwordOfStone")]="SwordOfJade";delete run.counts.SwordOfStone
 }
 if(room==="Elite"&&has("WarHammer"))randomUpgrade(()=>true,4);
 if(room==="Monster")(run.weak.length?run.weak:run.normal).shift();
 if(room==="Elite"){const prev=run.elites.shift();if(!run.elites.length){run.elites=shuffle(eliteGroup());if(run.elites[0]===prev)run.elites.push(run.elites.shift())}}
 const gold=room==="Boss"?100:room==="Elite"?35+Math.floor(gameRandom()*11):10+Math.floor(gameRandom()*11);
 const royalty=Number(Object.fromEntries(split(playerState[4]).map(item=>item.split(":"))).RoyaltiesPower||0);
 const money=royalty+goldDrop(gold)+(has("AmethystAubergine")?15:0);
 if(has("MeatOnTheBone")&&run.hp<=run.max/2)heal(12);
 if(has("BlackBlood"))heal(12);else if(has("BurningBlood"))heal(6);
 const potion=afterFight(room,["PunchOffEventEncounter","MysteriousKnightEventEncounter"].includes(currentMob)||currentMob.startsWith("BattlewornDummyEvent")||isGlory()&&room==="Boss"&&nodes[current].links.length);run.teaReady=false;
 if(room==="Monster"&&has("FishingRod")&&((run.fish=(run.fish||0)+1)%3===0))randomUpgrade();
 battleStart.perfect=has("LavaLamp")&&!battleStart.hurt;
 function leave(){
  if(room!=="Boss")return finish();
  if(isHive())return menu("巢穴通关 · A"+asc(),"进入第三幕的先古房间时"+travelText()+"。",[["前往荣耀",beginGlory,"primary"]]);
  if(isGlory()){
   if(nodes[current].links.some(k=>nodes[k].type==="Boss"))return finish();
   unlockAsc();
   run.finished=true;storeStart(null);
   return menu("三幕通关 · A"+asc(),"击败"+tideName(currentMob)+" · 共 "+(run.previousPath.length+run.path.length+1)+" 层",[["查看路线",finish,"primary"]])
  }
  if(run.act!==2)return nextChapter();
  run.finished=true;
  menu("两幕通关 · A"+asc(),"你击败了"+tideName(run.boss)+"。\n"+(run.firstAct==="underdocks"?"暗港":"密林")+"与"+(isHive()?"巢穴":"潮汐铸城")+" · 共 "+(run.previousPath.length+run.path.length+1)+" 层\n牌组 "+run.deck.length+" 张　遗物 "+run.owned.length+" 件",[["查看路线",finish,"primary"]])
 }
 if(currentMob==="PunchOffEventEncounter"){gainPotions(1);return relicLoot(1,finish)}
 if(currentMob.startsWith("BattlewornDummyEvent"))return menu("训练结束","领取训练奖励",[["领取",()=>{if(currentMob.includes("V3"))return relicLoot(1,finish);if(currentMob.includes("V2"))randomUpgrade(()=>true,2);else gainPotions(1);finish()}]]);
 if(currentMob==="MysteriousKnightEventEncounter")return menu("战斗胜利","灯火钥匙 · 下一幕的任务牌",[["拿取",()=>{addCard("LanternKey");finish()},"primary"],["跳过",finish]]);
 if(isGlory()&&room==="Boss"&&nodes[current].links.length)return leave();
 lootPanel(room,money,potion,leave)
}
el("new").onclick=()=>menu("重新开始？","这会替换当前冒险进度。",[["返回主菜单",()=>{storeStart(null);sessionStorage.removeItem("forest5");front()}],back]);
el("lab").onclick=developer;
const trials=()=>menu("独立试验 · A"+asc(),"试验不改变正式路线。",[["指定卡牌",()=>menu("试牌 · 对阵小啃兽","所选牌置于手牌首位。交锋配全攻击手牌。",[...samples.map(d=>[d[2]+" · "+d[0],()=>fight(pool[1],true,[d[5],...(d[5]==="Clash"?Array(9).fill(starterCards()[0]):startDeck())])]),back])],["选择遭遇",()=>menu("密林 · 22 组遭遇","使用当前牌组，满生命开始。",[...pool.map((k,i)=>[(i<4?"弱怪":i<16?"强怪":i<19?"精英":"首领")+" · "+names[i],()=>fight(k,true,shuffle(run.deck))]),back])],["第一幕 · 暗港",docksTrials],["第二幕 · 巢穴",hiveTrials],["第三幕 · 荣耀",gloryTrials],...((run.original||isPort())?[["第二幕 · 潮汐铸城",dockTrials]]:[]),back]);
const intentNames={Attack:"攻击",Buff:"强化",CardDebuff:"干扰",Debuff:"削弱",DebuffStrong:"强力削弱",Defend:"防御",Sleep:"沉睡",StatusCard:"塞牌",Summon:"召唤",Stun:"眩晕",Escape:"逃跑",Unknown:"未知","-":"待机"};
function intentText(value){return split(value,";").map(s=>{const [k,n,r]=s.split(":");return (intentNames[k]||k)+(r>1?" "+n/r+"×"+r:n?" "+n:"")}).join(" · ")||"待机"}
function fight(mob,trial=false,deck=shuffle(run.deck)){
 if(busy)return;
 sandbox=trial;currentMob=mob;
 if(!trial){
  if(has("DelicateFrond"))gainPotions(slots());
  if(has("BathTowel"))heal(8);
  if(has("BathRobes")&&nodes[current]?.type==="Boss")heal(run.max)
 }
 if(!trial&&has("PetrifiedToad")&&run.potions.length<slots())run.potions.push("PotionShapedRock");
 const intro=[];if(!trial)deck=prepareDeck(deck,intro);
 battleStart={deck,intro,hp:trial?run.max:run.hp,max:run.max};

 launch()
}
function launch(){
 battleStart.seed=Array.from(crypto.getRandomValues(new Uint32Array(2)),x=>x.toString(16).padStart(8,"0")).join("").toUpperCase();
 const start=JSON.stringify({run,nodes,current,currentMob,battleStart,sandbox});
 if(sandbox)trialStart=start;else storeStart(start);
 return restartRoom(start)
}
let discardKeys=[];
function lifeBar(h,m,b){
 return '<span class="lifeBar'+(+b?' guarded':'')+'"><meter value="'+h+'" max="'+m+'"></meter><small>'+h+' / '+m+'</small><b class="ward">'+(+b||'')+'</b></span>'
}
function heroBar(h,m,b){
 el("hero").innerHTML=lifeBar(h,m,b);set("shield",+b?"格挡 "+b:"生命");el("shield").hidden=true
}
function play(action){
 const [i]=action.split(",").map(Number),key=hand[i],id=plain(key);
 if(discardKeys.length&&id==="Headbutt"){
  const copies=1+Number(/OneTwoPunchPower:|DuplicationPower:|DuplicationPotionPower:/.test(playerState[4]))+Number(has("ThrowingAxe")&&!battleStart.axeUsed&&!sandbox);
  function take(left,chosenSlots){
   const count=Math.min(discardKeys.length,copies);
   return deckView(left,"头槌 · 第 "+(chosenSlots.length+1)+" / "+count+" 次",{hint:"选择放回抽牌堆顶的牌，后放的牌先抽到",pick:([slot])=>{
    const rest=left.filter((_,n)=>n!==slot),ids=[...chosenSlots,slot];
    if(ids.length<count)return take(rest,ids);
    act(action+","+ids.join(","))
   }})
  }
  return take(discardKeys,[])
 }
 if(discardKeys.length&&id==="NeowsFury"){
  const limit=id==="Headbutt"?1:key.endsWith("+")?3:2;
  return deckView(discardKeys,"弃牌堆 · "+cn(key),{max:limit,hint:id==="Headbutt"?"选择放回抽牌堆顶的牌":"选择至多 "+limit+" 张牌取回",pick:ids=>act(action+","+ids.join(","))})
 }
 if((id==="BurningPact"||id==="Brand")&&hand.length>1){
  const source=handIds[i],targets=handIds.filter((_,n)=>n!==i);
  return deckView(hand.filter((_,n)=>n!==i),cn(key)+" · 选择消耗目标",{hint:"选定一张手牌，返回可取消",confirm:"确认消耗",pick:([n])=>act("pact,"+source+","+targets[n])})
 }
 if(["Armaments","TrueGrit+"].includes(key.replace(/@\w+/,""))){
  const list=hand.filter((k,n)=>i!==n&&(id!=="Armaments"||canUpgrade(k)));
  if(list.length)return deckView(list,"手牌 · "+cn(key),{hint:id==="Armaments"?"选择强化一张手牌":"选择消耗一张手牌",pick:ids=>act(action+","+ids[0])})
 }
 act(action)
}
function select(i){
 if(busy)return;
 chosen=chosen===i?-1:i;
 if(chosen>=0)sfx.play(allowed[chosen]==="1"?"card_select":"deny",.45);
 const key=hand[chosen],aim=key&&attack(key),can=allowed[chosen]==="1";
 document.querySelectorAll(".card").forEach((b,k)=>b.setAttribute("aria-pressed",String(k===chosen)));
 document.querySelectorAll(".foe").forEach(b=>{b.disabled=!can;b.classList.toggle("aim",!!aim&&can)});
 el("fight").classList.toggle("freeAim",!!key&&!aim&&can);layoutHand(chosen);const me=el("self");me.disabled=!(key&&!aim&&can);me.classList.toggle("aim",!me.disabled);
 me.onclick=()=>play(chosen+",0");
 set("end",key?"取消选择":"结束回合");el("end").classList.toggle("cancel",!!key);
 if(!key){set("message",notice);numbers(-1);return}
 const data=card(key);
 set("message",(can?(aim?"点敌人":"点交战区"):"不可打出")+" · "+data[2]+"　"+data[4]);numbers(-1)
}
el("end").onclick=()=>chosen>=0?select(-1):act("end");
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&!document.querySelector("dialog[open]"))select(-1)});
function professionBar(raw){
 const box=el("profession");box.replaceChildren();
 const bars=split(raw||"","/").filter(x=>!x.startsWith("Osty:")||!el("friends").querySelector('[data-pet=Osty]'));
 box.hidden=!bars.length;
 for(const line of bars)appendMechanic(box,line)
}
function appendMechanic(box,raw){
 const [kind,n,content,melody]=raw.split(":");
 box.dataset.kind=kind;
 const info=(label,text,desc,style)=>{
  const b=button(box,text,()=>{if(!busy)inspectBox(label,desc,[back])},style);
  b.setAttribute("aria-label",label+" · "+desc);return b
 };
 if(kind==="Osty"&&el("friends").querySelector('[data-pet=Osty]')){box.hidden=true;return}
 if(kind==="Osty"){
  info("奥斯提","✥ 奥斯提　♥ "+n,"当前生命 "+n+"。奥斯提替你承受格挡后剩余的攻击伤害。召唤会增加它的生命。","petHp")
 }else if(kind==="Arrows"){
  info("箭矢","➶ 箭矢　"+n+" / "+content,"可用 "+n+" 支，共 "+content+" 支。射中敌人后，继续命中该敌人 3 次可使箭矢松脱。没有可用箭矢时，发射效果不会造成伤害。","arrowCount")
  const names={Wah:"哇",Cho:"啾",Ki:"叽"};
  const active=split(melody||"");
  const notes=info("旋律","", "当前旋律　"+(active.map(k=>names[k]).join("、")||"无")+"。打出对应字段的牌可获得旋律，亮起的字表示已获得。","melody");
  for(const [k,title] of Object.entries(names)){
   const note=document.createElement("i");note.textContent=title;note.classList.toggle("sung",active.includes(k));notes.append(note)
  }
 }else if(kind==="Orbs"){
  const types={LightningOrb:["闪电","ϟ","随机敌人受到伤害"],DarkOrb:["黑暗","☾","被动累积伤害，激发时攻击生命最低的敌人"],FrostOrb:["冰霜","❄","获得格挡"],PlasmaOrb:["等离子","✦","获得能量"],GlassOrb:["玻璃","◇","伤害所有敌人，数值逐回合减少"]};
  const balls=content?content.split(","):[];
  const label=document.createElement("small");label.textContent="球位 "+balls.length+"/"+n;box.append(label);
  const rack=document.createElement("div");box.append(rack);
  for(let i=Number(n)-1;i>=0;i--){
   if(!balls[i]){const slot=document.createElement("span");slot.textContent="·";rack.append(slot);continue}
   const [key,p,v]=balls[i].split("~"),[title,symbol,desc]=types[key]||[key,"○",""];
   const b=info(title,symbol+" "+(key==="DarkOrb"?v:p),desc+"。被动 "+p+"，激发 "+v+"。最右侧优先激发。",key);const globe=artImage("orb",key,"orbArt");if(globe){b.firstChild.textContent=key==="DarkOrb"?v:p;b.prepend(globe)}rack.append(b)
  }
  rack.scrollLeft=rack.scrollWidth
 }
}
function render(raw){
 const [j,out,h,m,b,e,p,keys,draw,discard,exhaust,,,,enemy,last,permitted,previews,cap]=raw.split("|");
 handIds=split(raw.split("|")[26]);foeIds=split(raw.split("|")[22]);recordRelics(raw.split("|"));relicStrip();
 battleStart.draw=split(draw);
 if(!sandbox&&out!=="loss"){
  const gold=Number(raw.split("|")[30]);
  if(gold>=0)run.gold=gold;
  const made=split(raw.split("|")[36]||"");
  const left=Number(raw.split("|")[29])-made.filter(k=>k==="FairyInABottle").length;
  while(run.potions.filter(k=>k==="FairyInABottle").length>left)run.potions.splice(run.potions.indexOf("FairyInABottle"),1);
  if(made.length&&run.potions.length<slots())sfx.play("gain_potion");
  for(const key of made){
   if(run.potions.length<slots())run.potions.push(potions[key]?key:rollPotion(["FairyInABottle"]));
   else if(key==="FairyInABottle"&&out==="play")battleStart.excessFairies=(battleStart.excessFairies||0)+1
  }
  belt()
 }
 const costs=split(raw.split("|")[20]);discardKeys=split(discard);
 stats=split(previews);playerState=[+h,+m,+b,+e,p,Number(raw.split("|")[31]||0)];result=out;chosen=-1;allowed=split(permitted);hand=split(keys);frail=p.includes("FrailPower");
 el("world").hidden=true;el("fight").hidden=false;
 set("turn",(sandbox?"试验":(nodes[current].y+1)+" 层")+" · 回合 "+j);
 drawAllies(raw.split("|")[35]);professionBar(raw.split("|")[33]);
 const backdrop=artURL("bg",({forest:"overgrowth",underdocks:"underdocks",glory:"glory",hive:"hive"})[chapterKey(run)]||"");
 el("foes").style.setProperty("--backdrop",backdrop?"url("+backdrop+")":"none");
 el("stars").style.setProperty("--star","url("+artURL("ui","staricon")+")");
 const stars=Number(raw.split("|")[31]||0);
 el("stars").hidden=!(isRegent()||stars);set("stars","★ "+stars);
 heroBar(h,m,b);set("energy","能量 "+e+"/"+cap);
 const details=el("details");details.replaceChildren();const legend=document.createElement("div");legend.className="key";legend.textContent="⚔ 攻击　⬟ 格挡　▥ 塞牌　⬆ 增益　⬇ 减益　✚ 召唤";details.append(legend);const oldFoes=new Map([...el("foes").children].map(b=>[b.dataset.uid,b]));
 foes=split(enemy).map(s=>s.split("~"));
 foes.forEach(([key,hp,max,block,powers,intent],i)=>{
 const name=(key==="TestSubject"?"实验体 · "+["第一阶段","第二阶段","第三阶段"][Number(raw.split("|")[37]||0)]+(+hp===0?" · 待复活":""):monsterNames[key]||key)+(foes.filter(x=>x[0]===key).length>1?" "+(i+1):"");
 const uid=foeIds[i],btn=oldFoes.get(uid)||button(el("foes"),"",()=>play(chosen+","+btn.dataset.index),"foe");
 oldFoes.delete(uid);btn.dataset.uid=uid;btn.classList.remove("knockedOut");
 if(el("foes").children[i]!==btn)el("foes").insertBefore(btn,el("foes").children[i]||null);
 btn.dataset.index=i;btn.innerHTML='<span class="sigil">'+String.fromCharCode(65+i)+" · "+["◇","△","⬡","◯","□"][i%5]+'</span><strong>'+name+'</strong><span class="intents">'+intentIcon(intent)+'</span>'+lifeBar(hp,max,block);
 creatureArt(btn,key==="TestSubject"&&+raw.split("|")[37]?key+(1+Number(raw.split("|")[37])):key,i);btn.append(statusRow(powers.replaceAll(";",","),"敌方 · "+name));
 renderSide("foeBuff","敌方 · "+name,"生命 "+hp+" / "+max+"　格挡 "+block+"　"+intentText(intent),powers.replaceAll(";",","))
 });
 oldFoes.forEach(btn=>btn.remove());
 if(foes.length>1)set("foeBuff",foes.length+" 名敌人");
 renderSide("myBuff","我方 · "+roleName(),"生命 "+h+" / "+m+"　格挡 "+b+"　能量 "+e+" / "+cap,p);
 el("heroPowers")?.remove();
 const row=statusRow(p,"我方 · "+roleName());row.id="heroPowers";el("self").after(row);
 el("status").disabled=false;
 for(const [id,list,title] of [["draw",draw,"抽牌堆"],["discard",discard,"弃牌堆"]]){
 const btn=el(id);btn.disabled=false;btn.innerHTML=title+"<b>"+split(list).length+"</b>";btn.onclick=()=>deckView(split(list),title)
 }
 el("cycle").replaceChildren();
 el("exhaust").querySelector("b").textContent=split(exhaust).length;el("exhaust").onclick=()=>deckView(split(exhaust),"消耗堆");
 button(el("cycle"),"开发者",developer,"devopen");button(el("cycle"),"快速 SL",quickSL,"devopen");

 if(sandbox)button(el("cycle"),"退出试验",world);
 const [used,damage]=last.split(":");
 notice=used==="DEVWIN"?"开发者 · 一键秒杀":used==="AUTO"?"惊逃 · 自动出牌":used==="EDIT"?"已更新战斗数据":used==="START"?"攻击选敌人，其他牌点交战区":used==="REPLY"?"敌方行动 · 损失 "+damage+" 生命":cn(used)+" 已结算"+(+damage>0?" · 造成 "+damage+" 点生命损失":"");
 if(used==="REPLY"&&p.includes("StampedePower")){
  const auto=split(raw.split("|")[24],"/").find(x=>x.startsWith("play:"));
  notice=(auto?"惊逃打出 "+cn(auto.split(":")[1]):"惊逃未打出攻击牌")+" · "+notice
 }

 if(used==="KnifeTrap"&&p.includes("FanOfKnivesPower")){
  const trace=split(raw.split("|")[24],"/");
  const hits=new Set(trace.filter(x=>x.startsWith("hit:")).map(x=>x.split(":")[1]).filter(id=>id!==raw.split("|")[25]));
  notice="刀刃陷阱 · 刀扇命中 "+hits.size+" 名敌人"
 }
 if(p.includes("RingingPower"))notice+=" · 昏眩：本回合限一张牌";
 if(p.includes("ConstrictPower"))notice+=" · 紧缠 "+p.match(/ConstrictPower:(\d+)/)[1]+" 点回合末伤害";
 if(!sandbox&&Number(raw.split("|")[38])>=0&&!battleStart.stolen){
  const k=battleStart.deck[+raw.split("|")[38]];
  let idx=run.deck.indexOf(k);
  if(idx<0&&run.bone)idx=run.deck.indexOf(k.replace("+",""));
  if(idx>=0){battleStart.stolen=run.deck.splice(idx,1)[0];notice="草蜢偷走了 "+cn(battleStart.stolen)}
 }
 if(!allowed.includes("1"))notice+=" · 可结束回合";
 drawHand(handIds,hand,true,costs,split(raw.split("|")[27]),split(raw.split("|")[32]));
 select(-1);
 if(out==="loss")sfx.play(selectedRole.toLowerCase()+"_die");
 if(out!=="play"){
  if(sandbox)return menu(out==="win"?"试验胜利":"试验结束","本场未修改冒险进度。",[["返回地图",world],["重试",quickSL]]);
  run.hp=+h;run.max=+m;
  if(out==="timeout"){run.teaReady=false;return menu("训练结束","三回合内未击败训练假人，未获得奖励。",[["继续",finish]])}
  if(out==="win")return victoryExtras(raw);
  storeStart(null);run.finished=true;run.hp=0;menu("本局结束","你倒在了"+tideName(currentMob)+"的遭遇战中。",[["返回地图",finish],["重新出发",fresh]])
 }
}
async function act(action){
 if(busy)return;busy=true;el("end").disabled=true;el("route").style.pointerEvents="none";
 accepting=/^(?:\d+,|pact,)/.test(action);
 castingId=accepting?(action.startsWith("pact,")?action.split(",")[1]:handIds[+action.split(",")[0]]):null;
 if(accepting){chosen=-1;showAim()}else resetPending();
 set("message","正在结算…");el("fight").inert=!accepting;
 if(action.includes("|")){sfx.stop();el("friends").replaceChildren();sfx.play("battle_start_1",.67);el("cards").replaceChildren();el("foes").replaceChildren();set("floor","进入战斗…")}
 try{
 recordAction(action);
 let frame=await post(action);
 while(frame.startsWith("PICK|")||frame.startsWith("CURSE|")){
  resetPending();accepting=false;el("fight").inert=true;
  if(frame.startsWith("CURSE|")){
   const pickCurse=await chooseKnowledge(frame.split("|").slice(1));
   recordAction(pickCurse);frame=await post(pickCurse);continue
  }
  const [,source,amount,keys,limit]=frame.split("|"),n=Number(amount),max=Number(limit??amount);
  const preview=frame.split("|").slice(5).join("|");
  if(preview){await feedback(preview,action);combatInventory=inventory(preview.split("|"));render(preview)}
  const answer=await new Promise(resolve=>{
   if(battleStart.autoplay)return resolve(["pick",...shuffle(split(keys).map((_,i)=>i)).slice(0,n)].join(","));
   const hints={ToolsOfTheTrade:"弃掉",Splash:"本回合免费，选择",Hologram:"从弃牌堆取回",Tyranny:"消耗",ForegoneConclusion:"放入手牌",CosmicIndifference:"弃牌放回牌顶",Glimmer:"放回牌顶",PhotonCut:"放回牌顶",Begone:"变化",Charge:"变化",Guards:"变化",HeirloomHammer:"复制",DecisionsDecisions:"打出",Quasar:"加入手牌"};
   const title=cn(source)+(limit?" · "+(hints[source]||"选择")+(n===max?n:n+"～"+max)+" 张":source==="Nightmare"?" · 选择复制目标":" · 选择丢弃 "+n+" 张");
   deckView(split(keys),title,{forced:true,min:n,max,pick:ids=>resolve(["pick",...ids].join(","))});
   el("closePile").hidden=true;el("closePile").disabled=true;el("pile").oncancel=e=>e.preventDefault()
  });
  el("closePile").disabled=false;el("closePile").hidden=false;recordAction(answer);frame=await post(answer)
 }
 const initial=frame;
 if(accepting)battleStart.axeUsed=true;
 if(action.includes("|")&&!sandbox){
  await changeTail;

  for(const cmd of startBuffs(frame))frame=await post(cmd)
 }
 if(!action.includes("|")){
  if(+frame.split("|")[2]<playerState[0])battleStart.hurt=true;
  try{await feedback(frame,action)}catch(e){logFault(e);console.error("播放中断，恢复结算结果",e)}
 }
 const prior=combatInventory;
 combatInventory=inventory(frame.split("|"));busy=false;render(frame);
 if(action.includes("|"))sfx.warm();
 while(battleStart.excessFairies>0){busy=true;battleStart.excessFairies--;await post("potion,DiscardFairy,0,0,0");busy=false}
 if(!action.includes("|"))handFlash(prior,action);
 if(action.includes("|")&&result==="play"&&!quietFX()){
  busy=true;
  try{await dealOpening(frame,initial);handFlash(new Map(),"intro")}catch(e){console.error(e)}
  finally{busy=false}
 }
 if(action.includes("|")&&!sandbox&&result==="play"){
  busy=true;
  const upgraded=split(frame.split("|")[40]);
  if(upgraded.length)await new Promise(resolve=>deckView(upgraded,"碎石钻 · 本场升级",{forced:true,cancel:resolve}));
  if(has("Toolbox")){
   const choices=shuffle(samples.filter(d=>d[0]==="无色"&&[1,2].includes(d[1]))).slice(0,3).map(d=>d[5]);
   const key=await new Promise(resolve=>deckView(choices,"工具箱 · 选择一张加入手牌",{forced:true,required:true,pick:([i])=>resolve(choices[i])}));
   const cmd="dev,add,"+key;recordAction(cmd);frame=await post(cmd);await feedback(frame,cmd);combatInventory=inventory(frame.split("|"));render(frame)
  }
  busy=false;
  if(has("WhisperingEarring")){
   battleStart.autoplay=true;
   try{
    for(let i=0;i<32&&result==="play";i++){
     const slot=allowed.indexOf("1");
     if(slot<0)break;
     await act(slot+",0")
    }
   }finally{battleStart.autoplay=false}
   if(result==="play")await act("end");return
  }
 }
 if(action.includes('|')&&!sandbox&&has('GamblingChip')&&result==='play')replacements()
 }catch(err){accepting=false;resetPending();busy=false;logFault(err);failureMenu()}
 finally{el("fight").inert=false;busy=false;el("end").disabled=false;el("route").style.pointerEvents="";
  try{localStorage.removeItem('pending075')}catch{}
  const resume=accepting;accepting=false;castingId=null;
  if(resume)drainPending()
 }
}
try{
 const saved=checkpoint?null:JSON.parse(sessionStorage.getItem("forest5"));
 if(saved){run={owned:["BurningBlood"],counts:{},lifts:0,books:0,rare:-5,seen:[],potions:[],relics:[],...saved.run};setRole(run.role);firstAct=run.firstAct||"forest";selectedAsc=asc();testAsc=!!run.practice;nodes=saved.nodes;run.deck=watchDeck(run.deck);
 if(!saved.run.owned)run.relics=run.relics.filter(name=>{
  const id=Object.keys(relicData).find(k=>relicName(k)===name);
  if(id&&!has(id))run.owned.push(id);return !id
 });
 world()}else front()
}catch{front()}

