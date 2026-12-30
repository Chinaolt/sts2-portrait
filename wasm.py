from pathlib import Path
import os,json,shutil,subprocess
p=Path("Mobile/assets")
p.mkdir(exist_ok=True)
base=Path(os.environ["ProgramFiles"])/'dotnet'
sdk=base/'sdk/9.0.315/Roslyn/bincore/csc.dll'
ref=base/'packs/Microsoft.NETCore.App.Ref/9.0.17'
s=Path("CardCheck.cs").read_text(encoding='utf-8-sig').replace('class CardCheck {','public partial class CardCheck {')
s=s.replace('static void Battle(object run)','static System.Collections.Generic.IEnumerable<string> Battle(object run)').replace("Console.ReadLine()","command")
s=s.replace('Console.WriteLine("FRAME "+','yield return (').replace('Get(hero,"CombatId"));return;}','Get(hero,"CombatId"));yield break;}').replace('if(result!="play")return;','if(result!="play")yield break;').replace('if(action==null)return;','if(action==null)yield break;')
s=s.replace('Console.WriteLine("NODE "+','mapText.AppendLine(')
s=s.replace('Exception e=ex.GetBaseException();','Console.WriteLine(ex.ToString());Exception e=ex.GetBaseException();').replace('bool db=Step("ModelDb.Init"', 'bool db=Step("ModelDb.Init"')
s=s.replace('Method(T("Models.ModelDb"),"Init",1).Invoke(null,new object[]{null});','var all=(Type[])Call("Models.ModelDb","get_AllAbstractModelSubtypes");var sorted=all.OrderBy(t=>t.FullName.Contains(".Blitz.")||t.FullName.Contains(".Encounters.")?2:t.TypeInitializer==null?0:1).ToArray();Array.Copy(sorted,all,all.Length);Method(T("Models.ModelDb"),"Init",1).Invoke(null,new object[]{sorted});')
s=s[:s.index(" static int Main")]+''' static string command;
 static System.Text.StringBuilder mapText=new();
 static System.Collections.Generic.IEnumerator<string> battle;
 [System.Runtime.InteropServices.JavaScript.JSExport]
 public static string Send(string data){
  try{
   if(game==null && Init()!=0)throw new Exception("Engine init");
   command=data;
   var parts=data.Split(':');if(parts.Length==2&&!data.Contains("|"))data=parts[0];
   if(data=="map"||data=="underdocks"||data=="hive"||data=="glory"){docksMap=data=="underdocks";hiveMap=data=="hive";gloryMap=data=="glory";mapText.Clear();Map(parts.Length==2?int.Parse(parts[1]):0);return mapText.ToString();}
   if(data.Contains("|")){
    var m=Method(T("Runs.RunState"),"CreateForTest",7);
    battle=Battle(NewBattle(m,data)).GetEnumerator();
   }
   if(battle.MoveNext())return battle.Current;
   throw new Exception("End of battle");
  }catch(Exception e){return "ERROR "+e.GetBaseException().ToString();}
 }
 static int Init(){
  game=Assembly.Load("sts2");
'''+s[s.index('  if(!Step("TestMode"'):s.index('  if(args.Length>1)')]+'''return db?0:1;
 }
}'''
Path('Mobile/Bridge.cs').write_text(s,encoding='utf8')
subprocess.run(['dotnet',str(sdk),'/nologo','/target:library','/r:Lite/sts2.dll','/unsafe','/nowarn:SYSLIB0050','/out:Mobile/assets/Bridge.dll',*['/r:'+str(f) for f in (ref/'ref/net9.0').glob('*.dll')],*['/analyzer:'+str(f) for f in (ref/'analyzers/dotnet/cs').glob('Microsoft.Interop*.dll')],'Mobile/Bridge.cs'],check=True)
rt=Path('engine9/runtimes/browser-wasm')
for f in [rt/"native/System.Private.CoreLib.dll",*(rt/'lib/net9.0').glob('*.dll'),*Path('Lite').glob('*.dll'),*(rt/'native').glob('dotnet*.js'),rt/'native/dotnet.native.wasm']:
 shutil.copyfile(f,p/f.name)
subprocess.run(['pwsh','-NoProfile','-File','mobile_headless.ps1'],check=True)
config=dict(mainAssemblyName='Bridge.dll',disableIntegrityCheck=True,globalizationMode='invariant',resources=dict(coreAssembly={f.name:'' for f in p.glob('*.dll')},jsModuleNative={'dotnet.native.js':''},jsModuleRuntime={'dotnet.runtime.js':''},wasmNative={'dotnet.native.wasm':''}))
(p/'blazor.boot.json').write_text(json.dumps(config))
(p/'worker.js').write_text("""import {dotnet} from './dotnet.js';
const ready=dotnet.create().then(rt=>rt.getAssemblyExports('Bridge.dll'));
self.onmessage=async e=>{try{postMessage((await ready).CardCheck.Send(e.data))}catch(err){postMessage("ERROR "+err.stack)}};
""")
(p/'engine.html').write_text('''<!doctype html><meta charset=utf-8><script>
window.ready=import("./dotnet.js").then(({dotnet})=>dotnet.create()).then(rt=>rt.getAssemblyExports("Bridge.dll"))
</script>''')
html=Path('portrait.html').read_text(encoding='utf8')
html=html[:html.index('async function post(data){')]+'''let engine,ready,used=false;
function warm(){
 engine?.remove();engine=document.createElement("iframe");engine.hidden=true;
 const box=engine;used=false;
 ready=new Promise((resolve,reject)=>{
  box.onload=()=>resolve(box.contentWindow.ready);box.onerror=reject;
  box.src="engine.html";document.body.append(box)
 });
 ready.catch(()=>{})
}
setTimeout(()=>{if(!engine)warm()},150);
async function post(data){
 const starts=data.includes(":")||data.includes("|")||data==="map"||data==="hive"||data==="glory"||data==="underdocks";
 if(starts)document.body.dataset.loading=data==="underdocks"?"生成暗港地图…":data==="glory"?"生成荣耀地图…":data==="hive"?"生成巢穴地图…":data==="map"?"生成密林地图…":"进入战斗…";
 try{
  if(!engine||starts&&used)warm();
  if(data.includes("|"))used=true;
  const lib=await ready;
  const result=lib.CardCheck.Send(data);
  if(result.startsWith("ERROR"))throw Error(result);
  return result
 }catch(e){used=true;console.error("Engine "+e+" "+e.stack);throw e}
 finally{delete document.body.dataset.loading}
}
'''+html[html.index("function save(){"):]
(p/'index.html').write_text(html.replace('请重试。电脑版请检查本地 .NET 9 环境。','请重试，或检查 Android System WebView 版本。'),encoding='utf8')
