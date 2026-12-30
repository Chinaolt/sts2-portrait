import json,re
from pathlib import Path
from lang import lang
r=lang("relics");p=lang("powers")
neow="NeowsTorment NeowsSacrifice CursedPearl DowsingRod ArcaneScroll BoomingConch FishingRod GoldenPearl LeadPaperweight LostCoffer NewLeaf PhialHolster PreciseScissors WingedBoots LavaRock NeowsTalisman NutritiousOyster Pomander SmallCapsule StoneHumidifier HeftyTablet LargeCapsule LeafyPoultice PrecariousShears NeowsBones SilkenTress SilverCrucible".split()
skip="JuzuBracelet".split()
js="PetrifiedToad GamblingChip TinyMailbox AmethystAubergine BookOfFiveRings BowlerHat BurningBlood Cauldron DingyRug DollysMirror DragonFruit EternalFeather FrozenEgg Girya GnarledHammer Kifuda LavaLamp LeesWaffle LuckyFysh Mango MealTicket MembershipCard MiniatureTent MoltenEgg OldCoin Orrery Pantograph Pear Planisphere PotionBelt PrayerWheel PunchDagger RegalPillow RoyalStamp Shovel Strawberry TheCourier Toolbox ToxicEgg VenerableTeaSet WarPaint Whetstone WhiteBeastStatue WhiteStar WingCharm BeltBuckle ReptileTrinket MeatOnTheBone".split()
def clean(t):return re.sub(r'\[.*?\]','',t).replace('\n','')
defs={};powers={}
for l in Path('relicdata.txt').read_text(encoding='utf-8-sig').splitlines():
 a=l.split('|')
 if len(a)!=8:continue
 k,id,rank,pool,_,sale,vals,h=a
 if k in skip:continue
 if k in neow:rank="Neow"
 elif pool not in ["SharedRelicPool","IroncladRelicPool"] or rank not in ["Common","Uncommon","Rare","Starter","Shop"]:continue
 v=dict(x.split('=') for x in vals.split(';') if x)
 key=id[6:]
 desc=clean(r[key+'.description'])
 desc=re.sub(r'\{(\w+):energyIcons\(\)\}',lambda m:v.get(m[1],m[1])+'点能量',desc)
 desc=re.sub(r'\{\w+:plural:([^|]+)\|[^}]*\}',r'\1',desc)
 desc=desc.replace('{GoldIncrease:percentMore()}','25').replace('{Enchantment}','王室认证')
 desc=re.sub(r'\{(\w+)(:diff\(\))?\}',lambda m:v.get(m[1],m[0]),desc)
 defs[k]=[r[key+'.title'],rank,desc, k=='BoomingConch' or rank!='Neow' and k not in js,sale=='True']
 if '{' in desc or not desc:print(k,desc)
for key,name in p.items():
 if not key.endswith('_POWER.title'):continue
 id=key[:-6];k=id.title().replace('_','')
 for suffix in ['.smartDescription','.description']:
  t=clean(p.get(id+suffix,'')).replace('{Amount}','#').replace('{OwnerName}','该生物').replace('{Amount:energyIcons()}','# 点能量').replace('{energyPrefix:energyIcons(1)}',' 点能量').replace('{Decrement}','1').replace('{SelfDamage}','1')
  if t and '{' not in t:powers[k]=[name,t];break
Path('content053.json').write_text(json.dumps([defs,powers],ensure_ascii=False),encoding='utf8')
from collections import Counter
print(Counter(x[1] for x in defs.values()))
print(' '.join(k for k,v in defs.items() if v[3]))
