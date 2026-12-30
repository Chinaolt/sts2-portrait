$ErrorActionPreference='Stop'
Add-Type -Path .\engine9\Mono.Cecil.dll
$src="$PWD\Lite\sts2.dll"
$a=[Mono.Cecil.AssemblyDefinition]::ReadAssembly($src)
$bytes=[IO.File]::ReadAllBytes($src)
$pe=[System.Reflection.PortableExecutable.PEReader]::new([IO.MemoryStream]::new($bytes))
$count=0
# Only presentation: the portable UI has no native boss background node.
foreach($t in $a.MainModule.Types){
 if($t.Name -notin 'Crusher','Rocket'){continue}
 foreach($m in $t.Methods|Where-Object Name -eq 'BeforeDeath'){
  $offset=0
  if(!$pe.PEHeaders.TryGetDirectoryOffset([System.Reflection.PortableExecutable.DirectoryEntry]::new($m.RVA,1),[ref]$offset)){throw 'bad method'}
  $header=4*($bytes[$offset+1] -shr 4)
  $op=$m.Body.Instructions|Where-Object {$_.Operand -like '*NAudioManager::PlayOneShot*'}
  if(!$op -and $bytes[$offset+$header+31] -eq 0){continue}
  if($op.Offset -ne 31 -or $bytes[$offset+$header+31] -ne 111){throw 'unexpected audio call'}
  [Array]::Clear($bytes,$offset+$header+15,21)
 }
 foreach($m in $t.Methods|Where-Object Name -eq 'get_Background'){
  if($m.ReturnType.Name -ne 'NKaiserCrabBossBackground'){throw "unexpected type"}
  $offset=0
  if(!$pe.PEHeaders.TryGetDirectoryOffset([System.Reflection.PortableExecutable.DirectoryEntry]::new($m.RVA,1),[ref]$offset)){throw 'Unexpected method'}
  $header=if(($bytes[$offset] -band 3) -eq 2){1}else{4*($bytes[$offset+1] -shr 4)}
  [Array]::Clear($bytes,$offset+$header,$m.Body.CodeSize)
  $bytes[$offset+$header+$m.Body.CodeSize-2]=20
  $bytes[$offset+$header+$m.Body.CodeSize-1]=42
  $count++
 }
}
if($count -ne 2){throw "unexpected build"}
[IO.File]::WriteAllBytes("$PWD\hive-engine.dll",$bytes)
