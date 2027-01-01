let randomState=0,trialStart=null,checkpoint=null,journal=[],lastFault="";
const androidGame=location.hostname==="portrait.invalid";
function gameRandom(){
 if(!randomState)return Math.random();
 let x=randomState;x^=x<<13;x^=x>>>17;x^=x<<5;randomState=x>>>0;return randomState/4294967296
}
let highestAsc=0;
try{highestAsc=Number(androidGame?localStorage.ascUnlocked:desktopSlot(undefined,"/asc"))||0}catch{}
let regentHighest=0;
try{regentHighest=Number(androidGame?localStorage.regentAsc:desktopSlot(undefined,"/regentAsc"))||0}catch{}
let silentHighest=0;
try{silentHighest=Number(androidGame?localStorage.silentAsc:desktopSlot(undefined,"/silentAsc"))||0}catch{}
function unlockAsc(){
 if(isRegent()){
  if(run.practice||asc()<regentHighest)return;
  regentHighest=Math.min(10,asc()+1);
  try{if(androidGame)localStorage.regentAsc=regentHighest;else desktopSlot(String(regentHighest),"/regentAsc")}catch(e){console.error(e)}
  return
 }

 if(isSilent()){
  if(run.practice||asc()<silentHighest)return;
  silentHighest=Math.min(10,asc()+1);
  try{if(androidGame)localStorage.silentAsc=silentHighest;else desktopSlot(String(silentHighest),"/silentAsc")}catch(e){console.error(e)}
  return
 }
 if(run.practice||asc()<highestAsc)return;
 highestAsc=Math.min(10,asc()+1);
 try{if(androidGame)localStorage.ascUnlocked=highestAsc;else desktopSlot(String(highestAsc),"/asc")}catch(e){console.error(e)}
}
function desktopSlot(data,path="/resume"){
 const x=new XMLHttpRequest();
 x.open(data===undefined?"GET":"POST",location.href+path,false);
 x.send(data);if(x.status!==200)throw Error("存档失败");return x.responseText||null
}
try{
 checkpoint=androidGame?localStorage.getItem("room075"):desktopSlot();
 if(checkpoint&&!JSON.parse(checkpoint).mapOnly&&!JSON.parse(checkpoint).battleStart?.seed)checkpoint=null;
 lastFault=localStorage.getItem("pending075")||localStorage.getItem("fault075")||"";
 if(lastFault)localStorage.setItem("fault075",lastFault);
 localStorage.removeItem("pending075");
}catch{checkpoint=null}
function storeStart(data){
 checkpoint=data;
 try{
  if(androidGame){if(data)localStorage.setItem("room075",data);else localStorage.removeItem("room075")}
  else desktopSlot(data||"")
 }catch(e){console.warn(e);set("message","无法保存到本机，仅本次可快速 SL")}
}
function restartRoom(start){
 const s=JSON.parse(start);
 if(!s.mapOnly&&!["forest","port","hive","glory","underdocks"].includes(chapterKey(s.run)))return unavailableChapter();
 run=s.run;setRole(run.role);selectedAsc=asc();testAsc=!!run.practice;firstAct=run.firstAct||"forest";run.deck=watchDeck(run.deck);nodes=s.nodes;current=s.current;currentMob=s.currentMob;
 if(s.mapOnly){el("lobby").hidden=true;return world()}
 battleStart=s.battleStart;sandbox=s.sandbox;el("lobby").hidden=true;
 applyTheme();journal=[];randomState=parseInt(battleStart.seed.slice(0,8),16)||1;
 resetPending();combatInventory=new Map();
 document.querySelectorAll(".burnLayer").forEach(n=>n.style.visibility="hidden");
 return act([currentMob,battleStart.deck.join(","),battleStart.hp,battleStart.max,sandbox?"":combatKeys(),battleStart.seed,asc(),sandbox?0:run.potions.filter(k=>k==='FairyInABottle').length,selectedRole,!sandbox&&has("SealOfGold")?run.gold:-1].join("|"))
}
function quickSL(){
 if(busy)return;
 const start=sandbox&&el("lobby").hidden?trialStart:checkpoint;
 if(start)return restartRoom(start)
}
function recordAction(cmd){
 journal.push({cmd,turn:el("turn").textContent,hand:hand.slice(),potions:run.potions.slice(),foes:foes.map(f=>f.slice(0,6)),player:playerState?.slice()});
 if(journal.length>40)journal.shift();
 try{localStorage.setItem("pending075",reportText("结算中断，未收到完成信号"))}catch{}
}
function reportText(reason){
 return JSON.stringify({version:"0.9.8",act:run?.act||1,firstAct:run?.firstAct||"forest",chapter:run?.chapter,room:current,time:new Date().toISOString(),runtime:navigator.userAgent,reason,mob:currentMob,opening:battleStart,relics:run?.owned,actions:journal},null,2).replaceAll(location.href,"[game]")
}
function logFault(err){
 lastFault=reportText(String(err)+"\n"+(err?.stack||""));
 try{localStorage.setItem("fault075",lastFault)}catch{}
}
function failureMenu(){
 menu("战斗未能继续","可恢复至本场开战时的状态。",[["快速 SL",quickSL,"primary"],["报告错误日志",()=>reportMenu(true)],["返回地图",()=>{if(!sandbox&&checkpoint){const s=JSON.parse(checkpoint);run=s.run;run.deck=watchDeck(run.deck);storeStart(null)}world()}]])
}
function reportMenu(failed=false){
 const text=lastFault||localStorage.getItem("fault075");
 const open=()=>reportMenu(failed);
 const opts=[["导出日志文件",()=>{
  if(window.ForestLog)ForestLog.save(text);
  else{
   const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([text],{type:"text/plain;charset=utf-8"}));a.download="Forest-"+Date.now()+".txt";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)
  }open()
 }]];
 if(window.ForestLog)opts.push(["系统分享",()=>{ForestLog.share(text);open()}]);
 opts.push(["返回",failed?failureMenu:()=>{}]);
 menu("报告错误日志","包含设备浏览器版本、开局种子、牌组、药水、遗物、近期操作及异常信息。仅在你选择后导出或分享。",opts)
}
function handFlash(before,action){
 if(quietFX())return;
 const intro=(battleStart.intro||[]).filter(([a])=>a).map(([,b])=>b);
 for(const [i,id] of handIds.entries()){
  const key=hand[i],was=before.get(id);
  const opening=action==="intro"&&intro.includes(key);
  const down=action==="dev,down,"+i&&!was;
  if(!opening&&!down&&(!was||plain(was)!==plain(key)||was.endsWith("+")===key.endsWith("+")))continue;
  if(opening)intro.splice(intro.indexOf(key),1);
  const b=handButton(id);if(!b)continue;
  const up=key.endsWith("+");
  b.animate([{filter:"brightness(1)"},{filter:"brightness(2.4)",boxShadow:"0 0 16px "+(up?"#ffe485":"#96ceff"),offset:.28},{filter:"brightness(1)"}],{duration:durationFor(385)});
  for(let j=0;j<7;j++){
   const spark=document.createElement("i");spark.className="forgeStar";spark.style.cssText="pointer-events:none;width:10px;color:"+(up?"#ffe591":"#83cfff")+";left:"+(7+j*13)+"%;top:"+(up?68:18)+"%";b.append(spark);
   spark.animate([{opacity:0},{opacity:1,offset:.2},{opacity:0,transform:"translateY("+(up?-1:1)*(24+6*(j%4))+"px) rotate(100deg)"}],{duration:durationFor(400),delay:j*18}).finished.finally(()=>spark.remove())
  }
 }
}
