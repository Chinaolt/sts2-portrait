from lang import p,paths
from pathlib import Path
import ctypes as c,struct,json,re,sys
def get(k):
 a,n=entries[k];f.seek(a);return f.read(n)
entries={k:(a,n) for k,a,n in paths()}
f=p.open('rb')
b=get('banks/desktop/sfx.bank');b=b[b.index(b'FSB5'):]
lib=c.CDLL(str(p.parent/'fmod.dll'));s=c.c_void_p()
def ok(code):
 if code:raise ValueError(code)
ok(lib.FMOD_System_Create(c.byref(s),0x20300))
ok(lib.FMOD_System_SetOutput(s,2));ok(lib.FMOD_System_Init(s,32,0,None))
ex=c.create_string_buffer(struct.pack('<II',224,len(b)),224);snd=c.c_void_p()
ok(lib.FMOD_System_CreateSound(s,b,0x808,ex,c.byref(snd)))
sounds={}
for i in range(struct.unpack_from('<I',b,8)[0]):
 sub=c.c_void_p();name=c.create_string_buffer(256)
 ok(lib.FMOD_Sound_GetSubSound(snd,i,c.byref(sub)));ok(lib.FMOD_Sound_GetName(sub,name,256))
 sounds[name.value.decode().lower()]=sub
def decode(sub):
 n=c.c_uint();freq=c.c_float();pri=c.c_int()
 ok(lib.FMOD_Sound_GetLength(sub,c.byref(n),4));ok(lib.FMOD_Sound_GetDefaults(sub,c.byref(freq),c.byref(pri)))
 a=[c.c_int() for _ in range(4)];ok(lib.FMOD_Sound_GetFormat(sub,*map(c.byref,a)))
 p1=c.c_void_p();p2=c.c_void_p();l=c.c_uint();m=c.c_uint()
 ok(lib.FMOD_Sound_Lock(sub,0,n.value,c.byref(p1),c.byref(p2),c.byref(l),c.byref(m)))
 raw=c.string_at(p1,l.value)
 ok(lib.FMOD_Sound_Unlock(sub,p1,p2,l,m))
 return raw,int(freq.value),a[2].value,a[1].value

from array import array
import subprocess,audioop
out=Path('Lite')
manifest={}
part=0
buf=bytearray()
rate=24000
def ff(args,raw):
 return subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',*args],input=raw,stdout=subprocess.PIPE,check=True).stdout
def flush():
 global part,buf
 if not buf:return
 ff(['-f','s16le','-ar',str(rate),'-ac','1','-i','pipe:0','-b:a','64k',str(out/f'sfx-{part}.mp3')],buf)
 part+=1;buf=bytearray()
def add(key,raw):
 global buf
 raw=raw[:rate*2*4]
 if not raw:return
 peak=audioop.max(raw,2)
 if peak<10:return
 threshold=peak*.004
 while len(raw)>960 and audioop.max(raw[:480],2)<threshold:raw=raw[480:]
 while len(raw)>960 and audioop.max(raw[-480:],2)<threshold:raw=raw[:-480]
 raw=audioop.mul(raw,2,min(25500/peak,3100/max(audioop.rms(raw,2),1)))
 if len(raw)>960:
  raw=raw[:-960]+b''.join(audioop.mul(raw[len(raw)-960+i*48:len(raw)-912+i*48],2,(19-i)/20) for i in range(20))
 pos=len(buf)//2
 buf+=raw+bytes(5760)
 manifest.setdefault(key,[]).append([part,pos,len(raw)//2])
 if len(buf)>rate*2*13:flush()
for k in entries:
 if not k.endswith('.mp3str'):continue
 key=k.split('/')[-1].split('.')[0].lower()
 if not re.match('battle_start|blunt_attack|card_|dagger_throw|.*orb_|deny|doom_apply|enemy_turn|gain_potion|heavy_attack|hiss|map_open|map_ping|player_turn|potion_slosh|relic_get|slash_attack|ui_click|sts_sfx_burncard',key):continue
 raw=get(k);i=raw.find(b'ID3')
 if i<0:i=raw.find(b'\xff\xfb')
 if i<0:continue
 add(key,ff(['-f','mp3','-i','pipe:0','-ar',str(rate),'-ac','1','-f','s16le','pipe:1'],raw[i:i+struct.unpack_from('<I',raw,i-4)[0]]))
flush()
for name,sub in sorted(sounds.items()):
 key=re.sub(r'(_v\d+|_?rr\d+|_\d+)+$','',re.sub('^sts2?_sfx_(vo_)?','',name)).replace('-','_')
 if re.search('loop|theme|music|stinger|intro|ambience|victory|song',key):continue
 if not re.search('attack|_atk|hurt|_cast|_die|buff|_bite|_slash|_slam|_swipe|_spit|_hiss|_roar|_beam|_stun|_explode|_shot|_forge|_summon|whirlwind|_hyperbeam|_sovblade|_fanofknives|_dagger_spray|_hellraiser|_bloodwall|_guiding_star|^block_|^cardmvmt|^cards_card|^enemy_fade|^heal_|^gold_|^hitimpact|^ui_(click_layer1|map_select|treasure|deck_open|gain_power)|^character_select|^merchant_welcome',key):continue
 if len(manifest.get(key,[]))>=(3 if key.startswith(('block','hitimpact','cardmvmt')) else 1):continue
 raw,hz,ch,fmt=decode(sub)
 if fmt!=5:raise ValueError(fmt)
 vals=array('f',raw[:hz*ch*4*4])
 pcm=array('h',(int(x*30000) if -1<x<1 else (30000 if x>=1 else -30000) for x in vals)).tobytes()
 if ch==2:pcm=audioop.tomono(pcm,2,.5,.5)
 add(key,audioop.ratecv(pcm,2,1,hz,rate,None)[0])
flush()
lib.FMOD_System_Release(s)
Path('sfx103.json').write_text(json.dumps(manifest,separators=(',',':')))
print(part,len(manifest),sum(map(len,manifest.values())),sum(x.stat().st_size for x in out.glob('sfx-*.mp3')))
