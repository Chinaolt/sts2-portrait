import sys
import ast
mobs=ast.literal_eval(next(x for x in open("server.py",encoding="utf8") if x.startswith("encounters=")).split("=",1)[1])
base=open("apk_test.py",encoding="utf8").read().split(" src=Path")[0]
if 'final' not in sys.argv:base=base.replace('0.7.5','0.7.3')
if 'diag' in sys.argv:base=base.replace("body=archive.read('assets/'+name)","body=Path('Mobile/diag.dll').read_bytes() if name=='GodotSharp.dll' else archive.read('assets/'+name)")
if 'local' in sys.argv:base=base.replace("archive.read('assets/'+name)","Path('Mobile/assets',name).read_bytes()")
exec(base+"""
 page.goto('https://portrait.invalid/index.html')
 def send(data):
  return page.evaluate('x=>post(x).then(s=>s.split("|")).catch(e=>[String(e)])',data)
 def test(mob,key,cmds):
  for cmd in [mob+'|'+key+',StrikeIronclad,DefendIronclad,Bash,Anger,Anger,DefendIronclad,StrikeIronclad|500|500|']+cmds:
   r=send(cmd)
   if len(r)<22:
    print('FAIL',mob,key,cmd,r[0][:1150],flush=True);return False
   if r[1]!='play':print('unexpected',mob,r[:2]);return False
   if key.startswith('Inflame') and cmd=='0,0':assert ('StrengthPower:'+('3' if '+' in key else '2')) in r[6]
   if mob=='BygoneEffigyElite' and r[0]=='3':assert 'StrengthPower:10' in r[14]
  print('PASS',mob,key,r[0],flush=True)
  return True
 ok=True
 if 'sweep' in sys.argv:
  for mob in mobs[int(sys.argv[-1])::2]:
   ok=test(mob,'Inflame',['0,0','0,0']+['end']*6) and ok
 for n in range(0 if 'sweep' in sys.argv else 3):
  for key in ['Inflame','FeelNoPain','DemonForm','Inflame+'][:(4 if 'final' in sys.argv else 1)]:
   ok=test('NibbitsWeak',key,['0,0','end']) and ok
  ok=test('BygoneEffigyElite','Anger',['end']*5) and ok
 browser.close()
 assert ok
""")
