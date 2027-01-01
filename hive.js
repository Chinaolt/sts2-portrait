const hiveEncounters={...hive.WeakEncounters,...hive.RegularEncounters,...hive.EliteEncounters,...hive.BossEncounters,MysteriousKnightEventEncounter:"神秘骑士"};
const isHive=()=>chapterKey(run)==="hive";
function normalGroup(){return isHive()?Object.keys(hive.RegularEncounters):isPort()?tidePool.slice(3,12):pool.slice(4,16)}
function eliteGroup(){return isHive()?Object.keys(hive.EliteEncounters):isPort()?tidePool.slice(12,15):pool.slice(16,19)}
function nextChapter(){
 const options=[["前往巢穴",beginHive,"primary"]];
 if(run.original)options.push(["前往潮汐铸城（原创）",beginPort]);
 menu("密林通关 · A0","前往第二幕，回复全部生命并保留牌组、遗物、药水和金币。",options)
}
async function beginHive(){
 if(busy||run.act===2)return;
 busy=true;
 try{
  const graph={},data=await post("hive");
  for(const line of data.trim().split("\n")){
   const [id,type,links]=line.split("|"),[x,y]=id.split("_").map(Number);
   if(!Number.isInteger(x)||!Number.isInteger(y)||!Object.hasOwn(roomText,type))throw Error("未知地图节点 "+line);
   graph[id]={id,x,y,type,links:split(links)}
  }
  const entries=Object.values(graph);
  if(!entries.some(n=>n.type==="Ancient")||!entries.some(n=>n.type==="Boss")||entries.some(n=>n.links.some(k=>!graph[k])))throw Error("地图连接不完整");
  const maps=run.deck.filter(k=>plain(k)==="SpoilsMap").length;
  const state={...run,act:2,chapter:"hive",chapterTitle:"巢穴",previousPath:current?[...run.path,current]:[...run.path],path:[],
   weak:shuffle(Object.keys(hive.WeakEncounters)).slice(0,2),normal:shuffle(Object.keys(hive.RegularEncounters)),elites:shuffle(Object.keys(hive.EliteEncounters)),
   boss:pick(Object.keys(hive.BossEncounters)),ancient:pick(Object.keys(hive.Ancients)),hp:run.max,finished:false,mapGold:maps*600};
  if(maps){state.gold+=state.mapGold;state.deck=watchDeck(run.deck.filter(k=>plain(k)!=="SpoilsMap"))}
  run=state;nodes=graph;save();
 }catch(e){
  busy=false;return menu("巢穴地图加载失败",String(e),[["重新加载",beginHive],["返回",current?nextChapter:world]])
 }
 busy=false;world()
}
const ancientGifts={
 Orobas:["GlassEye","AlchemicalCoffer","SandCastle"],
 Pael:["PaelsBlood","PaelsFlesh","PaelsTears"],
 Tezcatara:["VeryHotCocoa","YummyCookie","Storybook"]
};
function hiveEntrance(){
 const left=ancientGifts[run.ancient].filter(k=>!has(k));
 menu("第二幕 · "+hive.Ancients[run.ancient],"巢穴首领 · "+tideName(run.boss)+(run.mapGold?"\n藏宝图已兑现 "+run.mapGold+" 金币。":"")+"\n选择一件遗物。",[
 ...left.map(k=>[relicLabel(k),()=>grant(k,finish),"relicChoice"]),["跳过",finish]])
}
function glassEye(i,next){
 if(i===5)return next();
 const level=[0,0,1,1,2][i];
 offer("玻璃眼珠 · "+(i+1)+" / 5",shuffle(rewards.filter(c=>c[1]===level)).slice(0,3),()=>glassEye(i+1,next))
}
function hiveEvent(){
 const shared=["BrainLeech","RoomFullOfCheese","SelfHelpBook","SlipperyBridge","TeaMaster","TheFutureOfPotions","TheLegendsWereTrue","ThisOrThat"];
 const possible=[...Object.keys(hive.Events),...shared].filter(k=>eligible(k));
 const key=pick(possible.filter(k=>!run.seen.includes(k)))||pick(possible);
 startEvent(key)
}
function hiveTrials(){
 const lists=[["弱敌",hive.WeakEncounters],["普通",hive.RegularEncounters],["精英",hive.EliteEncounters],["首领",hive.BossEncounters],["事件",{MysteriousKnightEventEncounter:"神秘骑士"}]];
 menu("巢穴 · 遭遇测试","使用当前牌组，试验不影响正式进度。",[...lists.flatMap(([kind,group])=>Object.entries(group).map(([id,name])=>[kind+" · "+name,()=>fight(id,true,shuffle(run.deck))])),back])
}
