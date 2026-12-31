from pathlib import Path
import json
def read(f):return Path(f).read_text(encoding='utf-8-sig')
s=read('base.html')
def splice(a,b,t):
 global s
 s=s[:s.index(a)]+t+s[s.index(b,s.index(a)):]
s=s.replace('<title>', '<link rel="icon" href="data:,"><title>')
s=s.replace('双尾鼠 · 竖屏战斗试验','竖屏版 · A0 · v1.0.4').replace('</style>',read('forest.css')+read('controls.css')+read('fx.css')+read('viewer.css')+read('changes.css')+read('combat.css')+read('actions.css')+read('quick.css')+read('lobby.css')+read('art100.css')+'</style>')
splice('<header>','<button id="status"',read('world.html'))
s=s.replace('</footer></main>','</footer></section></main>\n<dialog id="choice"><h3 id="title"></h3><p id="body"></p><div id="options"></div></dialog>').replace('返回战斗','返回')
s=s.replace('["普通","稀有","罕见"]','["普通","罕见","稀有"]')
values=json.loads(s.split('const samples=')[1].split(';')[0])
for v in values:
 if v[1]:v[1]=3-v[1]
rows,ups,aims,powers=json.loads(read('catalog.json'))
rows.append(["事件",None,"异鸟猛击",0,"在你的下个回合开始时，对所有敌人造成30点伤害。","GodByrd","技能",""])
ups["GodByrd"]=[0,rows[-1][4].replace("30","40")]
aims["GodByrd"]=False
rows.append(["诅咒",None,"进阶之灾","—","不能打出。虚无。永恒。","AscendersBane","诅咒"])
rows.extend([["任务",None,"探寻","—","进入 4 个问号房间后变化为富足。不能打出。","Dowsing"],["诅咒",None,"贪婪","—","不能打出。永恒。","Greed"],["攻击",2,"涅奥之怒",1,"造成 10 点伤害。从弃牌堆中取回至多 2 张牌。消耗。","NeowsFury","","远古"],["技能",2,"富足",1,"从三张已升级能力牌中获得一张，本回合免费。消耗。","Abundance","","远古"]])
ups.update(NeowsFury=[1,"造成 14 点伤害。从弃牌堆中取回至多 3 张牌。消耗。"],Abundance=[0,rows[-1][4]])
aims.update(NeowsFury=True,Abundance=False)
from hive_data import extend,hive,relics_into
extend(rows,ups,aims)
hunterRows,hunterUp,hunterAims,hunterKeys,relicRoles,newRelics=json.loads(read("silent096.json"))
regRows,regUp,regAim,regentKeys,regRoles,regRelics,starCosts=json.loads(read("regent097.json"))
moreRows,moreUp,moreAim,moreKeys,moreRoles,moreRelics,moreStars,morePots=json.loads(read("roles099.json"))
regRows.extend(moreRows);regUp.update(moreUp);regAim.update(moreAim);regRoles.update(moreRoles);regRelics.update(moreRelics);starCosts.update(moreStars)
existing={v[5] for v in values+rows+hunterRows}
for v in regRows:
 if v[5] in existing:continue
 existing.add(v[5])
 rows.append(v);aims[v[5]]=regAim[v[5]]
 if v[5] in regUp:ups[v[5]]=regUp[v[5]]
relicRoles.update(regRoles);newRelics.update(regRelics)
rows.extend(hunterRows);ups.update(hunterUp);aims.update(hunterAims)
values=[v for v in values if v[5] not in aims]+rows
s=s.replace("图鉴 · 16","图鉴 · "+str(len(values))).replace("if(i===6)","if(false)")
s=s.replace('const level=tiers[tier]||kind;', 'const level=data[7]||tiers[tier]||kind;').replace('kind,tiers[tier],','kind,data[7]||tiers[tier],')
values.sort(key=lambda x:(['攻击','技能','能力','事件','任务','无色','状态','衍生','诅咒'].index(x[0]),x[1] or 0))
splice('const samples=','function frame(', 'const samples='+json.dumps(values,ensure_ascii=False,indent=1)+';\n')
splice('if([0,3','const b=document.createElement("button");frame',"""if(samples[i-1]?.[0]!==data[0]){
 const h=document.createElement("h4");h.textContent=data[0]+" · "+samples.filter(x=>x[0]===data[0]).length;el("samples").append(h)}
 """)
def js(o):return json.dumps(o,ensure_ascii=False)
config='const [upgrades,aims,translated]='+js([ups,aims,powers])+';'
relics,powerText=json.loads(read('content053.json'))
import csv
powerText={}
for key,name,desc,*_ in list(csv.reader(read('状态文案.csv').splitlines(keepends=True)))[1:]:
 if not key or key in powerText or not name or not desc:raise ValueError(key)
 powerText[key]=[name,desc]
