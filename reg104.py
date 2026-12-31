import subprocess
def sim(keys,acts,mob='NibbitsNormal',role='Regent',rel='DivineRight',seed='383CB54C2B6A2C6A'):
 data=mob+'|'+keys+','+','.join(['Defend'+role]*12)+'|80|80|'+rel+'|'+seed+'|10|0|'+role+'\n'+acts+'\n'
 p=subprocess.run(['dotnet','CardCheck.exe','.'],input=data.encode(),capture_output=True,cwd='Lite',timeout=10)
 assert p.returncode==0,p.stdout.decode()[-600:]
 return [l[6:].split('|') for l in p.stdout.decode().splitlines() if l.startswith('FRAME ')]

for key,role in [('Tyranny','Regent'),('ToolsOfTheTrade','Silent'),('PhotonCut','Ironclad')]:
 f=sim(key,'0,0\n'+('' if key=='PhotonCut' else 'end\n')+'pick,0',role=role,rel='')
 p=f[-2]
 assert p[:2]==['PICK',key] and p[3]==p[12] and len(p[3].split(','))==(5 if key=='PhotonCut' else 6)
 assert 'draw:' in p[29] and len(f[-1][7].split(','))==len(p[3].split(','))-1
x=sim("Spinner+","0,0\nend",rel="")[-1]
assert 'GlassOrb' in x[33] and x[24].split('next/')[-1].count("hit:")==2
x=sim("Offering@SoulsPower","0,0")[-1]
assert x[9]=='Offering@SoulsPower' and not x[10]
x=sim("DefendRegent,StrikeRegent","dev,ThornsPower,1,4\n0,0\n0,0")[-1]
assert (x[2],x[4])==('80','1')
x=sim("DefendRegent","dev,ThornsPower,0,4\ndev,BarricadePower,1,1\ndev,block,1,9\nend")[-1]
assert 'hit:1:4:0' in x[24] and x[14].startswith("Nibbit~45~45~11")
x=sim("StrikeRegent","0,0\nend",rel="HistoryCourse")[-1]
assert 'play:StrikeRegent:' in x[24]
f=sim(','.join(['DefendRegent']*5+['PhotonCut','StrikeRegent']),'end\nend\nend\nend\nend','ThievingHopperWeak')
assert f[1][38]=='5' and f[5][39]=='1'
for role in ['Ironclad','Regent']:
 def draw(seed):return tuple(sim('Jackpot','0,0',role=role,rel='',seed=f'{seed:016X}')[-1][7].split(',')[4:])
 rolls=[draw(123455789+i) for i in range(5)]
 assert len(set(rolls))>1 and all(len(r)==3 for r in rolls) and draw(123455789)==rolls[0]
 print(role,rolls)
print('PASS 104')
