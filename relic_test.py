import json,subprocess,concurrent.futures
from pathlib import Path
data=json.loads(Path('content053.json').read_text(encoding='utf8'))[0]
track='HappyFlower PenNib Nunchaku TuningFork JossPaper Pendulum'.split()
def check(k):
 deck=['StrikeIronclad+','DefendIronclad+','Anger','Bash','Inflame','ShrugItOff']*3
 cmd='ByrdonisElite|'+','.join(deck)+'|300|500|'+k+(':0' if k in track else '')+'\n'+('0,0\n1,0\nend\n'*4)
 p=subprocess.run(['dotnet','CardCheck.exe','.'],cwd='Lite',input=cmd.encode(),capture_output=True,timeout=20)
 s=p.stdout.decode(errors='replace')
 Path('logs/rel'+k+'.txt').write_text(s,encoding='utf8')
 if p.returncode or 'FAIL' in s or 'FRAME ' not in s:print('ERROR',k,s[-420:],flush=True);return False
 return True
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5) as pool:
  results=list(pool.map(check,[k for k,v in data.items() if v[3]]))
 print('PASS',sum(results),'/',len(results));assert all(results)
