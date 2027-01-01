from batch import *
Path('logs').mkdir(exist_ok=True)
keys=[r.split('|')[1] for r in open('data.txt') if r.startswith('DATA|') and '|None|' in r][:85]
def test(x):
 mob=x if x in monsters else 'NibbitsWeak'
 deck=[x if x not in monsters else 'Bludgeon']+['StrikeIronclad','DefendIronclad','Anger','StrikeIronclad']+['Bludgeon']*6
 if x in monsters:deck=['Bludgeon']*10
 cmd=mob+'|'+','.join(deck)+'|500|500\n'+('0,0,0\nend\n' if x.rstrip('+') in ('Brand','BurningPact') else '0,0\nend\n')*(17 if x in monsters else 2)
 try:
  p=subprocess.run(['dotnet','CardCheck.exe','.'],cwd='Lite',input=cmd.encode(),capture_output=True,timeout=14)
  s=(p.stdout+p.stderr).decode(errors='replace');Path('logs/run'+x+'.txt').write_text(s)
  assert p.returncode==0 and "FAIL" not in s and "Fatal" not in s,x
  if x not in monsters:
   result=[l.split('|')[15] for l in s.splitlines() if l.startswith('FRAME ')]
   assert result[1].startswith(x.rstrip('+').split('@')[0]+':'),(x,result)
  print(x,p.returncode,s.count('FRAME '),next((l[:130] for l in s.splitlines() if 'FAIL' in l or 'Fatal' in l),''),flush=True)
 except Exception as e:print(x,str(e),flush=True);raise
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(test,['CeremonialBeastBoss','SlitheringStranglerNormal']+keys+[k+'+' for k in keys]))
