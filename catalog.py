import re,json
from pathlib import Path
from lang import lang
d=lang('cards')
rows=[];up={};targets={};powers={}
for line in Path('data.txt').read_text().splitlines():
 if not line.startswith('DATA|'):continue
 a=line.split('|')
 _,k,id,mode,t,r,target,x=a[:8]
 if mode!='None':continue
 id=id[5:]
 def variant(i):
  cost,kw,vars=a[i:i+3]
  v=dict(e.split('=') for e in vars.split(';') if e)
  s=re.sub(r'\[.*?\]','',d.get(id+'.description',''))
  s=re.sub(r'\{InCombat:.*?\|\}', '',s,flags=re.S)
  s=re.sub(r'\{IfUpgraded:show:([^{}]*)\}',lambda m:(m[1].split('|')+[''])[i==8],s)
  s=re.sub(r'\{HitCount:choose\(2\):两次\|\{HitCount:diff\(\)\}次\}','{HitCount:diff()}次',s)
  s=s.replace('{energyPrefix:energyIcons(1)}',' 点能量').replace('{Energy:energyIcons()}',v.get('Energy','')+' 点能量')
  s=re.sub(r'\{(\w+):diff\(\)\}',lambda m:v.get(m[1],m[0]),s)
  s=re.sub(r'(\d)点(伤害|格挡)',r'\1 点\2',s).replace('\n','')
  for w,cn in dict(Exhaust="消耗",Innate="固有",Unplayable="不能打出",Retain="保留",Ethereal="虚无").items():
   if w in kw:s+=cn+"。"
  if '{' in s:print(k,s)
  return ['—' if 'Unplayable' in kw else 'X' if x=='True' else int(cost),s]
 cat=dict(Attack='攻击',Skill='技能',Power='能力',Curse='诅咒',Quest='任务')[t]
 kind='无色' if k=='Finesse' else dict(Event='事件',Token='衍生').get(r,cat)
 tier=dict(Common=0,Uncommon=1,Rare=2,Basic=0,Ancient=2).get(r)
 rows.append([kind,tier,d[id+'.title'],*variant(8),k,cat if cat!=kind else '',dict(Basic='初始',Ancient='远古').get(r,'')])
 if len(a)>=14:up[k]=variant(11)
 targets[k]=target=='AnyEnemy'
for k,v in lang('powers').items():
 if k.endswith('_POWER.title'):powers[k.split('.')[0].title().replace('_','')]=[v,'当前战斗中的状态。']
Path('catalog.json').write_text(json.dumps([rows,up,targets,powers],ensure_ascii=False),encoding='utf8')
print(len(rows),len(up),len(powers))

