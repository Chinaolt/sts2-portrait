const tideNames={"Tide0_0": "盐壳蟹", "Tide1_0": "提灯鳗", "Tide2_0": "锈鳍", "Tide2_1": "银鳍", "Tide3_0": "沉钟卫", "Tide4_0": "泵房监工", "Tide5_0": "纺潮蛛", "Tide6_0": "撞港鲸", "Tide7_0": "蒸汽铆工", "Tide7_1": "炭精", "Tide8_0": "钩索水手", "Tide8_1": "破帆手", "Tide9_0": "锚链傀儡", "Tide10_0": "排水兽", "Tide11_0": "铜哨", "Tide11_1": "鼓风箱", "Tide12_0": "铸潮骑士", "Tide13_0": "深潜司祭", "Tide13_1": "潮眼", "Tide14_0": "锅炉巨像", "Tide15_0": "沉港之心", "Tide16_0": "赤铜双生·昼", "Tide16_1": "赤铜双生·夜", "Tide17_0": "逆潮女王"};
const tidePool=["Tide0", "Tide1", "Tide2", "Tide3", "Tide4", "Tide5", "Tide6", "Tide7", "Tide8", "Tide9", "Tide10", "Tide11", "Tide12", "Tide13", "Tide14", "Tide15", "Tide16", "Tide17"];
function tideName(id){
 return hiveEncounters[id]||(tideNames[id+"_0"]?(id==="Tide16"?"赤铜双生":tideNames[id+"_0"]):names[pool.indexOf(id)])
}
function portMap(){
 const map={},layers=[];
 const types={M:"Monster",E:"Elite",C:"RestSite",S:"Shop",T:"Treasure",Q:"Unknown",B:"Boss",A:"Ancient"};
 const layout=["A","MMM","MQM","QMS","MQM","ECM","QME","CMS","MMQ","TTT","EQM","MCS","QME","MQS","EMM","CCC","B"];
 for(const [y,line] of layout.entries()){
  const rooms=shuffle([...line]).map((letter,i)=>{
   const x=line.length===1?3:i*2+1,id=x+"_"+y;
   return map[id]={x,y,id,type:types[letter],links:[]}
  });
  layers.push(rooms);
  if(y)for(const [i,n] of layers[y-1].entries()){
   if(rooms.length===1||layers[y-1].length===1)n.links=rooms.map(r=>r.id);
   else{
    n.links.push(rooms[i].id);
    if(i===1||gameRandom()<.55)n.links.push(rooms[i===1?pick([0,2]):1].id)
   }
  }
 }
 return map
}
function beginPort(){
 if(run.act===2||!run.original)return;
 const maps=run.deck.filter(x=>plain(x)==="SpoilsMap").length;
 run.previousPath=current?[...run.path,current]:[...run.path];
 Object.assign(run,{act:2,chapter:"port",path:[],weak:shuffle(tidePool.slice(0,3)).slice(0,2),normal:shuffle(tidePool.slice(3,12)),elites:shuffle(tidePool.slice(12,15)),boss:pick(tidePool.slice(15)),hp:run.max,finished:false,portGold:maps*600});
 if(maps){run.gold+=run.portGold;run.deck=watchDeck(run.deck.filter(x=>plain(x)!=="SpoilsMap"))}
 nodes=portMap();storeStart(null);save();world()
}
function dock(){
 const msg="生命已回满。城顶守卫 · "+tideName(run.boss)+(run.portGold?"\n藏宝图已兑现，获得 "+run.portGold+" 金币。":"");
 menu("第二幕 · 潮汐铸城",msg+"\n船工替你留下一份补给。",[
 ["铸铁龙骨 · 最大生命 +8",()=>{gainMax(8);finish()}],
 ["打捞箱 · 随机遗物",()=>relicLoot(1,finish,"打捞箱")],
 ["领航费 · 120 金币",()=>{coins(120);finish()}]])
}
const dockEvents={Bell:"倒悬的钟",Lock:"水闸收费站",Kiln:"熄火的窑炉",Market:"夜航小贩",Net:"沉网",Lens:"磨镜师",Mist:"雾中灯塔",Bath:"蒸汽浴室"};
function dockEvent(){
 const list=Object.keys(dockEvents),unused=list.filter(k=>!run.seen.includes(k));
 const key=pick(unused.length?unused:list);events[key]=dockEvents[key];startEvent(key)
}
function dockTrials(){
 menu("第二幕 · 遭遇试验","使用当前牌组，试验不改变正式路线。",[
 ...tidePool.map((id,i)=>[(i<3?"前哨":i<12?"普通":i<15?"精英":"首领")+" · "+tideName(id)+(tideNames[id+"_1"]&&i!==16?"、"+tideNames[id+"_1"]:""),()=>fight(id,true,shuffle(run.deck))]),back])
}
function applyTheme(){
 document.querySelector("main").classList.toggle("underdocks",sandbox?!!dockEncounters[currentMob]:isDocks());
 document.querySelector("main").classList.toggle("tide",isPort()||sandbox&&currentMob.startsWith("Tide"))
}
