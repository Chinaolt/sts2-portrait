from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib, re
base=Path(__file__).resolve().parent
version=(base/'VERSION').read_text().strip()
assert re.fullmatch(r'\d+\.\d+\.\d+',version)
dest=base/'versions'/('portrait-v'+version+'.zip')
dest.parent.mkdir(exist_ok=True)
files='Play.cmd portrait.html server.py CardCheck.exe CardCheck.runtimeconfig.json GodotSharp.dll SmartFormat.dll Steamworks.NET.dll sts2.dll System.IO.Hashing.dll'.split()
sources='ui104.py reg104.py sfx103.py sfx103.js sfx103.json ui103.py art100.py pose100.py variants100.py art-tools/pose.mjs art-tools/package.json art-tools/package-lock.json art-index.json art100.js art100.css reg102.py ui102.py ui101.py ui100.py roles099.py roles099.json fullprobe.cs full.txt roles_headless.ps1 ui099.py ui098.py demon098.py compile_game.py regprobe.cs reg.txt regent097.py regent097.json ui097.py silent096.json ui096.py hunter.txt altcards.txt hunterprobe.cs altprobe.cs rules095.json ui095.py pot095.py terms094.json ui094.py segment_headless.ps1 ui093.py test093.mjs underdocks.json dockModels.txt dock_test.py ui092.py skills091.py ui091.py test091.mjs glory.json gloryModels.txt glory_test.py route090.py hive_wasm.mjs hive_events_test.py hive_choices.cjs ui090.py hive.js hive.json hive_data.py hive_headless.ps1 hive_catalog.py hiveModels.txt hiveItems.txt hive_battle.py chapterView.js chapter_view_test.py dev081.py route080.py harbor.js verify075.py resume.js run074.py apk_test.py stage.js lobby.js lobby.css ui073.py wasm.py wasm_test.py mobile_headless.ps1 Mobile/res/drawable/forest.xml Mobile/MainActivity.java Mobile/AndroidManifest.xml build_apk.py fast.js loot.js quick.css ui072.py rhythm.js ui071.py actions.js actions.css ui070.py ui063.py 状态文案.csv combat.js combat.css ui062.py changes.js changes.css ui061.py timeline.js ui060.py pack_windows.py portable_test.py viewer.js viewer.css motion.js motion_test.py ui054.py details054.py details054.json detaildata.txt feedback.js fx.css relics.js content053.json relic_catalog.py relicdata.txt relicprobe.cs ui053.py branches053.py relic_test.py events.js events_test.py status_test.py allcards.py data.txt catalog.json catalog.py lang.py dump.txt dump.ps1 VERSION CardCheck.cs ui_test.py full_test.py verify_catalog.py build.cmd batch.py hit.py rules_test.py assemble.py game.js base.html pools.js forest.css world.html server.py snapshot.py controls.html controls.css controls.js controls_test.py engine_test.py'.split()
files.extend(pic.name for pic in (base/'Lite').glob('art-*.webp'))
files.extend(pic.name for pic in (base/'Lite').glob('sfx-*.mp3'))
if (base/'CHANGELOG.md').exists():sources.append('CHANGELOG.md')
assert (base/'portrait.html').read_bytes()==(base/'Lite/portrait.html').read_bytes()
with ZipFile(dest,'x',ZIP_DEFLATED,compresslevel=4) as z:
 for name in files:
  z.write(base/'Lite'/name,'Lite/'+name)
 for name in sources:
  z.write(base/name,'source/'+name)
with ZipFile(dest) as z:assert z.testzip() is None
dest.with_suffix('.sha256').write_text(hashlib.sha256(dest.read_bytes()).hexdigest()+'  '+dest.name)
print(dest)


