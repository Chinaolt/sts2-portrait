from pathlib import Path
import subprocess
keys=[s.split('|')[1] for s in Path("hiveModels.txt").read_text(encoding="utf-8-sig").splitlines() if "Encounters|" in s]
assert len(keys)==20
bad=[]
for mob in keys+['MysteriousKnightEventEncounter']:
 data=mob+'|'+','.join(['StrikeIronclad']*5+['DefendIronclad']*5)+'|500|500||CDEF1122\n0,0\n'+'end\n'*6+'dev,win,all\n'
 try:
  p=subprocess.run(['dotnet','CardCheck.exe','.'],input=data.encode(),cwd='Lite',capture_output=True,timeout=12)
  r=p.stdout.decode(errors="replace")
  Path("hive-"+mob+".log").write_text(r,encoding="utf8")
  f=[x[6:].split('|') for x in r.splitlines() if x.startswith("FRAME ")]
  assert p.returncode==0 and len(f)>=2 and f[-1][1] in ('loss','win'),r[-480:]
  print(mob,len(f),f[-1][1] if f else "-",p.returncode,[s[:120] for s in r.splitlines() if 'FAIL' in s][:1],flush=True)
 except Exception as e:print(mob,e);bad.append(mob)
assert not bad,bad

