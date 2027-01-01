import re,json
from pathlib import Path
from lang import lang
cards=lang('cards');relic=lang('relics')
rows=[];ups={};aim={};roles={};relics={};keys={};stars={}
def fmt(s,v,up=False):
 s=re.sub(r'\[/?\w+\]|\n','',s.split('{InCombat:')[0])
 s=re.sub(r'{IfUpgraded:show:([^}|]+)(?:\|([^}]*))?}',lambda m:m[1] if up else m[2] or '',s)
 s=s.replace('{energyPrefix:energyIcons(4)}','4点能量').replace('{energyPrefix:energyIcons(1)}','费').replace('{singleStarIcon}','★').replace('{HitCount:choose(2):两次|{HitCount:diff()}次}','{HitCount}次')
 s=re.sub(r'{(\w+)(?::(\w+)\(\))?}',lambda m:v.get(m[1],m[0])+{'starIcons':'★','energyIcons':'点能量'}.get(m[2],''),s)
 s=s.split("{IsTargeting:")[0].replace("{TargetType:choose(AllEnemies):对所有敌人|}","")
 s=re.sub(r"{FeralPower:choose.*?张}","第一张",s)
 for key in ["AimMultiplier","KiVersePower","SimpletonPower"]:
  if "{"+key+":choose" in s:
   s=s[:s.index("{"+key+":choose")]+v[key]+{"AimMultiplier":"倍","KiVersePower":"","SimpletonPower":"张"}[key]+s.split("{:diff()}")[-1].split("}",1)[-1]
 return s
p=lang('potions');bottles={}
for line in Path('full.txt').read_text(encoding='utf-8-sig').splitlines():
 if line.startswith('ROLE '):role=line.split()[1]
 if line.startswith('DATA '):
  k,id,rank,target,_,raw=line[5:].split('|');id=id[7:]
  v=dict(z.split('=') for z in raw.split(',') if z)
  bottles[k]=[p[id+'.title'],0,['Common','Uncommon','Rare'].index(rank),fmt(p[id+'.description'],v),target]
 if not line.startswith('DATA|'):continue
 a=line.split('|');k=a[1];id=a[2][5:];rank=a[5]
 if role=='Token' and k in 'Amnesia Disintegration MindRot Sloth WasteAway MinionDiveBomb MinionSacrifice MinionStrike SovereignBlade'.split():continue
 if a[3]=='MultiplayerOnly':continue
 typ={'Attack':'攻击','Skill':'技能','Power':'能力','Status':'状态'}[a[4]]
 kind= '衍生' if rank=='Token' else typ
 if role!="Token":keys[k]=role
 aim[k]=a[6]=='AnyEnemy'
 for off in range(8,len(a),5):
  sc,sx,cost,kw,raw=a[off:off+5]
  val=dict(z.split('=') for z in raw.split(';') if z)
  cost='X' if a[7]=='True' else '—' if int(cost)<0 or 'Unplayable' in kw else int(cost)
  if sx=='True' or int(sc)>=0:stars[k+('+' if off>8 else '')]='X' if sx=='True' else int(sc)
  desc=fmt('造成{Damage}点伤害。' if k=='SovereignBlade' else cards.get(id+'.description',''),val,off>8)
  for tag in kw.split(','):
   if tag:desc+={'Retain':'保留','Innate':'固有','Exhaust':'消耗','Ethereal':'虚无','Unplayable':'不能打出','Sly':'奇巧','Eternal':'永恒'}[tag]+'。'
  if '{' in desc:print(k,desc)
  if off==8:rows.append([kind,{'Uncommon':1,'Rare':2,'Ancient':2}.get(rank,0),cards[id+'.title'],cost,desc,k,typ if kind!=typ else '',{'Basic':'初始','Ancient':'远古','Token':'衍生'}.get(rank,'')])
  else:ups[k]=[cost,desc]
for line in Path('relicdata.txt').read_text(encoding='utf-8-sig').splitlines():
 if not re.search(r'\|(Fool|Defect|Necrobinder)RelicPool\|',line):continue
 k,id,rank,_,_,_,raw,*rest=line.split('|');id=id[6:]
 v=dict(z.split('=') for z in raw.split(';') if z)
 roles[k]=line.split('|')[3].replace('RelicPool','')
 relics[k]=[relic[id+'.title'],rank,fmt(relic[id+'.description'],v),True,True]
print(len(keys),len(rows),len(relics))
Path('roles099.json').write_text(json.dumps([rows,ups,aim,keys,roles,relics,stars,bottles],ensure_ascii=False),encoding='utf8')