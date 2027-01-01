import os,subprocess,zipfile,hashlib,tempfile,urllib.request,urllib.parse
from pathlib import Path
p=Path("versions/Portrait-v0.8.1-Windows-x64.zip")
assert hashlib.sha256(p.read_bytes()).hexdigest()==p.with_suffix(".sha256").read_text().split()[0]
with tempfile.TemporaryDirectory(prefix="中文 空格 ",dir=".") as tmp:
 where=Path(tmp).resolve()
 with zipfile.ZipFile(p) as z:z.extractall(where)
 env=dict(os.environ,PATH=os.environ['SystemRoot']+'\\System32',PORTRAIT_SMOKE_TEST='1')
 proc=subprocess.Popen([env['COMSPEC'],'/d','/c','开始游戏.cmd'],cwd=where,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,env=env)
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
  with zipfile.ZipFile('versions/portrait-v0.8.1.zip') as src:assert request()==src.read('Lite/portrait.html')
  assert b'Ancient' in request('map')
  start=request('NibbitsWeak|TwinStrike,Anger,Bash,DefendIronclad,StrikeIronclad,Anger|80|80|').decode().split('|')
  assert start[1]=='play'
  hit=request('0,0').decode().split('|')
  assert hit[24].count('hit:')==2
  assert request('end').startswith(b'2|play')
  print('PASS extracted launcher, unchanged HTML, map, two strikes, next turn')
 finally:
  if proc.poll() is None:subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True)
  proc.wait(timeout=8)
  import time
  time.sleep(2)

