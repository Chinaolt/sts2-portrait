import json
from pathlib import Path
hive=json.loads(Path('hive.json').read_text(encoding='utf8'))
def extend(rows,ups,aims):
 for key,name,kind,cost,rank,n,u,desc in [
  ("DarkShackles","黑暗镣铐","技能",0,1,9,15,"使一名敌人在本回合失去{}点力量。消耗。"),
  ("DramaticEntrance","闪亮登场","攻击",0,1,11,15,"固有。对所有敌人造成{}点伤害。消耗。"),
  ("Impatience","急躁","技能",0,1,2,3,"如果手牌中没有攻击牌，抽{}张牌。"),
  ("PanicButton","应急按钮","技能",0,1,30,40,"获得{}点格挡。接下来2回合无法从卡牌中获得格挡。消耗。"),
  ("Panache","神气制胜","能力",0,1,10,14,"每当你在一回合内打出五张牌时，对所有敌人造成{}点伤害。"),
  ("Shockwave","震荡波","技能",2,1,3,5,"给予所有敌人{}层虚弱和易伤。消耗。"),
  ("TheBomb","炸弹","技能",2,1,40,50,"在3回合结束后，对所有敌人造成{}点伤害。"),
  ("Volley","连射","攻击","X",1,10,14,"随机对敌人造成{}点伤害X次。"),
  ("Production","生产制造","技能",0,1,2,3,"获得{}点能量。消耗。"),
  ("Fasten","勒紧","能力",1,1,4,6,"从“防御”牌中额外获得{}点格挡。"),
  ("BeatDown","狠揍","技能",3,2,3,4,"打出弃牌堆中的{}张随机攻击牌。"),
  ("Bolas","流星锤","攻击",0,2,3,4,"造成{}点伤害。在你的下个回合开始时，将此卡返回你的手牌。")
 ]:
  if key in aims:continue
  rows.append(["无色",rank,name,cost,desc.format(n),key,kind])
  ups[key]=[cost,desc.format(u)]
  aims[key]=key in ("DarkShackles","Bolas")
 def card(key,name,kind,cost,desc,upgrade=None,aim=False):
  rows.append([kind if kind in ['诅咒','任务'] else "事件",None,name,cost,desc,key,kind])
  aims[key]=aim
  if upgrade:ups[key]=[cost,upgrade]
 for key,name,n,u in [('UltimateStrike','究极打击',14,20),('UltimateDefend','究极防御',11,15)]:
  hit=key=='UltimateStrike'
  fmt='造成{}点伤害。' if hit else '获得{}点格挡。'
  card(key,name,'攻击' if hit else '技能',1,fmt.format(n),fmt.format(u),hit)
 card('Exterminate','杀灭','攻击',1,'对所有敌人造成3点伤害4次。','对所有敌人造成4点伤害4次。')
 card('Squash','压扁','攻击',1,'造成10点伤害，给予2层易伤。','造成12点伤害，给予3层易伤。',True)
 card('Normality','凡庸','诅咒','—','不能打出。在手牌中时，每回合最多打出3张牌。')
 card('Decay','腐朽','诅咒','—','不能打出。在手牌中结束回合时，受到2点伤害。')
 card('Metamorphosis','羽化','技能',2,'将3张随机攻击牌加入抽牌堆，本场战斗免费。消耗。','将5张随机攻击牌加入抽牌堆，本场战斗免费。消耗。')
 card('Enlightenment','开悟','技能',0,'本回合将当前手牌中耗能超过1的牌降至1费。','本场战斗将当前手牌中耗能超过1的牌降至1费。')
 card('LanternKey','灯火钥匙','任务','—','不能打出。用于解锁下一幕的特殊事件。')
 card('BrightestFlame','至亮之焰','技能',0,'获得2能量，抽2张牌，失去2点最大生命。','获得3能量，抽3张牌，失去2点最大生命。')
 card("MightyWeapon","强悍武器","攻击",1,"对所有敌人造成25点伤害，往抽牌堆加入2张晕眩。","对所有敌人造成30点伤害，往抽牌堆加入2张晕眩。")
 card("MightyShield","强悍护盾","技能",1,"获得20点格挡，往抽牌堆加入3张晕眩。","获得25点格挡，往抽牌堆加入3张晕眩。")
 card("BadLuck","霉运","诅咒","—","永恒。回合结束时若在手牌，失去13点生命。")
 card("Regret","悔恨","诅咒","—","回合结束时失去等同手牌数量的生命。")
 card("Shame","羞耻","诅咒","—","回合结束时获得1层脆弱。")
 card("Doubt","疑虑","诅咒","—","回合结束时获得1层虚弱。")
 card("Relax","放松","技能",3,"获得16点格挡，下回合抽2张牌并获得2能量。消耗。","获得18点格挡，下回合抽3张牌并获得3能量。消耗。")
 card("DingyDagger","黯淡匕首","攻击",0,"造成7点伤害。","造成11点伤害。",True)
 card("FeedingFrenzy","疯狂进食","技能",0,"本回合获得5点力量。","本回合获得7点力量。")
 card("Writhe","苦恼","诅咒","—","固有。不能打出。")
