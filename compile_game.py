from pathlib import Path
import os,subprocess
base=Path(os.environ["ProgramFiles"])/"dotnet"
sdk=base/"sdk/9.0.315/Roslyn/bincore/csc.dll"
ref=base/"packs/Microsoft.NETCore.App.Ref/9.0.17/ref/net9.0"
subprocess.run(["dotnet",str(sdk),"/nologo","/target:exe","/nowarn:SYSLIB0050","/out:Lite/CardCheck.exe","/r:Lite/sts2.dll",*["/r:"+str(f) for f in ref.glob("*.dll")],"CardCheck.cs"],check=True)
