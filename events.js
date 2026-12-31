const events={WarHistorianRepy:"战史学家 · 付袭",...underdocks.Events,...glory.Events,...hive.Events,
 AromaOfChaos:"混沌芳香",ByrdonisNest:"多尼斯异鸟巢",DenseVegetation:"茂密的植被",JungleMazeAdventure:"丛林迷宫奇遇",LuminousChoir:"冷光合唱团",MorphicGrove:"变形灵林谷",SapphireSeed:"蓝宝石种子",SunkenStatue:"沉没雕像",TabletOfTruth:"真理石板",UnrestSite:"无休之处",Wellspring:"泉水",WhisperingHollow:"低语空谷",WoodCarvings:"木雕",
 BrainLeech:"脑蛭",RoomFullOfCheese:"满屋芝士",SelfHelpBook:"自助指南",SlipperyBridge:"滑脚木桥",TeaMaster:"茶艺大师",TheFutureOfPotions:"药水的未来？",TheLegendsWereTrue:"传说是真的",ThisOrThat:"这个还是那个？"
};
const potions={StrengthPower:["力量药水",2,0],block:["格挡药水",12,0],DexterityPower:["敏捷药水",2,1],energy:["能量药水",2,1],ArtifactPower:["远古药水",1,2]};
Object.assign(potions,potionPool,morePots);
let commonPotions=Object.keys(potionPool);
Object.assign(potions,{
 StarPotion:["星星药水",0,0,"获得3★。","AnyPlayer"],
 KingsCourage:["王之勇气",0,1,"铸造15。","AnyPlayer"],
 CosmicConcoction:["宇宙药剂",0,2,"将3张升级的无色牌加入你的手牌。","AnyPlayer"],
 PoisonPotion:["毒药水",0,0,"给予6层中毒。","AnyEnemy"],
 GhostInAJar:["罐装幽灵",0,2,"获得1层无实体。","AnyPlayer"],
 CunningPotion:["狡诈药水",0,1,"将3张小刀+加入你的手牌。","AnyPlayer"]
});
function rollPotion(exclude=[]){
 const roll=gameRandom(),rank=roll<.65?0:roll<.90?1:2;
 return pick(commonPotions.filter(k=>potions[k][2]===rank&&!exclude.includes(k)))
}
potions.GlowwaterPotion=["发光水",10,0];potions.PotionShapedRock=["药水形状的石头",15,0];potions.Ambergris=["龙涎香",50,2];
function drink(i){
 const k=run.potions[i];
 const n=({block:playerState[2],energy:playerState[3]})[k]??Number(Object.fromEntries(split(playerState[4]).map(x=>x.split(":")))[k]||0);
 function apply(value,key=k){
  sfx.play("potion_slosh_1");
  run.potions.splice(i,1);belt();
  if(key==="EntropicBrew"){while(run.potions.length<slots())run.potions.push(rollPotion(["FairyInABottle","EntropicBrew","FruitJuice"]));belt()}
  return act(["potion",key,value,Number(has("ReptileTrinket")),Number(has("BeltBuckle")&&!run.potions.length)].join(","))
 }
 const kind={AttackPotion:"攻击",PowerPotion:"能力",SkillPotion:"技能",ColorlessPotion:"无色"}[k];
 const group=type=>type==="无色"?samples.filter(d=>d[0]===type):rewards.filter(d=>d[0]===type);
 if(kind){
  const cache=battleStart.potionChoices??={};
  const list=cache[k]??=shuffle(group(kind)).slice(0,3).map(d=>d[5]);
  return deckView(list,potions[k][0],{pick:([j])=>{delete cache[k];apply(list[j],"Draft")}})
 }
 if(k==="OrobicAcid")return apply(["攻击","技能","能力"].map(t=>pick(group(t))[5]).join("."),"Draft");
 const source={Ashwater:hand,GamblersBrew:hand,TouchOfInsanity:hand,LiquidMemories:discardKeys,DropletOfPrecognition:battleStart.draw}[k];
 if(source){
  if(hand.length>=10&&source!==hand)return inspectBox(potions[k][0],"手牌已满。",[back]);
  if(!source.length)return inspectBox(potions[k][0],"当前牌堆为空。",[back]);
  return deckView(source,potions[k][0],{max:["Ashwater","GamblersBrew"].includes(k)?source.length:1,pick:ids=>apply(ids.join("."))})
 }
 if(k==="PotionShapedRock"||potions[k][4]==="AnyEnemy")return menu("选择目标",potions[k][3]||"造成 15 点伤害",[...foes.map((f,j)=>[String.fromCharCode(65+j)+" · "+monsterNames[f[0]],()=>apply(j)]),back]);
 return apply(n+potions[k][1])
}
function gainMax(n){run.max+=n;run.hp=Math.min(run.max,run.hp+Math.max(n,0))}
function heal(n){if(n>0&&run.hp<run.max)sfx.play("heal_v2_layer1");run.hp=Math.min(run.max,run.hp+n)}
function hatch(){run.deck.splice(run.deck.indexOf("ByrdonisEgg"),1,"ByrdSwoop");run.relics.push("异鸟宝宝");run.counts.Byrdpip=0;campDone("egg")}
function prepareDeck(deck,intro=[]){
 if(run.badTea)intro.push([null,"Dazed"],[null,"Dazed"]);
 if(run.badTea)deck=shuffle([...deck,"Dazed","Dazed"]);
 if(run.bone)deck=deck.map((k,i)=>i<5&&canUpgrade(k)?(intro.push([k,k+"+"]),k+"+"):k);
 return deck.sort((a,b)=>Number(b.includes("RoyallyApproved")||card(b)[4].includes("固有。"))-Number(a.includes("RoyallyApproved")||card(a)[4].includes("固有。")))
}
function startBuffs(frame){
 const a=frame.split("|"),p=Object.fromEntries(split(a[6]).map(x=>x.split(":")));
 const buffs=[],str=run.lifts+(run.ember?2:0);
 if(str)buffs.push("dev,StrengthPower,0,"+(str+Number(p.StrengthPower||0)));
 if(has("BeltBuckle")&&!run.potions.length)buffs.push("dev,DexterityPower,0,"+(2+Number(p.DexterityPower||0)));
 if(run.teaReady)buffs.push("dev,energy,0,"+(2+Number(a[5])));

 return buffs
}
function afterFight(room,noDrop=false){
 if(run.relics.includes("天选芝士"))gainMax(1);
 if(run.ember)run.ember--;run.badTea=run.bone=false;
 if(run.deck.includes("Guilty")&&--run.guilt===0)while(run.deck.includes("Guilty"))run.deck.splice(run.deck.indexOf("Guilty"),1);
 if(noDrop)return null;
 if(has("WhiteBeastStatue"))return rollPotion();
 const odds=run.potionOdds??40,drop=gameRandom()*100<odds+(room==="Elite"?12.5:0);
 run.potionOdds=odds+(drop?-10:10);
 return drop?rollPotion():null
}
function eligible(id){
 if(id==="WarHistorianRepy"||run.act>=3&&["TheLegendsWereTrue","TheLanternKey"].includes(id))return false;
 const r=run,d=r.deck;
 if(id==="WuppyInTrouble")return !has("Wuppy");
 if(id==="DrowningBeacon")return !has("FresnelLens")&&r.max>13;
 if(id==="EndlessConveyor")return r.gold>=120;
 if(id==="WaterloggedScriptorium")return r.gold>=55;
 if(id==="Amalgamator")return starterCards().some(k=>d.filter(c=>plain(c)===k).length>=2);
 if(id==="ZenWeaver")return r.gold>=25;
 if(id==="ColossalFlower"&&has("PollinousCore")||id==="LostWisp"&&has("LostWisp"))return false;
 return ({ByrdonisNest:!d.includes("ByrdonisEgg")&&!r.relics.includes("异鸟宝宝"),LuminousChoir:r.gold>=149&&d.length>=3,MorphicGrove:r.gold>=100&&d.filter(changeable).length>=2,UnrestSite:r.hp<=r.max*.7,WhisperingHollow:r.gold>=44,WoodCarvings:d.some(isBasic),TeaMaster:r.gold>=150,TheFutureOfPotions:r.potions.length>=2,TheLegendsWereTrue:r.hp>=10,SlipperyBridge:r.path.length>=6&&d.length>1})[id]??true
}
function isBasic(k){return startDeck().includes(plain(k))}
function changeable(k){return !["任务","诅咒","状态"].includes(card(k)[0])}
function startEvent(id){
 const r=run,d=r.deck,available=Object.keys(events).filter(k=>!dockEvents[k]&&(!underdocks.Events[k]||k==="SunkenStatue")&&(!hive.Events[k]||k==="SunkenStatue")&&!glory.Events[k]&&eligible(k));
 id??=pick(available.filter(x=>!r.seen.includes(x)))||pick(available);
 r.seen.push(id);
 const title="？ "+events[id],info=()=>"生命 "+r.hp+" / "+r.max+"　金币 "+r.gold+"　药水 "+r.potions.length+"/"+slots();
 function show(opts,msg=""){
  if(!opts.some(o=>o[1]))opts.push(["离开",finish]);
  menu(title,msg,opts)
 }
 function done(){if(r.hp<=0){r.hp=0;r.finished=true;return menu("本局结束",events[id]+"中失去了最后的生命。",[["查看路线",finish]])}finish()}
 const pay=(amount,fn=done)=>()=>{r.hp-=amount;if(r.hp<=0)done();else fn()};
 function add(k){addCard(k);done()}
 function potion(n=1){
  const got=[];
  while(n--&&r.potions.length<slots()){const k=rollPotion();r.potions.push(k);got.push(potions[k][0])}
  show([["继续",done]],got.join("、")||"药水栏已满")
 }
 function relic(){relicLoot(1,done)}
 function choose(msg,filter,apply,count=1){
  const ids=d.flatMap((k,i)=>filter(k)?[i]:[]);
  if(ids.length<count)return show([["离开",done]],"符合条件的牌不足");
  deckView(ids.map(i=>d[i]),msg+" · 选择 "+count+" 张",{required:true,min:count,max:count,pick:rows=>{
   rows.map(i=>ids[i]).sort((a,b)=>b-a).forEach(i=>apply(i));done()
  }})
 }
 function draft(list,n=1){
  deckView(list.map(c=>c[5]),"选择 "+n+" 张加入牌组",{required:true,min:n,max:n,pick:rows=>{rows.forEach(i=>addCard(list[i][5]));done()}})
 }
 function transform(n=1){choose("变化",changeable,i=>d[i]=pick(rewards.filter(a=>a[5]!==plain(d[i])))[5],n)}
 function upgrade(){choose("升级",canUpgrade,i=>d[i]+="+")}
 function enchant(type,desc,test){
  const ok=k=>!k.includes("@")&&changeable(k)&&test(k);
  return [enchantNames[type]+" · "+desc,d.some(ok)?()=>choose("附魔 · "+enchantNames[type],ok,i=>d[i]=plain(d[i])+"@"+type+(d[i].endsWith("+")?"+":"")):null]
 }
 function soul(){
  const ok=k=>!k.includes("@")&&changeable(k)&&/(^|。)\s*消耗。/.test(card(k)[4]);
  return ["灵魂之力 · 移除一张牌的消耗，获得腐朽",d.some(ok)?()=>choose("移除消耗",ok,i=>{d[i]=attach(d[i],"SoulsPower");addCard("Decay")}):null]
 }
 function bridge(){
  const i=pick(d.flatMap((k,j)=>card(k)[4].includes("永恒")||["Greed","AscendersBane","Folly"].includes(plain(k))?[]:[j]));
  if(i===undefined)return show([["离开",done]],"没有可移除的卡牌");
  show([["松手 · 移除 "+cn(d[i]),()=>{d.splice(i,1);done()}],["坚持 · 失去 3 生命，重抽",pay(3,bridge)]])
 }
 function tablet(n=0,msg=""){
  const valid=d.map((k,i)=>canUpgrade(k)?i:-1).filter(i=>i>=0);
  show([["解读 · 失去 3 最大生命，升级"+(n>=4?"全部牌":"随机一张牌"),r.max>3&&valid.length?()=>{
   gainMax(-3);if(n>=4){valid.forEach(i=>d[i]+="+");return done()}
   const i=pick(valid);d[i]+="+";tablet(n+1,"已升级 "+cn(d[i]))
  }:null],n?["停止解读",done]:["砸碎 · 回复 20 生命",()=>{heal(20);done()}]],msg)
 }
 const tribute=149-Math.floor(gameRandom()*50),loot=id==="DenseVegetation"?61+Math.floor(gameRandom()*39):41+Math.floor(gameRandom()*28),rest=Math.floor(r.max*.3);
 function flower(i){
  const value=[35,75,135][i],hp=5+i;
  show([["获得 "+value+" 金币",()=>{coins(value);done()}],
    ["失去 "+hp+" 生命 · "+(i===2?"获得花粉核心":"继续深入"),pay(hp,()=>i===2?grant("PollinousCore",done):flower(i+1))]])
 }
 function removeCards(n,price,curse){
  const valid=k=>!["Greed","AscendersBane","Folly"].includes(plain(k));
  if(r.gold<price||d.filter(valid).length<=n)return null;
  const positions=d.flatMap((k,i)=>valid(k)?[i]:[]);
  return ()=>deckView(positions.map(i=>d[i]),"选择移除 "+n+" 张牌",{min:n,max:n,confirm:"确认移除",cancel:()=>{r.seen.pop();startEvent(id)},pick:selection=>{
   const ids=selection.map(i=>positions[i]);
   r.gold-=price;ids.sort((a,b)=>b-a).forEach(i=>d.splice(i,1));if(curse)addCard(curse);done()
  }})
 }
 switch(id){
 case "AbyssalBaths":{
  function soak(n){show([["最大生命 +2，受到"+n+"点伤害",()=>{gainMax(2);pay(n,()=>soak(n+1))()}],n===3?["回复10点生命",()=>{heal(10);done()}]:["离开",done]])}
  return soak(3)
 }
 case "DrowningBeacon":return show([["获得发光水 · 消耗手牌并抽10张",()=>{if(r.potions.length<slots()){r.potions.push("GlowwaterPotion");return done()}show([...r.potions.map((k,i)=>["替换"+potions[k][0],()=>{r.potions[i]="GlowwaterPotion";done()}]),["放弃",done]])}],["失去13最大生命，获得菲涅耳透镜",r.max>13?()=>{gainMax(-13);grant("FresnelLens",done)}:null]]);
 case "EndlessConveyor":{
  function serve(prev=-1){
   const foods=[["最大生命 +4",()=>gainMax(4)],["回复10生命",()=>heal(10)],["随机无色牌",()=>addCard(pick(samples.filter(c=>c[0]==="无色"))[5])],["获得疯狂进食",()=>addCard("FeedingFrenzy")],["随机升级一张牌",()=>randomUpgrade()],["变化一张随机牌",()=>{const i=pick(d.flatMap((k,j)=>changeable(k)?[j]:[]));if(i!=null)d[i]=pick(rewards.filter(c=>c[5]!==plain(d[i])))[5]}]];
   const i=pick(foods.flatMap((_,j)=>j===prev?[]:[j]));
   if(prev>=0&&gameRandom()<.05)return show([["获得75金币",()=>{coins(75);done()}]]);
   show([["支付40金币 · "+foods[i][0],r.gold>=40?()=>{r.gold-=40;foods[i][1]();serve(i)}:null],["离开",done]])
  }
  return serve()
 }
 case "PunchOff":return show([["战斗 · 获取遗物和药水",()=>fight("PunchOffEventEncounter")],["获得受伤和随机遗物",()=>{addCard("Injury");relic()}]]);
 case "SpiralingWhirlpool":return show([["回复"+Math.floor(r.max*.33)+"生命",()=>{heal(Math.floor(r.max*.33));done()}],enchant("Spiral","重放1",k=>starterCards().includes(plain(k))),["获得苦恼和随机遗物",()=>{addCard("Writhe");relic()}]]);
 case "SunkenTreasury":return show([["小宝箱 · 60金币",()=>{coins(60);done()}],["大宝箱 · 333金币和贪婪",()=>{coins(333);add("Greed")}]]);
 case "DoorsOfLightAndDark":return show([["移除一张牌",removeCards(1,0)],["升级一张牌",d.some(canUpgrade)?upgrade:null]]);
 case "TrashHeap":return show([["失去8生命 · 获得旧日遗物",pay(8,()=>grant(pick(["MawBank","TheBoot","HandDrill","DreamCatcher","DarkstonePeriapt"].filter(k=>!has(k))),done))],["100金币 · 获得旧日卡牌",()=>{coins(100);add(pick(["Clash","Entrench","DualWield"].filter(k=>db[k])))}]]);
 case "WaterfallOfObviousSecrets":return show([["获得黯淡匕首",()=>add("DingyDagger")],["70金币 · 随机稀有牌",r.gold>=70?()=>{r.gold-=70;add(pick(rewards.filter(c=>c[1]===2))[5])}:null],["获得两张愧疚和随机遗物",()=>{r.guilt=5;addCard("Guilty");addCard("Guilty");relic()}]]);
 case "WaterloggedScriptorium":{
  function steady(price,n){const ok=k=>changeable(k)&&!k.includes("@")&&!card(k)[4].includes("保留");
   return [price+"金币 · 给"+n+"张牌附魔稳定",r.gold>=price&&d.filter(ok).length>=n?()=>{r.gold-=price;choose("获得保留",ok,i=>d[i]=attach(d[i],"Steady"),n)}:null]}
  return show([["最大生命 +6",()=>{gainMax(6);done()}],steady(55,1),steady(120,2)])
 }
 case "WuppyInTrouble":{
  const loss=Math.ceil(r.hp*.05);
  function rescue(h){r.wuppyMax=h;r.counts.Wuppy=h;grant("Wuppy",done)}
  return show([["获得受伤 · 救下60生命的瓦皮",()=>{addCard("Injury");rescue(60)}],["失去"+loss+"生命 · 救下30生命的瓦皮",pay(loss,()=>rescue(30))],["获得随机药水",()=>potion()]])
 }
 case "BattlewornDummy":return show(["75生命 · 随机药水","150生命 · 随机升级两张牌","300生命 · 随机遗物"].map((label,i)=>[label,()=>fight("BattlewornDummyEventV"+(i+1)+"Encounter")]),"在 3 回合内击败训练假人才能获得奖励。");
 case "GraveOfTheForgotten":return show([soul(),[relicLabel("ForgottenSoul"),()=>grant("ForgottenSoul",done)]]);
 case "HungryForMushrooms":return show(["BigMushroom","FragrantMushroom"].map(k=>[relicLabel(k),()=>grant(k,done)]));
 case "Reflections":return show([["复制整个牌组，获得霉运",()=>{d.push(...d.slice());add("BadLuck")}],["随机降级2张牌，再随机升级4张牌",()=>{shuffle(d.flatMap((c,i)=>c.endsWith("+")?[i]:[])).slice(0,2).forEach(i=>d[i]=d[i].slice(0,-1));randomUpgrade(()=>true,4);done()}]]);
 case "RoundTeaParty":return show([["回满生命，获得王室猛毒",()=>{heal(r.max);grant("RoyalPoison",done)}],["失去11点生命，获得随机遗物",pay(11,relic)]]);
 case "ShrineOfTheWarlord":return show([["获得强悍护盾",()=>add("MightyShield")],["获得强悍武器",()=>add("MightyWeapon")],["获得笨拙和强悍翅膀",()=>{addCard("Clumsy");grant("MightyWings",done)}]]);
 case "ThermaeNonupeipe":return show([["支付88金币，获得浴巾",r.gold>=88?()=>{r.gold-=88;grant("BathTowel",done)}:null],["失去全部金币，获得浴袍",()=>{r.gold=0;grant("BathRobes",done)}]]);
 case "Trial":return show([["判决有罪 · 获得悔恨和2件遗物",()=>{addCard("Regret");relicLoot(2,done)}],["判决无罪 · 获得羞耻并升级2张牌",()=>{addCard("Shame");randomUpgrade(()=>true,2);done()}]]);
 case "Amalgamator":return show([[starterCards()[0],"UltimateStrike"],[starterCards()[1],"UltimateDefend"]].map(([k,target])=>{
  return ["融合两张"+cn(k)+" → "+cn(target)+" · "+card(target)[4],d.filter(c=>plain(c)===k).length>=2?()=>{
   let left=2;choose("融合 · "+cn(target),c=>plain(c)===k,i=>{d.splice(i,1);if(!--left)addCard(target)},2)
  }:null]
 }));
 case "Bugslayer":return show(["Exterminate","Squash"].map(k=>[cn(k)+" · "+card(k)[4],()=>add(k)]));
 case "ColorfulPhilosophers":{
  const choose=(role,rank)=>rank===3?done():offer("色彩哲学家 · "+role.name+" · "+tiers[rank]+"（"+(rank+1)+"/3）",shuffle(rolePool(role.id).filter(c=>c[1]===rank)).slice(0,3),()=>choose(role,rank+1));
  return show(shuffle(jobs.filter(j=>j.id!==selectedRole)).slice(0,3).map(j=>[j.color+" · "+j.name,()=>choose(j,0)]),"依次选择普通、罕见、稀有奖励。每组可选一张或跳过。")
 }
 case "ColossalFlower":return flower(0);
 case "FieldOfManSizedHoles":return show([enchant("PerfectFit","洗牌时放到抽牌堆顶",()=>true),["移除2张牌，获得凡庸",removeCards(2,0,"Normality")]]);
 case "InfestedAutomaton":return show([["随机能力牌",()=>add(pick(rewards.filter(c=>c[0]==="能力"))[5])],["随机0费牌",()=>add(pick(rewards.filter(c=>c[3]===0))[5])]]);
 case "LostWisp":return show([soul(),["获得迷失鬼火和腐朽",r.max>1?()=>{addCard("Decay");grant("LostWisp",done)}:null],["获得60金币",()=>{coins(60);done()}]]);
 case "SpiritGrafter":return show([["回复25生命，获得羽化",()=>{heal(25);add("Metamorphosis")}],["失去10生命，升级一张牌",d.some(canUpgrade)?pay(10,upgrade):null]]);
 case "TheLanternKey":return show([["留下钥匙 · 挑战神秘骑士",()=>fight("MysteriousKnightEventEncounter")],["交还钥匙 · 获得100金币",()=>{coins(100);done()}]]);
 case "ZenWeaver":return show([["25金币 · 获得开悟",r.gold>=25?()=>{r.gold-=25;add("Enlightenment")}:null],["125金币 · 移除1张牌",removeCards(1,125)],["250金币 · 移除2张牌",removeCards(2,250)],["离开",done]]);

 case "Bell":return show([["敲钟 · 失去 9 生命，取得遗物",r.hp>9?pay(9,relic):null],["收走铜片 · 获得 35 金币",()=>{coins(35);done()}]]);
 case "Lock":return show([["付 60 金币 · 移除一张牌",r.gold>=60&&d.length>1&&d.some(changeable)?()=>{r.gold-=60;choose("移除",changeable,i=>d.splice(i,1))}:null],["绕行 · 回复 5 生命",()=>{heal(5);done()}]]);
 case "Kiln":return show([["添煤 · 失去 5 生命，升级一张牌",r.hp>5&&d.some(canUpgrade)?pay(5,upgrade):null],["离开",done]]);
 case "Market":return show([["付 40 金币 · 随机药水",r.gold>=40&&r.potions.length<slots()?()=>{r.gold-=40;potion()}:null],["付 110 金币 · 遗物",r.gold>=110?()=>{r.gold-=110;relic()}:null],["离开",done]]);
 case "Net":return show([["拉起沉网 · 120 金币和一张贪婪",()=>{coins(120);add("Greed")}],["割断绳索 · 变化一张牌",d.some(changeable)?()=>transform():null],["离开",done]]);
 case "Lens":return show([enchant("Sharp","攻击伤害 +2",k=>card(k)[0]==="攻击"),["抛光 · 变化两张牌",d.filter(changeable).length>=2?()=>transform(2):null],["离开",done]]);
 case "Mist":return show([["献出 6 最大生命 · 选择一张稀有牌",r.max>6?()=>{gainMax(-6);offer("雾中灯塔",drops("Boss"),done)}:null],["拾取灯油 · 获得 48 金币",()=>{coins(48);done()}]]);
 case "Bath":return show([["温泉 · 回复 18 生命",()=>{heal(18);done()}],["冷浴 · 最大生命 +4",()=>{gainMax(4);done()}]]);
 case "AromaOfChaos":return show([["变化一张牌",d.some(changeable)?()=>transform():null],["升级一张牌",d.some(canUpgrade)?upgrade:null]]);
 case "ByrdonisNest":return show([["吃掉 · 最大生命 +7",()=>{gainMax(7);done()}],["带走 · 多尼斯异鸟蛋，可在休息处孵化",()=>add("ByrdonisEgg")]]);
 case "DenseVegetation":return show([["回复 "+rest+" 生命，进入战斗",()=>{heal(rest);fight(pick(pool.slice(4,16)))}],["获得 "+loot+" 金币，失去 8 生命",pay(8,()=>{coins(loot);done()})]]);
 case "JungleMazeAdventure":return show([["独自探索 · 获得 150 金币，失去 18 生命",pay(18,()=>{coins(150);done()})],["结伴 · 获得 50 金币",()=>{coins(50);done()}]]);
 case "LuminousChoir":return show([["支付 "+tribute+" 金币，获得随机遗物",r.gold>=tribute?()=>{r.gold-=tribute;relic()}:null],["移除两张牌，获得孢子心灵",d.length>=3?()=>{d.push("SporeMind");choose("移除",k=>k!=="SporeMind",i=>d.splice(i,1),2)}:null]]);
 case "MorphicGrove":return show([["失去全部金币，变化两张牌",()=>{r.gold=0;transform(2)}],["最大生命 +5",()=>{gainMax(5);done()}]]);
 case "SapphireSeed":return show([["回复 9 生命，升级一张牌",d.some(canUpgrade)?()=>{heal(9);upgrade()}:null],enchant("Sown","每场首次打出获得 1 能量",()=>true)]);
 case "SunkenStatue":return show([["失去 7 生命，获得 111 金币",pay(7,()=>{coins(111);done()})],[relicLabel("SwordOfStone"),()=>grant("SwordOfStone",done)]]);
 case "WarHistorianRepy":{
  const unlock=fn=>()=>{const i=d.findIndex(k=>plain(k)==="LanternKey");if(i>=0)d.splice(i,1);fn()};
  return show([[relicLabel("HistoryCourse"),unlock(()=>grant("HistoryCourse",done))],["获得 2 瓶药水和 2 件遗物",unlock(()=>{gainPotions(2);relicLoot(2,done)})]],"交出灯火钥匙")
 }
 case "TabletOfTruth":return tablet();
 case "UnrestSite":return show([["最大生命 −8，获得随机遗物",r.max>8?()=>{gainMax(-8);relic()}:null],["回满生命，获得睡眠不佳",()=>{heal(r.max);add("PoorSleep")}]]);
 case "Wellspring":return show([["移除一张牌，获得愧疚（5 场后消失）",()=>choose("移除",()=>true,i=>{d.splice(i,1);d.push("Guilty");r.guilt=5})],["获得随机药水",()=>potion()]]);
 case "WhisperingHollow":return show([["支付 35 金币，获得两瓶药水",r.gold>=35?()=>{r.gold-=35;potion(2)}:null],["失去 9 生命，变化一张牌",d.some(changeable)?pay(9,()=>transform()):null]]);
 case "WoodCarvings":return show([...["Peck","ToricToughness"].map(k=>["初始牌变为"+cn(k)+" · "+card(k)[4],()=>choose("变化",isBasic,i=>d[i]=k)]),enchant("Slither","抽到时费用随机为 0 到 3",k=>typeof card(k)[3]==="number")]);
 case "BrainLeech":return show([["失去 5 生命，选择无色牌",pay(5,()=>offer("脑蛭 · 无色牌",shuffle(samples.filter(a=>a[0]==="无色")).slice(0,3),done))],["从五张随机牌选一张",()=>draft(shuffle(rewards).slice(0,5))]]);
 case "RoomFullOfCheese":return show([["八张普通牌中选两张",()=>draft(shuffle(rewards.filter(x=>x[1]===0)).slice(0,8),2)],["失去 14 生命，获得天选芝士 · 每次胜利最大生命 +1",pay(14,()=>{r.relics.push("天选芝士");done()})]]);
 case "SelfHelpBook":return show([enchant("Sharp","攻击伤害 +2",k=>card(k)[0]==="攻击"),enchant("Nimble","技能格挡 +2",k=>card(k)[0]==="技能"&&card(k)[4].includes("格挡")),enchant("Swift","能力首次打出抽两张",k=>card(k)[0]==="能力")]);
 case "SlipperyBridge":return bridge();
 case "TeaMaster":return show([["骨茶 · 50 金币，下场初始手牌升级",r.gold>=50?()=>{r.gold-=50;r.bone=true;done()}:null],["余烬茶 · 150 金币，五场战斗开始获得 2 力量",r.gold>=150?()=>{r.gold-=150;r.ember=5;done()}:null],["无礼之茶 · 下场加入两张晕眩",()=>{r.badTea=true;done()}]]);
 case "TheFutureOfPotions":return show(r.potions.map((k,i)=>{const a=pick(rewards.filter(x=>x[1]===potions[k][2]));return [potions[k][0]+" → 已升级的"+tiers[a[1]]+a[0]+"牌",()=>{r.potions.splice(i,1);add(a[5]+"+")}]}));
 case "TheLegendsWereTrue":return show([["带走藏宝图 · 下一幕生效",()=>add("SpoilsMap")],["失去 8 生命，获得随机药水",pay(8,()=>potion())]]);
 case "ThisOrThat":return show([["获得笨拙与随机遗物",()=>{d.push("Clumsy");relic()}],["失去 6 生命，获得 "+loot+" 金币",pay(6,()=>{coins(loot);done()})]])
 }
}

