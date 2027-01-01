$s=Get-Content CardCheck.cs -Raw
($s.Substring(0,$s.IndexOf('  if(args.Length>1)return Step("Map"'))+(Get-Content dump.txt -Raw)+"} }")|Set-Content dump.cs
& "$env:SystemRoot\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /platform:anycpu dump.cs
Set-Location Lite
dotnet exec --runtimeconfig CardCheck.runtimeconfig.json ..\dump.exe . *> ..\data.txt
