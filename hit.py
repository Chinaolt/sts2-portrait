from batch import *
def test(mob):
 req=mob+'|'+','.join(['Bludgeon']*10)+'|1000|1000\n'+'0,0\nend\n'*32
 p=subprocess.run(['dotnet','CardCheck.exe','.'],cwd='Lite',input=req.encode(),capture_output=True,timeout=30)
 s=(p.stdout+p.stderr).decode(errors='replace');Path('logs/hit'+mob+'.txt').write_text(s)
 print(mob,p.returncode,'win' if '|win|' in s else 'failed',next((l[:100] for l in s.splitlines() if 'FAIL' in l or 'Fatal' in l),''),flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(test,monsters))
