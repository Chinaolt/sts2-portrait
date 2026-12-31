from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib, os, sys, io
root=Path(__file__).resolve().parent
os.chdir(root)
py=Path(sys.base_prefix)
net=Path(os.environ["ProgramFiles"])/"dotnet"
src=Path('versions/portrait-v1.0.4.zip')
assert hashlib.sha256(src.read_bytes()).hexdigest()==src.with_suffix('.sha256').read_text().split()[0]
dest=Path('versions/Portrait-v1.0.4-Windows-x64.zip')
launch="""@echo off
setlocal
pushd "%~dp0app" || (echo Please extract the entire ZIP first. & pause & exit /b 1)
title Portrait v1.0.4 - Close this window to stop
set "DOTNET_ROOT=%CD%\\net"
set "DOTNET_MULTILEVEL_LOOKUP=0"
set "DOTNET_ROLL_FORWARD=LatestPatch"
set "PATH=%CD%\\net;%CD%\\py;%PATH%"
echo Starting Portrait v1.0.4 ...
echo Keep this window open. To stop playing, close this window.
echo If the browser does not open, copy the address below into it.
"py\\python.exe" -I -B -X utf8 server.py
if errorlevel 1 pause
popd
"""
readme="""密林或暗港、巢穴与荣耀 · 六职业  v1.0.4  |  Windows x64 便携版

1. 右键压缩包，选择「全部解压」。不要在压缩包内直接运行。
2. 双击「开始游戏.cmd」。浏览器会自动打开游戏。若没有自动打开，复制窗口里的本机地址到浏览器。
3. 游玩期间保留启动窗口。结束时关闭游戏标签页和启动窗口。
4. 在主菜单的设置中调节音效音量，游玩时点击顶部扬声器按钮即可静音或恢复。

包含 Python 3.12 与 .NET 9 运行时，无需自行安装，无需联网。请保留 app 文件夹和启动脚本的相对位置。
游戏在本机运行，使用系统默认浏览器。每次启动的本机地址不同，建议只开一个游戏标签页。
刷新可恢复同一标签页中上个已完成房间。正式战斗中退出后，可从主菜单继续本场战斗的开局。不会读取或修改 Steam 存档。

本包是 v1.0.4 竖屏试玩版。开始游戏后可选择密林或暗港，第一幕后默认进入巢穴。设置里可以开启额外的原创分支，默认关闭。
"""
with ZipFile(src) as old, ZipFile(dest,'x',ZIP_DEFLATED,compresslevel=5) as z:
 z.writestr("开始游戏.cmd",launch.replace('\n','\r\n').encode('ascii'))
 z.writestr("说明.txt",readme.replace('\n','\r\n').encode('utf-8-sig'))
 for f in old.namelist():
  if not f.startswith('Lite/') or f.endswith('Play.cmd'):continue
  b=old.read(f)
  if f.endswith('server.py'):
   s=b.decode('utf-8-sig').replace('["dotnet","CardCheck.exe"', '[str(Path.cwd()/"net"/"dotnet.exe"),"CardCheck.exe"')
   assert s.count('net"/"dotnet.exe')==2
   s=s.replace("open('session.log',","open(os.devnull,").replace('if "--test" not in sys.argv:webbrowser.open(url)','if not os.environ.get("PORTRAIT_SMOKE_TEST"):\n  try:os.startfile(url)\n  except OSError:pass')
   b=s.encode('utf8')
  z.writestr('app/'+f[5:],b)
 for file in ['dotnet.exe','LICENSE.txt','ThirdPartyNotices.txt']:
  z.write(net/file,'app/net/'+file)
 for sub in ['host/fxr/9.0.17','shared/Microsoft.NETCore.App/9.0.17']:
  for f in (net/sub).rglob('*'):
   if f.is_file():z.write(f,'app/net/'+f.relative_to(net).as_posix())
 for f in ['python.exe','python312.dll','python3.dll','vcruntime140.dll','vcruntime140_1.dll','LICENSE.txt']:
  z.write(py/f,'app/py/'+f)
 for f in '_socket.pyd _queue.pyd _bz2.pyd _lzma.pyd _hashlib.pyd _ssl.pyd _decimal.pyd _overlapped.pyd _uuid.pyd libcrypto-3.dll libssl-3.dll select.pyd unicodedata.pyd pyexpat.pyd zlib1.dll'.split():
  z.write(py/'DLLs'/f,'app/py/'+f)
 stdlib=io.BytesIO()
 with ZipFile(stdlib,'w') as lib:
  for f in (py/'Lib').rglob('*.py'):
   rel=f.relative_to(py/'Lib')
   if not set(rel.parts)&{'site-packages','test','tests','idlelib','ensurepip','tkinter','turtledemo','venv','lib2to3'}:lib.write(f,rel.as_posix())
 z.writestr('app/py/python312.zip',stdlib.getvalue())
 z.writestr('app/py/python312._pth','python312.zip\n.\n')
with ZipFile(dest) as z:
 assert z.testzip() is None
 print(len(z.namelist()),dest.stat().st_size)
dest.with_suffix('.sha256').write_text(hashlib.sha256(dest.read_bytes()).hexdigest()+'  '+dest.name)

