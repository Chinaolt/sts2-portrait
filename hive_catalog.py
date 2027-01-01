from pathlib import Path
from lang import lang
import json
tables={}
for line in Path('hiveModels.txt').read_text(encoding="utf-8-sig").splitlines():
 if not line.startswith('All'):continue
 group,key,entry,*_=line.split('|')
 if key.startswith('DecimillipedeSegment'):entry='MONSTER.DECIMILLIPEDE_SEGMENT'
 db='ancients' if group=='AllAncients' else entry.split('.')[0].lower()+'s'
 if db not in tables:tables[db]=lang(db)
 tables.setdefault('out',{}).setdefault(group[3:],{})[key]=tables[db][entry.split('.')[1]+('.name' if db=='monsters' else '.title')]
out=tables['out']
out["Monsters"]["MysteriousKnight"]=tables["monsters"]["MYSTERIOUS_KNIGHT.name"]
out["items"]={}
r=lang("relics")
for line in Path("hiveItems.txt").read_text(encoding="utf-8-sig").splitlines():
 if not line.startswith("RELIC|"):continue
 _,k,index,v=line.split('|')
 out["items"][k]=r[index.split('.')[1]+'.title']
Path("hive.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf8")
