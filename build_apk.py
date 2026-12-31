from pathlib import Path
import os,subprocess,secrets,zipfile,hashlib
os.chdir('Mobile')
jdk=next(Path.cwd().glob('jdk-17*'))/'bin'
bt=Path('android-15')
lib=Path('android-35/android.jar')
out=Path('../versions/Portrait-v1.0.4-Android.apk')
def run(*args):subprocess.run(list(map(str,args)),check=True)
Path("classes").mkdir(exist_ok=True)
run(jdk/'javac.exe','-encoding','utf8','--release','8','-classpath',lib,'-d','classes','MainActivity.java')
run(jdk/'java.exe','-cp',bt/'lib/d8.jar','com.android.tools.r8.D8','--min-api','28','--lib',lib,'--output','classes',*Path("classes").rglob("*.class"))
run(bt/'aapt2.exe','compile','--dir','res','-o','res.zip')
run(bt/'aapt2.exe','link','res.zip','-I',lib,'--manifest','AndroidManifest.xml','-o','unsigned.apk')
with zipfile.ZipFile('unsigned.apk','a',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 z.write('classes/classes.dex','classes.dex')
 for pic in [*Path('../Lite').glob('art-*.webp'),*Path('../Lite').glob('sfx-*.mp3')]:z.write(pic,'assets/'+pic.name,compress_type=zipfile.ZIP_STORED)
 for f in Path("assets").glob('*'):
  if f.name not in ('dotnet.boot.json','worker.js'):z.write(f,f.as_posix())
run(bt/'zipalign.exe','-f','4','unsigned.apk','aligned.apk')
if not Path("forest.p12").exists():
 Path("sign.pw").write_text(secrets.token_hex(24))
 run(jdk/'keytool.exe','-genkeypair','-keystore','forest.p12','-storepass:file','sign.pw','-alias','forest','-storetype','PKCS12','-dname','CN=Portrait Local','-keyalg','RSA','-keysize','3072','-validity','10000')
sign=[jdk/'java.exe','-jar',bt/'lib/apksigner.jar']
run(*sign,'sign','--ks','forest.p12','--ks-pass','file:sign.pw','--out',out,'aligned.apk')
run(*sign,'verify','--verbose',out)
out.with_suffix('.apk.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  '+out.name)
print(out,out.stat().st_size)
