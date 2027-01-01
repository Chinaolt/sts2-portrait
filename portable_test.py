import os,subprocess,zipfile,hashlib,tempfile,urllib.request,urllib.parse
from pathlib import Path
p=Path("versions/Portrait-v0.9.3-Windows-x64.zip")
assert hashlib.sha256(p.read_bytes()).hexdigest()==p.with_suffix(".sha256").read_text().split()[0]
with tempfile.TemporaryDirectory(prefix="中文 空格 ",dir=".") as tmp:
 where=Path(tmp).resolve()
 with zipfile.ZipFile(p) as z:z.extractall(where)
 env=dict(os.environ,PATH=os.environ['SystemRoot']+'\\System32',PORTRAIT_SMOKE_TEST='1')
 import ctypes
 kernel=ctypes.WinDLL('kernel32',use_last_error=True)
 handle=ctypes.c_void_p
 kernel.CreateJobObjectW.restype=handle
 job=handle(kernel.CreateJobObjectW(None,None))
 proc=subprocess.Popen([env['COMSPEC'],'/d','/c','开始游戏.cmd'],cwd=where,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,env=env)
 tracked=kernel.AssignProcessToJobObject(job,handle(int(proc._handle)))
 try:
  for raw in proc.stdout:
   if raw.startswith(b'http://127.0.0.1:'):
    url=raw.strip().decode('ascii')
    break
   print(raw.decode(errors="replace").strip())
  else:raise RuntimeError('No game URL')
  origin=url.rsplit('/',1)[0]
  client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
  def request(body=None):
   req=urllib.request.Request(url,None if body is None else body.encode(),headers={'Origin':origin})
   with client.open(req,timeout=20) as resp:return resp.read()
  with zipfile.ZipFile('versions/portrait-v0.9.3.zip') as src:assert request()==src.read('Lite/portrait.html')
  assert b'Ancient' in request('map')
  start=request('NibbitsWeak|TwinStrike,Anger,Bash,DefendIronclad,StrikeIronclad,Anger|80|80|').decode().split('|')
  assert start[1]=='play'
  hit=request('0,0').decode().split('|')
  assert hit[24].count('hit:')==2
  assert request('end').startswith(b'2|play')
  assert b'3_16|Boss' in request('underdocks')
  sea=request('SeapunkWeak|StrikeIronclad@Spiral,DefendIronclad@Steady,Anger,Bash,DingyDagger,Writhe,FeedingFrenzy|80|80|Wuppy:60|ABCD1234').decode().split('|')
  assert 'Seapunk' in sea[14] and 'Wuppy:60' in sea[21]
  assert request('end').startswith(b'2|play')
  assert request('potion,GlowwaterPotion,10,0,0').startswith(b'2|play')
  print('PASS underdocks, Wuppy and glowwater')
  assert b'3_14|Boss' in request('glory')
  assert b'3_15|Boss' in request('hive')
  fight=request('KaiserCrabBoss|StrikeIronclad,DefendIronclad,StrikeIronclad,Bash,DefendIronclad|80|80|VeryHotCocoa|ABCDEF12').decode().split('|')
  assert 'Crusher' in fight[14] and 'Rocket' in fight[14] and fight[5]=='7'
  assert request('end').startswith(b'2|play')
  assert request('dev,win,all').startswith(b'2|win')
  print('PASS hive and crab')
  print('PASS extracted launcher, unchanged HTML, map, two strikes, next turn')
 finally:
  if tracked:kernel.TerminateJobObject(job,0)
  kernel.CloseHandle(job)
  if not tracked and proc.poll() is None:subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True)
  proc.wait(timeout=8)
  import time
  time.sleep(2)

