const gloryEvents=["BattlewornDummy","GraveOfTheForgotten","HungryForMushrooms","Reflections","RoundTeaParty","ShrineOfTheWarlord","ThermaeNonupeipe","Trial"];
function gloryTrials(){
 const groups=[["弱敌",glory.WeakEncounters],["普通",glory.RegularEncounters],["精英",glory.EliteEncounters],["首领",glory.BossEncounters]];
 menu("荣耀 · 遭遇测试","不影响正式进度。",[...groups.flatMap(([tag,g])=>Object.entries(g).map(([k,v])=>[tag+" · "+v,()=>fight(k,true,shuffle(run.deck))])),back])
}
const isGlory=()=>chapterKey(run)==="glory";
const isDocks=()=>chapterKey(run)==="underdocks";
const dockEncounters={...underdocks.WeakEncounters,...underdocks.RegularEncounters,...underdocks.EliteEncounters,...underdocks.BossEncounters,PunchOffEventEncounter:"重拳出击"};
function docksTrials(){
 const groups=[["弱敌",underdocks.WeakEncounters],["普通",underdocks.RegularEncounters],["精英",underdocks.EliteEncounters],["首领",underdocks.BossEncounters],["事件",{PunchOffEventEncounter:"重拳出击"}]];
 menu("暗港 · 遭遇测试","试验不影响正式路线。",[...groups.flatMap(([tag,g])=>Object.entries(g).map(([k,v])=>[tag+" · "+v,()=>fight(k,true,shuffle(run.deck))])),back])
}
const hiveEncounters={...dockEncounters,...glory.WeakEncounters,...glory.RegularEncounters,...glory.EliteEncounters,...glory.BossEncounters,...hive.WeakEncounters,...hive.RegularEncounters,...hive.EliteEncounters,...hive.BossEncounters,MysteriousKnightEventEncounter:"神秘骑士"};
const isHive=()=>chapterKey(run)==="hive";
function normalGroup(){return isDocks()?Object.keys(underdocks.RegularEncounters):isHive()?Object.keys(hive.RegularEncounters):isGlory()?Object.keys(glory.RegularEncounters):isPort()?tidePool.slice(3,12):pool.slice(4,16)}
function eliteGroup(){return isDocks()?Object.keys(underdocks.EliteEncounters):isHive()?Object.keys(hive.EliteEncounters):isGlory()?Object.keys(glory.EliteEncounters):isPort()?tidePool.slice(12,15):pool.slice(16,19)}
function nextChapter(){
 const options=[["前往巢穴",beginHive,"primary"]];
 if(run.original)options.push(["前往潮汐铸城（原创）",beginPort]);
 menu((isDocks()?"暗港":"密林")+"通关 · A"+asc(),"前往巢穴，进入先古房间时"+travelText()+"。",options)
}
function beginHive(){return beginAct(false)}
function beginGlory(){return beginAct(true)}
async function beginAct(third){
 if(busy||run.act>=(third?3:2))return;
 const model=third?glory:hive;
 busy=true;
 try{
  const graph={},data=await post(ascMap(third?"glory":"hive",asc()));
  for(const line of data.trim().split("\n")){
   const [id,type,links]=line.split("|"),[x,y]=id.split("_").map(Number);
   if(!Number.isInteger(x)||!Number.isInteger(y)||!Object.hasOwn(roomText,type))throw Error("未知地图节点 "+line);
   graph[id]={id,x,y,type,links:split(links)}
  }
  const entries=Object.values(graph);
  if(!entries.some(n=>n.type==="Ancient")||!entries.some(n=>n.type==="Boss")||entries.some(n=>n.links.some(k=>!graph[k])))throw Error("地图连接不完整");
  const unused={SpoilsMap:Object.values(nodes).reduce((n,x)=>n+(x.spoils||0)/600,0),LanternKey:Object.values(nodes).filter(x=>x.history).length};
  const keep=run.deck.filter(k=>!(unused[plain(k)]>0&&unused[plain(k)]--));
  const maps=keep.filter(k=>plain(k)==="SpoilsMap").length;
  const state={...run,act:third?3:2,chapter:third?"glory":"hive",chapterTitle:third?"荣耀":"巢穴",previousPath:[...(run.previousPath||[]),...run.path,...current?[current]:[]],ancientHealed:false,paelChoices:null,path:[],
   weak:shuffle(Object.keys(model.WeakEncounters)).slice(0,2),normal:shuffle(Object.keys(model.RegularEncounters)),elites:shuffle(Object.keys(model.EliteEncounters)),
   boss:pick(Object.keys(model.BossEncounters)),ancient:pick(Object.keys(model.Ancients)),hp:run.hp,finished:false,mapGold:maps*600};
  if(third&&asc()===10){
   state.secondBoss=pick(Object.keys(model.BossEncounters).filter(k=>k!==state.boss));
   for(const n of entries.filter(n=>n.type==="Boss"))n.boss=n.links.length?state.boss:state.secondBoss
  }
  state.deck=watchDeck(keep);state.questScope=state.act;
  const routes=entries.filter(n=>!["Ancient","Boss"].includes(n.type));
  if(keep.some(k=>plain(k)==="LanternKey")){
   const spot=routes.filter(n=>n.type==="Unknown").sort((a,b)=>a.y-b.y)[0]||pick(routes);
   spot.history=true;spot.type="Unknown"
  }
  if(maps)pick(routes.filter(n=>!n.history)).spoils=state.mapGold;
  state.ancientChoices=rollAncient(state.ancient);
  run=state;nodes=graph;save();
 }catch(e){
  busy=false;return menu("地图加载失败",String(e),[["重新加载",third?beginGlory:beginHive],["返回",current&&!third?nextChapter:world]])
 }
 busy=false;world()
}
const ancientGifts={
 Orobas:[["GlassEye"],["AlchemicalCoffer","RadiantPearl","SandCastle","Driftwood"]],
 Pael:[["PaelsFlesh","PaelsHorn","PaelsTears"],["PaelsWing"],["PaelsBlood","PaelsLegion"]],
 Nonupeipe:[["LoomingFruit","Glitter","DelicateFrond","BrilliantScarf","DiamondDiadem","SignetRing","BlessedAntler","JewelryBox"]],
 Tanx:[["ThrowingAxe","WarHammer","IronClub","Sai","Crossbow","SpikedGauntlets","TanxsWhistle","Claws"]],
 Vakuu:[["Fiddle","WhisperingEarring"],["PreservedFog","DistinguishedCape"],["MusicBox","JeweledMask"]],
 Tezcatara:[["VeryHotCocoa","YummyCookie"],["Storybook","BiiigHug"],["SealOfGold"]]
};
const ancientCards={Bash:"Break",Neutralize:"Suppress",Unleash:"Protector",FallingStar:"MeteorShower",Dualcast:"Quadcast",FoolishShot:"DivineShot"};
const ancientRelics={BurningBlood:"BlackBlood",RingOfTheSnake:"RingOfTheDrake",DivineRight:"DivineDestiny",BoundPhylactery:"PhylacteryUnbound",CrackedCore:"InfusedCore",SongBow:"Storyteller"};
function rollAncient(id){
 const groups=ancientGifts[id].map(pool=>shuffle(pool.filter(k=>!has(k)&&relicData[k])));
 if(id==="Orobas"){
  const options=[];
  if(run.deck.some(k=>ancientCards[plain(k)])&&!has("ArchaicTooth"))options.push("ArchaicTooth");
  if(run.owned.some(k=>ancientRelics[k])&&!has("TouchOfOrobas"))options.push("TouchOfOrobas");
  if(options.length)groups.push([pick(options)])
 }
 const result=groups.map(pool=>pool.pop()).filter(Boolean);
 return result.concat(shuffle(groups.flat()).slice(0,3-result.length))
}
function hiveEntrance(){
 const firstVisit=!run.ancientHealed;
 if(firstVisit){heal(Math.round((run.max-run.hp)*(asc()>=2?.8:1)));run.ancientHealed=true}
 const left=(run.ancientChoices??=run.paelChoices||rollAncient(run.ancient)).filter(k=>!has(k));
 menu((isGlory()?"第三幕 · "+glory.Ancients[run.ancient]:"第二幕 · "+hive.Ancients[run.ancient]),(firstVisit?"生命 "+run.hp+"/"+run.max+" · ":"")+"首领 "+tideName(run.boss)+(run.mapGold?"\n藏宝图已标记 "+run.mapGold+" 金币。":"")+"\n选择一件遗物。",[
 ...left.map(k=>[relicLabel(k),()=>grant(k,finish),"relicChoice"]),["跳过",finish]])
}
function glassEye(i,next){
 if(i===5)return next();
 const level=[0,0,1,1,2][i];
 offer("玻璃眼珠 · "+(i+1)+" / 5",shuffle(rewards.filter(c=>c[1]===level)).slice(0,3),()=>glassEye(i+1,next))
}
function hiveEvent(){
 const shared=["BrainLeech","RoomFullOfCheese","SelfHelpBook","SlipperyBridge","TeaMaster","TheFutureOfPotions","TheLegendsWereTrue","ThisOrThat"];
 const possible=[...isDocks()?Object.keys(underdocks.Events):isGlory()?gloryEvents:Object.keys(hive.Events),...shared].filter(k=>eligible(k));
 const key=pick(possible.filter(k=>!run.seen.includes(k)))||pick(possible);
 startEvent(key)
}
function hiveTrials(){
 const lists=[["弱敌",hive.WeakEncounters],["普通",hive.RegularEncounters],["精英",hive.EliteEncounters],["首领",hive.BossEncounters],["事件",{MysteriousKnightEventEncounter:"神秘骑士"}]];
 menu("巢穴 · 遭遇测试","使用当前牌组，试验不影响正式进度。",[...lists.flatMap(([kind,group])=>Object.entries(group).map(([id,name])=>[kind+" · "+name,()=>fight(id,true,shuffle(run.deck))])),back])
}
