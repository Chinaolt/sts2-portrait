import subprocess
def sim(deck,cmd,mob='NibbitsWeak',hp=80):
 data=mob+'|'+','.join(deck+['DefendIronclad']*7)+'|'+str(hp)+'|80\n'+cmd+'\n'
 p=subprocess.run(['dotnet','CardCheck.exe','.'],input=data.encode(),cwd='Lite',capture_output=True,timeout=15)
 assert p.returncode==0,p.stdout[-500:]
 return [x[6:].split('|') for x in p.stdout.decode().splitlines() if x.startswith('FRAME ')]
for key in ['Stampede','Stampede+']:
 f=sim([key,'TwinStrike'],'0,0\nend')
 assert 'play:TwinStrike' in f[-1][24] and f[-1][24].split('enemy')[0].count('hit:')==2
 assert int(f[0][14].split('~')[1])-int(f[-1][14].split('~')[1])==10
 f=sim([key,'Bludgeon'],'dev,hp,1,1\n0,0\nend')
 assert f[-1][1]=='win' and 'play:Bludgeon' in f[-1][24] and 'actor:' not in f[-1][24]
 f=sim([key],'0,0\nend')
 assert 'play:' not in f[-1][24]
print('PASS Stampede, upgraded, lethal, no attack')
for key,count in [('TwinStrike',2),('Thrash',2),('Whirlwind',6)]:
 f=sim([key,'Anger'],'0,0','NibbitsNormal')
 assert f[-1][24].count('hit:')==count,(key,f[-1])
 if key=='Thrash':assert f[-1][10]=='Anger' and 'burn:Anger' in f[-1][24]
print('PASS per-hit history and Thrash')
f=sim(['BurningPact','StrikeIronclad','StrikeIronclad'],'0,0,1')
assert 'burn:StrikeIronclad:'+f[0][26].split(',')[2] in f[-1][24] and f[-1][24].count('draw:')==2
assert f[-1][10]=='StrikeIronclad'
f=sim(['BattleTrance'],'0,0')
assert f[-1][24].count('draw:')==3
f=sim(['TwinStrike'],'end',hp=1)
assert f[-1][1]=='loss' and 'hit:0:' in f[-1][24]
print('PASS duplicate selection, draw and lethal enemy action')
