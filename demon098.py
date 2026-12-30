import subprocess
def demon(picks='111',level=0,role='Ironclad'):
 p=subprocess.Popen(['dotnet','CardCheck.exe','.'],cwd='Lite',stdin=-1,stdout=-1,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace')
 def send(x):p.stdin.write(x+'\n');p.stdin.flush()
 send('KnowledgeDemonBoss|'+','.join(['Anger']*14)+'|900|900||ABCD1234|'+str(level)+'|0|'+role)
 n=0;log=[];out=[]
 for l in p.stdout:
  log.append(l.strip())
  if not l.startswith('FRAME '):continue
  a=l.strip()[6:].split('|');out.append(a)
  if a[0]=='CURSE':
   print(a)
   send('pick,'+picks[n]);n+=1
  else:
   print(a[0],a[2],a[5],a[6],len(a[7].split(',')),a[14][-26:])
   if int(a[0])>=12 or n>=3:break
   if a[0]=='6' and picks=='111' and len(a[7].split(','))>1 and a[16].startswith("1"):send('0,0')
   else:send('end')
 if p.poll() is not None:print('\n'.join(log[-9:])[-550:])
 p.kill();p.wait()
 return out

if __name__=='__main__':
 a=demon()
 assert [f[2] for f in a if f[0]=='CURSE']==['MindRot:1','Sloth:3','WasteAway:1']
 assert len(a[2][7].split(','))==4
 assert [f[16] for f in a if f[0]=='6']==['1,1,1,1','1,1,1','1,1','0']
 assert a[-1][5]==a[-1][18]=='2'
 b=demon("000",10,"Silent")
 assert [f[6] for f in b if f[0] in ['2','6','10']]==['DisintegrationPower:6','DisintegrationPower:13','DisintegrationPower:21']
 assert int(b[2][2])-int(b[3][2])==24
 print("PASS 098")
