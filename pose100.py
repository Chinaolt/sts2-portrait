from art100 import *
import subprocess
tmp=Path("art-tools")
for k in ps:
 if not k.endswith(".skel.import") or not k.startswith(("animations/monsters/","animations/characters/","animations/character_select/","animations/backgrounds/mainmenu/")):continue
 base=k[:-12];root,name=base.rsplit('/',1)
 skin=sys.argv[2] if len(sys.argv)>3 else None
 key='pose-'+norm(sys.argv[3] if skin else name)
 if (out/('art-'+key+'.webp')).exists():continue
 if len(sys.argv)>1 and name not in (sys.argv[1:2] if skin else sys.argv[1:]):continue
 try:
  sheet=base+".atlas.import"
  if sheet not in ps:sheet=next(s for s in ps if s.startswith(root+'/') and s.endswith('.atlas.import'))
  atlas=json.loads(read(imp(sheet,'spatlas')))['atlas_data']
  (tmp/'rig.atlas').write_text(atlas,encoding='utf8')
  (tmp/'rig.skel').write_bytes(read(imp(k,'spskel')))
  for i,png in enumerate(re.findall(r'(?m)^([^\n]+\.png)\r?$',atlas)):
   pic=texture(root+'/'+png+'.import')
   (tmp/(str(i)+'.rgba')).write_bytes(pic.tobytes())
  res=subprocess.run(['node','art-tools/pose.mjs',skin or ''],capture_output=True)
  if res.returncode:raise Exception(res.stderr.decode(errors='replace')[:245])
  w,h,*_=res.stdout.splitlines()[-1].split()
  rendered=Image.frombytes("RGBA",(int(w),int(h)),(tmp/"out.rgba").read_bytes())
  if not rendered.getbbox():raise Exception("empty")
  write(rendered.crop(rendered.getbbox()),key,(600,460) if 'character_select/' in k or 'mainmenu' in k else (280,250))
 except Exception as ex:print(name,repr(ex)[:210],flush=True)
