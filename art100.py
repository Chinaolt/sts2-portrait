from lang import paths,p
from collections import Counter
ps={k:(a,b) for k,a,b in paths()};f=p.open("rb")
def read(k,n=99999999):
 a,b=ps[k];f.seek(a);return f.read(min(b,n))
import struct,re,json,io,sys
from pathlib import Path
from PIL import Image
out=Path("Lite")
def imp(k,ext='ctex'):
 return re.search(r'res://([^"]+\.'+ext+r')"',read(k).decode('utf8')).group(1)
def texture(k):
 b=read(imp(k))
 mode,w,h,_,fmt=struct.unpack_from('<IHHII',b,36)
 if mode==2:return Image.open(io.BytesIO(b[56:56+struct.unpack_from("<I",b,52)[0]])).convert("RGBA")
 if mode==0 and fmt in [17,19,22]:return Image.frombytes("RGBA",(w,h),b[52:],"bcn",({17:1,19:3,22:7}[fmt],"BC7" if fmt==22 else ""))
 raise ValueError((k,mode,w,h,fmt))
def norm(s):return re.sub('[^a-z0-9]','',s.lower())
def write(pic,key,dim):
 pic.thumbnail(dim,Image.Resampling.LANCZOS)
 pic.save(out/('art-'+key+'.webp'),'WEBP',quality=82,method=3)
def bake():
 for folder in ['overgrowth','hive','glory','underdocks']:
  write(texture('images/rooms/'+folder+'/'+folder+'_00.png.import'),'bg-'+folder,(800,460))
 cat={'ui':('packed/sprite_fonts/',(80,80)),'card':('packed/card_portraits/',(264,202)),'power':('powers/',(72,72)),'relic':('relics/',(108,108)),'potion':('potions/',(96,96)),'event':('events/',(760,400)),'orb':('orbs/',(90,90)),'select':('packed/character_select/',(260,260)),'intent':('packed/intents/',(82,82)),'map':('packed/common_ui/map/',(108,108)),'energy':('packed/common_ui/card/energy_',(80,80)),'boss':('map/',(180,180)),'shop':('rooms/merchant_room/',(620,520)),'enchant':('enchantments/',(48,48))}
 files={}
 for g,(prefix,dim) in cat.items():
  for k in sorted(ps,key=lambda k:('/beta/' in k,len(k))):
   if not k.startswith('images/'+prefix) or not k.endswith('.png.import'):continue
   name=k.split('/')[-1][:-11]
   if g=='intent' and k.count('/')>3 and '/attack/' not in k:continue
   if 'outline' in name or '/outline/' in k:continue
   if g=='select' and (not name.startswith("char_select_") or name.endswith('_locked')):continue
   key=g+'-'+norm(name)
   if key not in files:files[key]=(k,dim)
 bad={}
 for key,(k,dim) in files.items():
  try:
   if (out/('art-'+key+'.webp')).exists():continue
   write(texture(k),key,dim)
  except Exception as e:bad[k]=str(e)
 Path("art-index.json").write_text(json.dumps({key:k for key,(k,_) in files.items() if k not in bad},indent=1),encoding='utf8')
 print(len(files),len(bad),list(bad.items())[:3])
if __name__=="__main__":bake()
