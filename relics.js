const rankName={Event:"事件",Ancient:"古神",Starter:"初始",Common:"普通",Uncommon:"罕见",Rare:"稀有",Shop:"商店",Neow:"涅奥"};
const tracked=["Wuppy","PenNib","HappyFlower","Pendulum","JossPaper","TuningFork","Nunchaku"];
const has=k=>!!run?.owned?.includes(k);
const relicName=k=>relicData[k][0];
const relicLabel=k=>"◆ "+relicName(k)+" · "+rankName[relicData[k][1]]+"\n"+relicData[k][2];
const slots=()=>3-(asc()>=4?1:0)+(has("AlchemicalCoffer")?4:0)+(has("PotionBelt")?2:0)+(has("PhialHolster")?1:0);
function coins(n){
 const amount=Math.floor(n*(has("BowlerHat")?1.25:1));
 run.gold+=amount;if(has("DragonFruit"))gainMax(1);return amount
}
function learned(k){
 const d=card(k),egg={攻击:"MoltenEgg",技能:"ToxicEgg",能力:"FrozenEgg"}[d[6]||d[0]];
 return has(egg)&&canUpgrade(k)?k+"+":k
}
function addCard(k){
 let next=learned(k);
 if(has("FresnelLens")&&!next.includes("@")&&card(next)[4].includes("格挡")&&changeable(next))next=attach(next,"Nimble");
 run.deck.push(next);
 if(has("DarkstonePeriapt")&&card(k)[0]==="诅咒")gainMax(6);
 if(has("LuckyFysh"))coins(15);
 if(has("BookOfFiveRings")&&++run.books%5===0)heal(20)
}
function randomUpgrade(filter=()=>true,count=1){
 shuffle(run.deck.map((k,i)=>i).filter(i=>canUpgrade(run.deck[i])&&filter(run.deck[i]))).slice(0,count).forEach(i=>run.deck[i]+="+")
}
function findRelic(rank,except=[],shop=false){
 const all=Object.keys(relicData).filter(k=>(!relicRoles[k]||relicRoles[k]===selectedRole)&&!has(k)&&!except.includes(k)&&(!shop||relicData[k][4]));
 if(rank)return pick(all.filter(k=>relicData[k][1]===rank));
 const roll=gameRandom(),normal=all.filter(k=>["Common","Uncommon","Rare"].includes(relicData[k][1]));
 return pick(normal.filter(k=>relicData[k][1]===(roll<.5?"Common":roll<.83?"Uncommon":"Rare")))||pick(normal)
}
function relicBook(){
 if(busy||!run)return;
 const panel=el("choice").matches(".lootWindow[open]")?inspectBox:menu;
 function gallery(rank){
  panel("遗物图鉴 · "+rankName[rank],"点返回查看其他类别。",[[ "返回",relicBook],...Object.keys(relicData).filter(k=>relicData[k][1]===rank).map(k=>[(has(k)?"已持有　":"")+relicLabel(k),null,"relicChoice"])])
 }
 panel("我的遗物 · "+run.owned.length,"v0.9.7　A"+asc()+"\n"+run.owned.map(k=>relicLabel(k)+(k==="SilverCrucible"?"　剩余 "+(run.silver||0)+" 次":"")+(tracked.includes(k)?"　计数 "+(run.counts[k]||0):"")).join("\n\n")+(run.relics.length?"\n"+run.relics.join("、"):""),[back,...Object.keys(rankName).map(r=>["查看"+rankName[r]+"遗物",()=>gallery(r)])])
}
el("relics").onclick=relicBook;
function grant(k,next){
 if(!k||has(k))return next();
 run.owned.push(k);
 const d=run.deck,t=relicName(k);
 function select(filter,fn,n=1,optional=false){
  const opts=d.flatMap((key,i)=>filter(key)?[[(i+1)+" · "+cn(key)+"　"+card(key)[4],()=>{fn(i);if(n>1)select(filter,fn,n-1,optional);else next()}]]:[]);
  if(!opts.length)return next();
  if(optional)opts.push(["完成",next]);menu(t,relicData[k][2],opts)
 }
 function enchant(tag,ok,n=1){select(c=>changeable(c)&&!c.includes("@")&&ok(card(c)[6]||card(c)[0]),i=>d[i]=attach(d[i],tag),n,n>1)}
 switch(k){
 case "PaelsHorn":addCard("Relax");addCard("Relax");break;
 case "LoomingFruit":gainMax(31);break;
 case "SignetRing":coins(888);break;
 case "JewelryBox":addCard("Apotheosis");break;
 case "TanxsWhistle":addCard("Whistle");break;
 case "Claws":return select(c=>changeable(c)&&plain(c)!=="Maul",i=>d[i]="Maul"+(d[i].endsWith("+")?"+":""),6,true);
 case "BiiigHug":return select(changeable,i=>d.splice(i,1),4);
 case "PreservedFog":addCard("Folly");return select(changeable,i=>d.splice(i,1),3);
 case "DistinguishedCape":
  for(let i=0;i<2;i++)addCard(pick(samples.filter(a=>a[0]==="诅咒"&&!["AscendersBane","Greed","Folly"].includes(a[5])))[5]);
  for(let i=0;i<3;i++)addCard("Apparition");break;
 case "Glitter":break; // Permanent effect checked for each reward group.
 case "BigMushroom":gainMax(20);break;
 case "FragrantMushroom":run.hp-=15;randomUpgrade(()=>true,2);break;
 case "GlassEye":return glassEye(0,next);
 case "AlchemicalCoffer":for(let i=0;i<4;i++)run.potions.push(rollPotion());break;
 case "SandCastle":randomUpgrade(()=>true,6);break;
 case "YummyCookie":return select(canUpgrade,i=>d[i]+="+",4);
 case "Storybook":addCard("BrightestFlame");break;
 case "Strawberry":case "LeesWaffle":gainMax(7);if(k==="LeesWaffle")heal(run.max);break;
 case "Mango":gainMax(14);break;
 case "Pear":gainMax(10);break;
 case "NutritiousOyster":gainMax(11);break;
 case "OldCoin":coins(300);break;
 case "GoldenPearl":coins(150);break;
 case "WarPaint":case "Whetstone":randomUpgrade(c=>card(c)[0]===(k==="WarPaint"?"技能":"攻击"),2);break;
 case "DollysMirror":return select(()=>true,i=>addCard(d[i]));
 case "Pomander":return select(canUpgrade,i=>d[i]+="+");
 case "PreciseScissors":case "PrecariousShears":
  if(k==="PrecariousShears")run.hp-=16;
  return select(()=>d.length>1,i=>d.splice(i,1),k==="PreciseScissors"?1:2);
 case "NewLeaf":return select(changeable,i=>d[i]=learned(pick(rewards.filter(a=>a[5]!==plain(d[i])))[5]));
 case "NeowsTalisman":case "LeafyPoultice":
  for(const id of starterCards()){const i=d.indexOf(id);if(i!==-1)d[i]=k==="NeowsTalisman"?id+"+":learned(pick(rewards)[5])}
  if(k==="LeafyPoultice")gainMax(-12);break;
 case "CursedPearl":addCard("Greed");coins(333);break;
 case "NeowsTorment":addCard("NeowsFury");break;
 case "DowsingRod":addCard("Dowsing");run.questRooms=0;break;
 case "NeowsSacrifice":addCard("Guilty");run.guilt=5;if(run.potions.length<slots())run.potions.push("Ambergris");break;
 case "ArcaneScroll":addCard(pick(rewards.filter(a=>a[1]===2))[5]);break;
 case "HeftyTablet":addCard("Injury");return offer(t,drops("Boss"),next);
 case "LeadPaperweight":return offer(t,shuffle(samples.filter(a=>a[0]==="无色")).slice(0,2),next);
 case "LostCoffer":gainPotions(1);return offer(t,drops("Monster"),next);
 case "PhialHolster":gainPotions(2);break;
 case "Cauldron":return brew(5,next);
 case "LargeCapsule":starterCards().forEach(addCard);return relicLoot(2,next);
 case "SmallCapsule":return relicLoot(1,next);
 case "NeowsBones":{
  addCard(pick(["Injury","Clumsy","PoorSleep"]));
  const ids=shuffle(positive.filter(x=>!has(x))).slice(0,2);
  return grant(ids[0],()=>grant(ids[1],next))
 }
 case "GnarledHammer":return enchant("Sharp3",c=>c==="攻击",3);
 case "Kifuda":return enchant("Adroit",()=>true,3);
 case "RoyalStamp":return enchant("RoyallyApproved",c=>c==="攻击"||c==="技能");
 case "PunchDagger":return enchant("Momentum",c=>c==="攻击");
 case "SilkenTress":run.gold=0;run.glam=true;break;
 case "SilverCrucible":run.silver=3;run.emptyChest=true;break;
 case "WingedBoots":run.flights=3;break;
 case "Orrery":return repeatReward(5,"Monster",next)
 }
 next()
}
function gainPotions(n){while(n-->0&&run.potions.length<slots())run.potions.push(rollPotion())}
function brew(n,next){
 const list=Array.from({length:n},()=>rollPotion());
 function show(){menu("制作药水","已携带 "+run.potions.length+" / "+slots(),[...list.map((k,i)=>[potions[k][0],run.potions.length<slots()?()=>{run.potions.push(...list.splice(i,1));show()}:null]),...run.potions.map((k,i)=>["丢弃 "+potions[k][0],()=>{run.potions.splice(i,1);show()}]),["完成",next]])}show()
}
function relicLoot(n,next,source="获得遗物"){
 const k=findRelic();if(!n||!k)return next();
 const resume=()=>n>1?relicLoot(n-1,next,source):next();
 menu(source,"选择是否带走遗物。",[[relicLabel(k),()=>grant(k,resume),"relicChoice"],["跳过",resume]])
}
const negative="NeowsSacrifice CursedPearl PrecariousShears LargeCapsule HeftyTablet SilverCrucible LeafyPoultice NeowsBones SilkenTress".split(" ");
const positive=Object.keys(relicData).filter(k=>relicData[k][1]==="Neow"&&!negative.includes(k));
function neow(){
 const ids=[...shuffle(positive).slice(0,2),pick(negative)];
 menu("涅奥 · 第一幕","初始遗物　"+(isRegent()?"天赋君权 · 开局获得 3★。":isSilent()?"蛇之戒指 · 首回合额外抽 2 张牌。":"燃烧之血 · 战斗胜利回复 6 点生命。")+"\n选择一件涅奥遗物。首领为"+tideName(run.boss)+"。",[...ids.map(k=>[relicLabel(k),()=>grant(k,finish),"relicChoice"]),[isDocks()?"直接进入暗港":"直接进入密林",finish]])
}
function attach(k,tag){return plain(k)+"@"+tag+(k.endsWith("+")?"+":"")}
function prepareOffer(list){
 const i=has("WingCharm")?Math.floor(gameRandom()*list.length):-1;
 const silver=has("SilverCrucible")&&run.silver>0;
 const keys=list.map((d,j)=>{
  let k=learned(d[5]);if((d.natural||silver||battleStart?.perfect)&&canUpgrade(k))k+="+";
  return (has("Glitter")||run.glam)?attach(k,"Glam"):i===j?attach(k,"Swift1"):k
 });
 if(silver)run.silver--;
 run.glam=false;
 const eggs=["MoltenEgg","ToxicEgg","FrozenEgg"].filter(has).map(relicName);
 const note=silver?"白银熔炉 · 本组升级，剩余 "+run.silver+" 次":battleStart?.perfect?"熔岩灯 · 无伤升级":eggs.length?"分类升级 · "+eggs.join("、"):"";
 return {keys,note}
}
function offer(title,list,next,info=""){
 return showOffer(title,prepareOffer(list),next,info)
}
function showOffer(title,{keys,note},next,info="",rerolled=false){
 menu(title,[info,note,"选择一张加入牌组 · 长按查看详情"].filter(Boolean).join("\n"),[["跳过",next,"secondary"]]);
 if(has("Driftwood")&&!rerolled)button(el("options"),"重掷一次",()=>{
  el("choice").close();
  const last=[],fresh=keys.map(k=>{
   const d=card(k),pool=d[0]==="无色"?samples.filter(a=>a[0]==="无色"):rewards;
   const chosen=pick(pool.filter(a=>a[1]===d[1]&&!last.includes(a[5])&&a[5]!==plain(k)))||d;
   last.push(chosen[5]);
   return chosen[5]+(enchantKey(k)?"@"+enchantKey(k):"")+(k.endsWith("+")&&canUpgrade(chosen[5])?"+":"")
  });
  showOffer(title,{keys:fresh,note},next,info,true)
 },"secondary");
 const row=document.createElement("div");row.className="rewardRow";
 el("options").prepend(row);
 for(const k of keys){
  const d=card(k),b=button(row,"",()=>{if(busy||!el("choice").open)return;el("choice").close();addCard(k);next()},"rewardCard");
  frame(b,d,tiers[d[1]]);b.classList.toggle("plus",k.endsWith("+"));b.dataset.rank=d[1];
  const text=document.createElement("span");text.className="rewardText";text.textContent=d[4];b.append(text);longPress(b,k);
  if(!quietFX()){
   const cover=document.createElement("span");cover.className="rarityDrop";cover.textContent=["◇ 普通","◆ 罕见","✦ 稀有"][d[1]];b.append(cover);
   b.inert=true;
   const reveal=cover.animate([{opacity:1},{opacity:1,offset:.58},{opacity:0}],{duration:durationFor(600),fill:"forwards"});
   reveal.finished.then(()=>{cover.remove();b.inert=false});
   b.animate([{opacity:0,transform:"translateY(-30px) scale(.72)"},{opacity:1,transform:"translateY(0)",offset:.32},{transform:"rotateY(85deg)",offset:.59},{opacity:1,transform:"translateY(-5px) scale(1.04)",offset:.74},{opacity:1,transform:"none"}],{duration:durationFor(800),easing:"ease-out"})
  }
 }
}
function repeatReward(n,room,next){if(!n)return next();offer("卡牌奖励",drops(room),()=>repeatReward(n-1,room,next))}
function combatKeys(){
 return run.owned.filter(k=>(k!=="Wuppy"||run.counts.Wuppy>0)&&relicData[k][3]&&!(k==="LizardTail"&&run.tailUsed)).map(k=>k+(tracked.includes(k)?":"+(run.counts[k]||0):"")).join(",")
}
function recordRelics(fields){
 if(sandbox)return;
 for(const item of split(fields[21])){const [k,v]=item.split(":");run.counts[k]=+v}
 if(fields[23])run.tailUsed=true
}
function shopPrice(n){return Math.round(n*(has("MembershipCard")?.5:1)*(has("TheCourier")?.8:1))}
function shop(){
 const stock=drops("Shop",5).concat([1,2].map(r=>pick(samples.filter(d=>d[0]==="无色"&&d[1]===r)))),items=[],drinks=[rollPotion()];
 const sale=Math.floor(gameRandom()*5);
 while(drinks.length<3)drinks.push(rollPotion(drinks));
 for(let i=0;i<3;i++)items.push(findRelic(i===2?"Shop":null,items,true));
 function render(){
  const opts=[];
  function sell(label,base,fn,style="",ok=true){
   const p=shopPrice(base);
   opts.push([p+" 金币　"+label,ok&&run.gold>=p?()=>{run.gold-=p;if(p&&has("MawBank"))run.bankBroken=true;fn()}:null,style])
  }
  items.forEach((k,i)=>{if(!k)return;
   sell(relicLabel(k),{Common:150,Uncommon:250,Rare:300,Shop:150}[relicData[k][1]],()=>grant(k,()=>{items[i]=has("TheCourier")?findRelic(i===2?"Shop":null,items,true):null;render()}),"relicChoice")
  });
  stock.forEach((d,i)=>{if(d)sell((i===sale?"半价 · ":"")+d[2]+"\n"+d[4],Math.round([50,75,150][d[1]]*(i===sale?.5:i>=5?1.15:1)),()=>{addCard(d[5]);stock[i]=has("TheCourier")?(i>=5?pick(samples.filter(c=>c[0]==="无色"&&c[1]===d[1])):drops("Shop",1,d[0])[0]):null;render()})});
  drinks.forEach((k,i)=>{if(k)sell(potions[k][0]+" · "+tiers[potions[k][2]]+"\n"+(potions[k][3]||""),[50,75,100][potions[k][2]],()=>{run.potions.push(k);drinks[i]=has("TheCourier")?rollPotion():null;render()},"",run.potions.length<slots())});
  const fee=shopPrice(run.removal);
  opts.push(["移除一张牌 · "+fee+" 金币",run.gold>=fee&&run.deck.length>1?()=>menu("移除卡牌","选择一张移除。",[...run.deck.flatMap((k,i)=>["Greed","AscendersBane","Folly"].includes(plain(k))?[]:[[cn(k),()=>{run.deck.splice(i,1);run.gold-=fee;if(fee&&has("MawBank"))run.bankBroken=true;run.removal+=asc()>=6?50:25;render()}]]),["取消",render]]):null],["离开商店",finish,"secondary"]);
  menu("商人 · "+run.gold+" 金币","遗物、卡牌与药水",opts)
 }render()
}
let campUsed=[];
function campDone(key){
 campUsed.push(key);
 if(has("MiniatureTent"))camp();else finish()
}
function camp(){
 const pillow=has("RegalPillow")?15:0,baseHeal=Math.floor(run.max*30/100);
 const healAmount=Math.min(run.max-run.hp,baseHeal+pillow);
 const opts=[];
 function option(key,label,fn){if(!campUsed.includes(key))opts.push([label,fn])}
 if(run.deck.includes("ByrdonisEgg"))option("egg","孵化多尼斯异鸟蛋",hatch);
 option("smith","强化卡牌",run.deck.some(canUpgrade)?smith:null);
 if(has("Girya")&&run.lifts<3)option("lift","举重 · 永久增加 1 力量",()=>{run.lifts++;campDone("lift")});
 if(has("Shovel"))option("dig","挖掘遗物",()=>relicLoot(1,()=>campDone("dig")));
 option("rest","休息 · 回复 "+healAmount+" 点生命",()=>{heal(healAmount);if(has("TinyMailbox"))gainPotions(2);if(has("StoneHumidifier"))gainMax(5);if(has("DreamCatcher"))return offer("捕梦网",drops("Monster"),()=>campDone("rest"));campDone("rest")});
 if(has("MiniatureTent"))opts.push(["离开",finish]);
 menu("休息处","生命 "+run.hp+"/"+run.max+"\n休息回复上限的 30%（"+baseHeal+" 点）"+(pillow?" ＋ 枕头 15 点":"")+"，最多回满。",opts)
}


function replacements(){
 deckView(hand,"赌博筹码",{max:hand.length,hint:"选择要丢弃的手牌，返回则不换牌",confirm:"确认换牌",pick:ids=>act("replace,"+ids.join(""))})
}
