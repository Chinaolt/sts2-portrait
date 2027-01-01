import json
from pathlib import Path
hive=json.loads(Path('hive.json').read_text(encoding='utf8'))
def extend(rows,ups,aims):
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
def relics_into(relics):
 for key,desc in dict(GlassEye='获得两组普通、两组罕见和一组稀有卡牌奖励。',AlchemicalCoffer='增加4个药水槽，获得4瓶随机药水。',SandCastle='随机升级6张牌。',PaelsBlood='每回合开始时额外抽1张牌。',PaelsFlesh='从第3回合起，回合开始时额外获得1能量。',PaelsTears='回合结束时若还有能量，下回合额外获得2能量。',VeryHotCocoa='每场战斗第1回合额外获得4能量。',YummyCookie='选择4张牌升级。',Storybook='将至亮之焰加入牌组。',LostWisp='每打出一张能力牌，对所有敌人造成8点伤害。',PollinousCore='每4回合额外抽2张牌。').items():
  event=key in ('LostWisp','PollinousCore')
  relics[key]=[hive['items'][key],'Event' if event else 'Ancient',desc,event or key in ('PaelsBlood','PaelsFlesh','PaelsTears','VeryHotCocoa'),False]
