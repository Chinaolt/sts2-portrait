from pathlib import Path
import json
def read(f):return Path(f).read_text(encoding='utf-8-sig')
s=read('base.html')
def splice(a,b,t):
 global s
 s=s[:s.index(a)]+t+s[s.index(b,s.index(a)):]
s=s.replace('<title>', '<link rel="icon" href="data:,"><title>')
s=s.replace('双尾鼠 · 竖屏战斗试验','密林 · A0 · 竖屏').replace('</style>',read('forest.css')+read('controls.css')+'</style>')
splice('<header>','<button id="status"',read('world.html'))
s=s.replace('</footer></main>','</footer></section></main>\n<dialog id="choice"><h3 id="title"></h3><p id="body"></p><div id="options"></div></dialog>').replace('返回战斗','返回')
s=s.replace('["普通","稀有","罕见"]','["普通","罕见","稀有"]')
values=json.loads(s.split('const samples=')[1].split(';')[0])
for v in values:
 if v[1]:v[1]=3-v[1]
rows,ups,aims,powers=json.loads(read('catalog.json'))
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
server=read('server.py')
server=server[:server.index('cards=')]+'cards='+repr([v[5] for v in values]+['Dazed','Infection','Slimed'])+'\nupgrades='+repr(list(ups)+['Clash','FlashOfSteel','MasterOfStrategy','Shiv'])+'\n'+server[server.index('def legal'):]
for f in ['server.py','Lite/server.py']:Path(f).write_text(server,encoding='utf8')
s=s.replace('原版 v0.115.0 · 未升级。点牌查看效果和模型名。','v0.115.0　普通 · 灰　罕见 · 蓝　稀有 · 金')
s=s.replace('const names={FrailPower','const names={...powerLabels,FrailPower')
s=s.replace('<script>',read('controls.html')+'<script>')
s=s[:s.index('let busy=false')]+config+read('pools.js')+'\n'+read('controls.js')+'\n'+read('events.js')+read('game.js')+'\n</script></html>'
for f in ['portrait.html','Lite/portrait.html']:Path(f).write_text(s,encoding='utf8')

