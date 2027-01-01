const fs=require("fs"),vm=require('vm'),assert=require('assert/strict');
const read=f=>fs.readFileSync(f,'utf8');
const html=read('portrait.html');
const source=html.slice(html.indexOf('const samples='),html.indexOf('function frame('))
+html.slice(html.indexOf('const [upgrades,aims,translated]'),html.indexOf('const detailText='))
+read('pools.js')+'\n'+read('chapterView.js')+read('hive.js')+read('harbor.js')
+read('controls.js').split("function smith")[0]+read('relics.js')+'\n'+read('events.js')+'\n'+read('game.js').split('function button(')[0];
vm.runInNewContext(source+`
function el(){return {}}
let choices,finished;
function menu(t,b,c){choices=c}
function gameRandom(){return .2}
function finish(){finished++}
function fight(k){assert.ok(k==="PunchOffEventEncounter"||k==="MysteriousKnightEventEncounter"||k.startsWith("BattlewornDummyEvent"));finish()}
function deckView(d,t,o){o.pick(Array.from({length:o.max},(_,i)=>i))}
function relicLoot(n,fn){fn()}
function offer(t,list,fn){assert.equal(list.length,3);fn()}
function reset(){
 run={chapter:"hive",act:2,deck:[...basic],counts:{},seen:[],owned:[],gold:500,hp:70,max:80,potions:[],relics:[],path:[]};
 finished=0;choices=[]
}
for(const k of [...Object.keys(hive.Events),...gloryEvents,...Object.keys(underdocks.Events)]){
 reset();startEvent(k);
 const length=choices.length;
 for(let i=0;i<length;i++){
  reset();startEvent(k);
  if(!choices[i][1])continue;
  choices[i][1]();
  for(let j=0;!finished&&j<8;j++)(k==="AbyssalBaths"||k==="EndlessConveyor"?choices.at(-1):choices.find(c=>c[1]))[1]();
  assert.equal(finished,1,k+i);
 }
 console.log('PASS',k,length)
}
for(const [a,gifts] of Object.entries(ancientGifts)){
 for(const [i,k] of gifts.entries()){
  reset();run.ancient=a;run.boss='KaiserCrabBoss';hiveEntrance();choices[i][1]();
  for(let j=0;!finished&&j<8;j++)choices.find(c=>c[1])[1]();
  assert.ok(has(k)&&finished===1,k);
 }
 console.log('PASS',a)
}
`,{assert,console})

