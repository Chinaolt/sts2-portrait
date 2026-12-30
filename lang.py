import struct,json
from pathlib import Path
p=Path(r'D:\SteamLibrary\steamapps\common\Slay the Spire 2\SlayTheSpire2.pck')
def paths():
 with p.open("rb") as f:
  f.seek(32);f.seek(struct.unpack("<Q",f.read(8))[0])
  for i in range(struct.unpack("<I",f.read(4))[0]):
   name=f.read(struct.unpack("<I",f.read(4))[0]).rstrip(b'\0').decode()
   off,size=struct.unpack("<QQ",f.read(16));f.read(20)
   yield name,off+112,size
if __name__=="__main__":
 print([k for k,a,b in paths() if 'cards.json' in k][:32])
def lang(key):
 name,a,n=next(t for t in paths() if t[0]=='localization/zhs/'+key+'.json')
 with p.open('rb') as f:
  f.seek(a)
  return json.loads(f.read(n).decode('utf8-sig'.replace('utf8','utf-8')))
