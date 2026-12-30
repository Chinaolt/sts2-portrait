$ErrorActionPreference='Stop'
Add-Type -Path .\engine9\Mono.Cecil.dll
$src="$PWD\Lite\sts2.dll"
$a=[Mono.Cecil.AssemblyDefinition]::ReadAssembly($src)
$bytes=[IO.File]::ReadAllBytes($src)
$pe=[System.Reflection.PortableExecutable.PEReader]::new([IO.MemoryStream]::new($bytes))
# ImpaledPower.AfterApplied only sets the multiplayer display name via Godot.
$m=($a.MainModule.Types|Where-Object Name -eq ImpaledPower).Methods|Where-Object Name -eq AfterApplied
$offset=0
if(!$pe.PEHeaders.TryGetDirectoryOffset([System.Reflection.PortableExecutable.DirectoryEntry]::new($m.RVA,1),[ref]$offset)){throw 'bad method'}
$start=$offset+4*($bytes[$offset+1] -shr 4)
if($bytes[$start] -eq 0){exit 0}
if(($m.Body.Instructions|Where-Object Offset -eq 0x3e).Operand -notlike '*::get_CompletedTask*' -or ($m.Body.Instructions|Where-Object Offset -eq 0x39).Operand -notlike '*::set_StringValue*'){throw 'unexpected display hook'}
[Array]::Clear($bytes,$start,0x3e)
$a.Dispose()
[IO.File]::WriteAllBytes($src,$bytes)
