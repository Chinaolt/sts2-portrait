from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parent
os.chdir(root/"Lite")
s=Path("portrait.html").read_text(encoding="utf8")
cards=json.loads(s.split("const samples=",1)[1].split(";",1)[0])
assert len(cards)==len(set(c[5] for c in cards))==102
src=(root/"CardCheck.cs").read_text().split('  bool ok=Step("Battle"')[0]+"""
  var ct=T("Models.CardModel");
  foreach(var c in ((IEnumerable)Call("Models.ModelDb","get_All")).Cast<object>().Where(c=>ct.IsInstanceOfType(c))){
   string name=c.GetType().Name;
   Console.WriteLine("CARD "+name+" "+Get(c,"Type")+" "+Get(c,"Rarity")+" "+ct.GetProperty("CanonicalEnergyCost",flags).GetValue(c,null));
   if(!(" NAMES ").Contains(" "+name+" "))continue;
   foreach(var pair in (IEnumerable)Get(c,"DynamicVars"))
    Console.WriteLine("VALUE "+name+" "+Get(pair,"Key")+" "+Get(Get(pair,"Value"),"BaseValue"));
  }
  return 0;
 }
}
""".replace("NAMES"," ".join(c[5] for c in cards))
with tempfile.TemporaryDirectory(dir=".") as folder:
 cs=Path(folder)/"Verify.cs"
 cs.write_text(src)
 exe=cs.with_suffix(".exe")
 subprocess.run([os.environ["SystemRoot"]+r"\Microsoft.NET\Framework64\v4.0.30319\csc.exe","/nologo","/out:"+str(exe),str(cs)],check=True)
 lines=subprocess.check_output(["dotnet","exec","--runtimeconfig","CardCheck.runtimeconfig.json",str(exe),"."],timeout=20).decode(errors="replace").splitlines()
models={l.split()[1]:l.split()[2:] for l in lines if l.startswith("CARD ")}
kinds=dict(攻击="Attack",技能="Skill",能力="Power",任务="Quest",状态="Status",诅咒="Curse")
special=dict(事件="Event",任务="Quest",状态="Status",衍生="Token",诅咒="Curse")
assert not any(v[:2]==["Power","Common"] and not k.startswith("Mock") for k,v in models.items())
for kind,tier,name,energy,desc,key,*spec in cards:
 expected=[kinds[spec[0] if spec and spec[0] else kind],{"初始":"Basic","远古":"Ancient"}[spec[1]] if len(spec)>1 and spec[1] else special[kind] if tier is None else ["Common","Uncommon","Rare"][tier],str(0 if key=="Whirlwind" else energy if energy not in ("—","X") else -1)]
 assert models[key]==expected,(key,models[key],expected)
 assert desc and "{" not in desc,key
print("PASS",len(cards),"catalog entries")
