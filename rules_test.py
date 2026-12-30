from batch import *
def frames(text):
 return [l[6:].split('|') for l in text.splitlines() if l.startswith('FRAME ')]
def play(deck,actions):
 cmd='NibbitsWeak|'+','.join(deck)+'|80|80\n'+'\n'.join(actions)+'\n'
 p=subprocess.run(['dotnet','CardCheck.exe','.'],cwd='Lite',capture_output=True,input=cmd.encode(),timeout=20,check=True)
 return frames(p.stdout.decode())
for k in cards:
 fs=frames(Path('logs/'+k+'.log').read_text())
 a,b=fs[:2]
 assert len(fs)==8
 if k in ['SpoilsMap','Wound','Injury']:assert a==b and b[16].startswith('0')
 else:assert b[15].startswith(k+':')
 if k in ['Anger','Feed','Bludgeon','Clash','FlashOfSteel','Shiv','Bash']:
  assert int(b[15].split(':')[1])==dict(Anger=6,Feed=10,Bludgeon=32,Clash=14,FlashOfSteel=5,Shiv=4,Bash=8)[k]
 if k in ['MasterOfStrategy','BattleTrance']:assert len(b[7].split(','))==7
 if k in ['MasterOfStrategy','Feed','Shiv','Impervious']:assert k in b[10]
 if k=='Impervious':assert b[4]=='30'
 if k=='Anger':assert b[9]=='Anger,Anger'
 if k=='ShrugItOff':assert b[4]=='8' and len(b[7].split(','))==5
 if k=='FlashOfSteel':assert len(b[7].split(','))==5
 if k=='Inflame':assert 'StrengthPower:2' in b[6]
 if k=='BattleTrance':assert 'NoDrawPower' in b[6]
 if k=='DemonForm':assert 'StrengthPower:3' in fs[2][6]
 print('PASS',k)
for k in monsters:
 assert frames(Path('logs/hit'+k+'.txt').read_text())[-1][1]=='win'
print('PASS 22 encounters')
a=play(['Barricade']+['StrikeIronclad']*4+['Impervious'],['0,0','end','0,0','end'])
assert a[-1][4]=='24'
a=play(['Bludgeon','DefendIronclad','Anger','DefendIronclad','DefendIronclad','Feed'],['0,0','1,0','end','0,0'])
assert a[-1][1]=='win' and a[-1][3]=='83'
a=play(['Clash','DefendIronclad','StrikeIronclad','StrikeIronclad','StrikeIronclad'],['0,0','1,0','0,0'])
assert a[0]==a[1] and a[3][15]=='Clash:14'
a=play(['BattleTrance','MasterOfStrategy']+['StrikeIronclad']*10,['0,0','0,0'])
assert len(a[-1][7].split(','))==6
print('PASS block carry, lethal Feed, conditional Clash, no draw')

