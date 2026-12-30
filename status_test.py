import subprocess
def run(mob,deck,actions):
 cmd=mob+'|'+','.join(deck)+'|500|500\n'+actions+'\n'
 p=subprocess.run(['dotnet','CardCheck.exe','.'],cwd='Lite',input=cmd.encode(),capture_output=True,timeout=15)
 assert p.returncode==0,p.stdout[-500:]
 return [l[6:].split('|') for l in p.stdout.decode().splitlines() if l.startswith('FRAME ')]
a=run('CeremonialBeastBoss',['Bludgeon']*10,'0,0\nend\n'*5+'dev,add,Anger\n5,0\n0,0\nend')
for v in a[-5:]:print(v[0],v[5],v[6],v[15],v[16])
b=run('SlitheringStranglerNormal',['DefendIronclad']*10,'end\n0,0\nend\nend')
assert '-1!Constrict!0='+b[2][2]+'~2' in b[3][19]
assert '-1!Constrict!0='+str(int(b[3][2])-3)+'~0' in b[4][19]
with subprocess.Popen(["dotnet","CardCheck.exe","."],cwd="Lite",stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf8",errors="replace") as proc:
 def send(cmd):
  print(cmd,file=proc.stdin,flush=True)
  return next(l[6:].strip().split("|") for l in proc.stdout if l.startswith("FRAME "))
 send("SlitheringStranglerNormal|"+",".join(["Bludgeon"]*10)+"|500|500")
 applied=send("end")
 assert "ConstrictPower:3" in applied[6]
 target=next(i for i,f in enumerate(applied[14].split(",")) if f.startswith("SlitheringStrangler~"))
 send("dev,StrengthPower,0,80")
 killed=send("0,"+str(target))
 assert "Constrict" not in killed[6] and killed[1]=="play"
 assert "Constrict" not in send("end")[19]
 proc.stdin.close()
assert 'RingingPower' in a[-4][6] and a[-4][16].endswith('1') and a[-3][5]=='3' and '1' not in a[-3][16] and a[-2][7]==a[-3][7] and '1' in a[-1][16]
print('PASS Ringing, Constrict, block, death')
