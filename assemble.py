from pathlib import Path
import json
def read(f):return Path(f).read_text(encoding='utf-8-sig')
s=read('base.html')
def splice(a,b,t):
 global s
 s=s[:s.index(a)]+t+s[s.index(b,s.index(a)):]
s=s.replace('<title>', '<link rel="icon" href="data:,"><title>')
s=s.replace('双尾鼠 · 竖屏战斗试验','密林 · A0 · 竖屏').replace('</style>',read('forest.css')+'</style>')
splice('<header>','<button id="status"',read('world.html'))
s=s.replace('</footer></main>','</footer></section></main>\n<dialog id="choice"><h3 id="title"></h3><p id="body"></p><div id="options"></div></dialog>').replace('返回战斗','返回')
s=s.replace('["普通","稀有","罕见"]','["普通","罕见","稀有"]')
values=json.loads(s.split('const samples=')[1].split(';')[0])
for v in values:
 if v[1]:v[1]=3-v[1]
values.sort(key=lambda x:(['攻击','技能','能力','事件','任务','无色','状态','衍生','诅咒'].index(x[0]),x[1] or 0))
splice('const samples=','function frame(', 'const samples='+json.dumps(values,ensure_ascii=False,indent=1)+';\n')
s=s.replace('[0,3,6,9,11,13]','[0,3,6,9,10,11,13]').replace('9:"事件与任务"','9:"事件 · 问号房获得",10:"任务 · 满足条件时触发"')
s=s.replace('const gap=document.createElement("div");','const gap=document.createElement("div");')
s=s.replace('原版 v0.115.0 · 未升级。点牌查看效果和模型名。','v0.115.0　普通 · 灰　罕见 · 蓝　稀有 · 金')
s=s.replace('const names={FrailPower','const names={...powerLabels,FrailPower')
s=s[:s.index('let busy=false')]+read('pools.js')+'\n'+read('game.js')+'\n</script></html>'
for f in ['portrait.html','Lite/portrait.html']:Path(f).write_text(s,encoding='utf8')

