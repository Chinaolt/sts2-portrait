$ErrorActionPreference='Stop'
Add-Type -Path .\engine9\Mono.Cecil.dll
$reader=[Mono.Cecil.ReaderParameters]::new()
$resolver=[Mono.Cecil.DefaultAssemblyResolver]::new()
$resolver.AddSearchDirectory("$PWD\Mobile\assets")
$reader.AssemblyResolver=$resolver
$a=[Mono.Cecil.AssemblyDefinition]::ReadAssembly("$PWD\Lite\sts2.dll",$reader)
$bytes=[IO.File]::ReadAllBytes("$PWD\Lite\sts2.dll")
$pe=[System.Reflection.PortableExecutable.PEReader]::new([IO.MemoryStream]::new($bytes))
# CSS owns rendering. Never allocate native Godot shader names in a headless runtime.
foreach($type in $a.MainModule.Types){
 if($type.Namespace -notlike 'MegaCrit.Sts2.Core.Nodes*' -and $type.Name -ne 'RelicModel'){continue}
 foreach($init in $type.Methods|Where-Object Name -eq '.cctor'){
  $offset=0
  $dir=[System.Reflection.PortableExecutable.DirectoryEntry]::new($init.RVA,1)
  if(!$pe.PEHeaders.TryGetDirectoryOffset($dir,[ref]$offset)){throw 'Unexpected method'}
  $header=if(($bytes[$offset] -band 3) -eq 2){1}else{4*($bytes[$offset+1] -shr 4)}
  foreach($op in $init.Body.Instructions){
   if($op.OpCode.Name -ne 'newobj' -or $op.Operand.FullName -ne 'System.Void Godot.StringName::.ctor(System.String)' -or $op.Next.OpCode.Name -ne 'stsfld'){continue}
   $pos=$offset+$header+$op.Offset
   if($bytes[$pos] -ne 115){throw 'Unexpected constructor'}
   # consume the label and store null, preserving offsets and other static fields
   [Array]::Copy([byte[]](38,20,0,0,0),0,$bytes,$pos,5)
  }
 }
}
[IO.File]::WriteAllBytes("$PWD\Mobile\assets\sts2.dll",$bytes)
