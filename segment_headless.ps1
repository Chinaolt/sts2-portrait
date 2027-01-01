$ErrorActionPreference='Stop'
Add-Type -Path .\engine9\Mono.Cecil.dll
$src="$PWD\Lite\sts2.dll"
$a=[Mono.Cecil.AssemblyDefinition]::ReadAssembly($src)
$bytes=[IO.File]::ReadAllBytes($src)
$pe=[System.Reflection.PortableExecutable.PEReader]::new([IO.MemoryStream]::new($bytes))
# ReattachMove loads a native Godot texture after healing. Skip only the visual tail.
$m=(($a.MainModule.Types|Where-Object Name -eq DecimillipedeSegment).NestedTypes|Where-Object Name -like '<ReattachMove>*').Methods|Where-Object Name -eq MoveNext
$offset=0
if(!$pe.PEHeaders.TryGetDirectoryOffset([System.Reflection.PortableExecutable.DirectoryEntry]::new($m.RVA,1),[ref]$offset)){throw 'bad method'}
$start=$offset+4*($bytes[$offset+1] -shr 4)+0x8f
if($bytes[$start] -eq 0){exit 0}
$call=$m.Body.Instructions|Where-Object Offset -eq 0x9e
if($call.Operand -notlike '*::ChangePhobiaModeTexture*' -or $bytes[$start] -ne 7){throw 'unexpected segment method'}
[Array]::Clear($bytes,$start,20)
$a.Dispose()
[IO.File]::WriteAllBytes($src,$bytes)
