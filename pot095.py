import subprocess,json
for k in json.load(open("rules095.json",encoding="utf8"))[0]:
 if k in 'FairyInABottle AttackPotion SkillPotion PowerPotion ColorlessPotion OrobicAcid EntropicBrew':continue
 s="NibbitsNormal|StrikeIronclad,DefendIronclad,Anger,Bash,DefendIronclad,Anger,DefendIronclad|60|80||ABCD1234|9|0\n0,0\npotion,"+k+",0,0,0\nend\n"
 try:
  p=subprocess.run(['dotnet','CardCheck.exe','.'],cwd='Lite',input=s.encode(),capture_output=True,timeout=7)
  frames=[l.split('|') for l in p.stdout.decode().splitlines() if l.startswith("FRAME ")]
  print(k, 'ERR '+str(p.returncode)+' '+str(p.stdout[-90:]) if p.returncode or len(frames)<3 else ' '.join(frames[2][2:8])[:85],flush=True)
 except Exception as e:print(k,e,flush=True)