if not set(powers)<=powerText.keys():raise ValueError('状态ID缺失')
relics_into(relics)
relics.update(newRelics)
relics.update({'SwordOfStone': ['石中剑', 'Event', '击败5组精英后变为玉之剑。', False, False], 'SwordOfJade': ['玉之剑', 'Event', '战斗开始获得3点力量。', True, False], 'HistoryCourse': ['历史课', 'Event', '回合开始打出上回合最后一张攻击牌的复制品。', True, False], 'ArchaicTooth': ['古老牙齿', 'Ancient', '变化你的职业特有初始牌。', False, False], 'TouchOfOrobas': ['欧罗巴斯之触', 'Ancient', '将初始遗物替换为强化版本。', False, False], 'WhisperingEarring': ['执迷耳环', 'Ancient', '每回合额外获得1点能量。瓦库接管第一回合。', True, False], 'BlackBlood': ['黑暗之血', 'Starter', '战斗胜利后回复12点生命。', False, False], 'RingOfTheDrake': ['长蛇戒指', 'Starter', '前3回合每回合多抽2张牌。', True, False], 'DivineDestiny': ['天命所归', 'Starter', '战斗开始获得7颗星星。', True, False], 'PhylacteryUnbound': ['无界命匣', 'Starter', '战斗开始召唤5，每回合召唤2。', True, False], 'InfusedCore': ['注能核心', 'Starter', '战斗开始生成3个闪电，充能球伤害增加1。', True, False], 'Storyteller': ['说书人', 'Starter', '开局获得12点瞄准，每回合结束增加3点。', True, False]})
s=s.replace('const samples=', 'const artwork=new Set('+js(sorted(f.stem[4:] for f in Path("Lite").glob("art-*.webp")))+');\n'+read('art100.js')+'\nconst soundIndex='+read('sfx103.json')+';\n'+read('sfx103.js')+'\nconst [hunterKeys,relicRoles,regentKeys,starCosts,moreKeys,morePots]='+js([hunterKeys,relicRoles,regentKeys,starCosts,moreKeys,morePots])+';const samples=') 
config+='const underdocks='+read('underdocks.json')+';'
config+='const glory='+read('glory.json')+';'
config+='const hive='+js(hive)+';'
config+='const [relicData,powerText]='+js([relics,powerText]).replace("</","<\\/")+';'
config+='const [potionPool,levels]='+read('rules095.json')+';'
config+='const hoverTerms='+read('terms094.json')+';'
config+='const detailText='+read('details054.json')+';'
server=read('server.py')
server=server[:server.index('cards=')]+'cards='+repr([v[5] for v in values]+['Dazed','Infection','Slimed','Toxic','FranticEscape'])+'\nupgrades='+repr(list(ups)+['Clash','FlashOfSteel','MasterOfStrategy','Shiv'])+'\ncombat_relics='+repr([k for k,v in relics.items() if v[3]]+['Byrdpip','Byrdine'])+'\n'+server[server.index('def valid_relics'):]
for f in ['server.py','Lite/server.py']:Path(f).write_text(server,encoding='utf8')
s=s.replace('原版 v0.115.0 · 未升级。点牌查看效果和模型名。','v0.115.0　普通 · 灰　罕见 · 蓝　稀有 · 金')
splice(' const names={FrailPower',' const effects=raw','')
s=s.replace('const [key,n]=v.split(":"),[title,desc]=names[key]','const [key,n]=v.split(":"),[title,desc]=powerInfo(key,n,name)')
s=s.replace('el("status").onclick=','el("status").onclick=')
s=s.replace('<script>',read('controls.html')+'<script>')
s=s[:s.index('let busy=false')]+config+read('pools.js')+'\n'+read('chapterView.js')+'\n'+read('hive.js')+'\n'+read('harbor.js')+'\n'+read('controls.js')+'\n'+read('relics.js')+'\n'+read('viewer.js')+'\n'+read('motion.js')+'\n'+read('changes.js')+read('rhythm.js')+'\n'+read('actions.js')+'\n'+read('timeline.js')+'\n'+read('feedback.js')+'\n'+read('events.js')+read('combat.js')+'\n'+read('fast.js')+'\n'+read('loot.js')+'\n'+read('stage.js')+'\n'+read('lobby.js')+'\n'+read('resume.js')+'\n'+read('game.js')+'\n</script></html>'
for f in ['portrait.html','Lite/portrait.html']:Path(f).write_text(s,encoding='utf8')

