import subprocess
def sim(keys,acts,mob='NibbitsNormal',role='Regent',rel='DivineRight'):
 data=mob+'|'+keys+','+','.join(['Defend'+role]*12)+'|80|80|'+rel+'|383CB54C2B6A2C6A|10|0|'+role+'\n'+acts+'\n'
 p=subprocess.run(['dotnet','CardCheck.exe','.'],input=data.encode(),capture_output=True,cwd='Lite',timeout=10)
 assert p.returncode==0,p.stdout.decode()[-600:]
 return [l[6:].split('|') for l in p.stdout.decode().splitlines() if l.startswith('FRAME ')]
f=sim('Orbit,Orbit,DefendRegent,DefendRegent','dev,energy,0,9\n0,0\n0,0\n0,0\n0,0')
assert f[-2][6]=='OrbitPower:3,OrbitPower:1' and f[-1][6]=='OrbitPower:0,OrbitPower:2' and f[-1][5]=='4'
f=sim("DefendIronclad","potion,Draft,DyingStar,0,0\n5,0",role="Ironclad",rel="BurningBlood")
assert f[-1][5]=='3' and f[-1][31]=='0' and f[-1][24].count('hit:')==2
f=sim('Regret@Steady,DefendRegent,DefendRegent,DefendRegent,DefendRegent,IAmInvincible','end\nend')
assert 'play:IAmInvincible' in f[1][24] and 'hit:0:0:5' in f[1][24] and 'hit:0:0:6' in f[2][24]
f=sim('DefendRegent,DefendRegent,DefendRegent,DefendRegent,DefendRegent,Alchemize','end\n0,0')
assert f[-1][36] and 'Alchemize' in f[-1][10]
print('Alchemize A10 turn 2',f[-1][36])
for deck in ['FanOfKnives,Shiv,KnifeTrap','Shiv,FanOfKnives,KnifeTrap']:
 f=sim(deck,'dev,energy,0,9\n0,0\n0,0\n0,0')
 assert f[-1][24].count("hit:")==2
print("PASS A10")