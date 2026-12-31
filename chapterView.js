// A chapter number is progression, not a content identifier.
// Before v0.8.1 the only second chapter saved by this project was the optional port.
function chapterKey(state){
 if(state.chapter)return state.chapter;
 if(state.act===2)return /^Tide\d+$/.test(state.boss)?"port":"unassigned";
 return "forest"
}
function isPort(state=run){return chapterKey(state)==="port"}
function chapterHeading(state){
 const key=chapterKey(state);
 if(key==="underdocks")return ["暗港","第一幕 · 暗港"];
 if(key==="forest")return ["密林","第一幕 · 密林"];
 if(key==="glory")return ["荣耀","第三幕 · 荣耀"];
 if(key==="hive")return ["巢穴","第二幕 · 巢穴"];
 if(key==="port")return ["铸城","第二幕 · 潮汐铸城"];
 const name=state.chapterTitle||"第二幕";
 return [name,name==="第二幕"?name:"第二幕 · "+name]
}
function mapLayout(graph){
 const list=Object.values(graph);
 if(!list.length)throw Error("地图为空");
 const left=Math.min(0,...list.map(n=>n.x)),right=Math.max(6,...list.map(n=>n.x));
 const top=Math.max(...list.map(n=>n.y)),rows=top+1;
 const step=65,pad=34,base=pad+top*step,height=base+pad;
 const xy=n=>[(n.x-left)*100/(right-left),base-step*n.y];
 return {height,rows,xy,columns:right-left+1}
}
function roomLabel(node){
 if(node.spoils)return roomText[node.type]+" · 藏宝图 +"+node.spoils+" 金币";
 if(node.history)return "灯火钥匙 · 战史学家";
 if(node.type==="Ancient"&&isGlory())return glory.Ancients[run.ancient];
 if(node.type==="Ancient"&&isHive())return hive.Ancients[run.ancient]||"古神";
 if(node.type==="Ancient"&&isPort())return "港口补给";
 if(node.boss)return tideName(node.boss);
 if(node.type==="Boss"&&tideName(run.boss))return tideName(run.boss);
 return node.label||roomText[node.type]||"未配置节点"
}
function unavailableChapter(){
 menu("章节数据未就绪","已保留当前存档。此版本没有对应的房间配置。",[["返回主菜单",()=>front()]])
}
