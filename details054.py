from pathlib import Path
from lang import lang
import re,json
text=lang('cards')
result={}
for line in Path('detaildata.txt').read_text(encoding="ascii").splitlines():
 fields=line.split('|')
 if fields[3]!='None':continue
 for offset in [8,11]:
  if len(fields)<=offset:continue
  cost,keywords,raw=fields[offset:offset+3]
  values=dict(x.split('=') for x in raw.split(';') if x)
  s=text.get(fields[2][5:]+'.description','')
  s=re.sub(r'\[.*?\]','',s)
  s=re.sub(r'\{InCombat:.*?\|\}', '',s,flags=re.S)
  s=s.replace('{TargetType:choose(AllEnemies):对所有敌人|}','')
  s=re.sub(r'\{IfUpgraded:show:([^{}]*)\}',lambda m:(m[1].split('|')+[''])[offset==8],s)
  s=s.replace('{HitCount:choose(2):两次|{HitCount:diff()}次}','两次' if values.get('HitCount')=='2' else '{HitCount:diff()}次')
  s=s.replace('{energyPrefix:energyIcons(1)}','点能量').replace('{Energy:energyIcons()}',values.get('Energy','')+'点能量')
  s=re.sub(r'\{(\w+):diff\(\)\}',lambda m:values[m[1]],s)
  labels={'Exhaust':'消耗','Innate':'固有','Unplayable':'不能打出','Eternal':'永恒','Ethereal':'虚无','Retain':'保留'}
  extra=[labels[k]+'。' for k in keywords.split(',') if k]
  key=fields[1]+('+' if offset==11 else '')
  result[key]='\n'.join([s.strip()]+extra).strip()
  assert result[key] and '{' not in result[key],(key,result[key])
Path('details054.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
print(len(result))