def relics_into(relics):
 for k,s in dict(FresnelLens="菲涅耳透镜 新加入牌组的格挡牌附魔灵巧2。",Wuppy="瓦皮 存活时替你吸收攻击伤害。",DarkstonePeriapt="黑石护符 每获得一张诅咒，最大生命增加6。",HandDrill="手钻 破除格挡时给予2层易伤。",MawBank="巨口储蓄罐 每上升一层获得12金币，在商店消费后失效。",DreamCatcher="捕梦网 休息时获得卡牌奖励。",TheBoot="发条靴 将1至4点未格挡的攻击伤害提高至5点。").items():
  name,desc=s.split(" ",1)
  relics[k]=[name,"Event",desc,k in ("Wuppy","HandDrill","TheBoot"),False]
 for key,line in dict(PaelsWing="佩尔之翼 每献祭两份卡牌奖励获得一件遗物",PaelsHorn="佩尔之角 获得两张放松",LoomingFruit="布质果实 最大生命增加31",Glitter="亮片 以后卡牌奖励附魔华彩",DelicateFrond="娇嫩蕨草 战斗开始时用药水填满空槽",ThrowingAxe="投斧 每场战斗第一张牌额外打出一次",IronClub="铁棒 每打出4张牌，抽1张牌",WarHammer="战锤 击败精英时随机升级4张牌",MusicBox="音乐盒 每回合首次攻击时获得该牌的虚无复制品",JeweledMask="宝石面具 开局将随机能力牌加入手牌，本场免费",ForgottenSoul="遗忘之魂 每消耗一张牌对随机敌人造成1点伤害",MightyWings="强悍翅膀 单次攻击伤害达到30时获得2力量",RoyalPoison="王室猛毒 每场战斗开始时失去4生命",BathTowel="浴巾 战斗开始时回复8点生命",BathRobes="浴袍 下次首领战开始时回满生命",BigMushroom="大蘑菇 最大生命增加20，战斗开始时少抽2张牌",FragrantMushroom="芳香蘑菇 失去15点生命，随机升级2张牌").items():
  name,desc=line.split(" ",1)
  relics[key]=[name,"Event" if key in "ForgottenSoul MightyWings RoyalPoison BathTowel BathRobes BigMushroom FragrantMushroom".split() else "Ancient",desc,key in "ThrowingAxe IronClub MusicBox JeweledMask ForgottenSoul MightyWings RoyalPoison BigMushroom".split(),False]
 for key,desc in dict(GlassEye='获得两组普通、两组罕见和一组稀有卡牌奖励。',AlchemicalCoffer='增加4个药水槽，获得4瓶随机药水。',SandCastle='随机升级6张牌。',PaelsBlood='每回合开始时额外抽1张牌。',PaelsFlesh='从第3回合起，回合开始时额外获得1能量。',PaelsTears='回合结束时若还有能量，下回合额外获得2能量。',VeryHotCocoa='每场战斗第1回合额外获得4能量。',YummyCookie='选择4张牌升级。',Storybook='将至亮之焰加入牌组。',LostWisp='每打出一张能力牌，对所有敌人造成8点伤害。',PollinousCore='每4回合额外抽2张牌。').items():
  event=key in ('LostWisp','PollinousCore')
  relics[key]=[hive['items'][key],'Event' if event else 'Ancient',desc,event or key in ('PaelsBlood','PaelsFlesh','PaelsTears','VeryHotCocoa'),False]
