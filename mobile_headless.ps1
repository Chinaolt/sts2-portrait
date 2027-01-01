$ErrorActionPreference='Stop'
Add-Type -Path .\engine9\Mono.Cecil.dll
$reader=[Mono.Cecil.ReaderParameters]::new()
$resolver=[Mono.Cecil.DefaultAssemblyResolver]::new()
$resolver.AddSearchDirectory("$PWD\Mobile\assets")
$reader.AssemblyResolver=$resolver
$a=[Mono.Cecil.AssemblyDefinition]::ReadAssembly("$PWD\Lite\sts2.dll",$reader)
# These three shader uniforms require a native Godot scene. The mobile UI uses CSS.
$t=$a.MainModule.Types|Where-Object Name -eq RelicModel
$init=$t.Methods|Where-Object Name -eq '.cctor'
if($init.Body.Instructions.Count -ne 10){throw "Unknown shader fields"}
$bytes=[IO.File]::ReadAllBytes("$PWD\Lite\sts2.dll")
$pe=[System.Reflection.PortableExecutable.PEReader]::new([IO.MemoryStream]::new($bytes))
$offset=0
$dir=[System.Reflection.PortableExecutable.DirectoryEntry]::new($init.RVA,1)
if(!$pe.PEHeaders.TryGetDirectoryOffset($dir,[ref]$offset) -or ($bytes[$offset] -band 3) -ne 2){throw 'Unexpected format'}
$bytes[$offset]=6
$bytes[$offset+1]=42
[IO.File]::WriteAllBytes("$PWD\Mobile\assets\sts2.dll",$bytes)
