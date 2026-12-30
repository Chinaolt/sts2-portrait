import subprocess,concurrent.futures,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
Path('logs').mkdir(exist_ok=True)
monsters='FuzzyWurmCrawlerWeak NibbitsWeak ShrinkerBeetleWeak SlimesWeak CubexConstructNormal FlyconidNormal FogmogNormal InkletsNormal MawlerNormal NibbitsNormal OvergrowthCrawlers RubyRaidersNormal SlimesNormal SlitheringStranglerNormal SnappingJaxfruitNormal VineShamblerNormal BygoneEffigyElite ByrdonisElite PhrogParasiteElite CeremonialBeastBoss TheKinBoss VantomBoss'.split()
cards='Anger Feed Bludgeon ShrugItOff Impervious BattleTrance DemonForm Barricade Inflame Clash SpoilsMap MasterOfStrategy FlashOfSteel Wound Shiv Injury Bash'.split()
def check(x):
 mob=x if x in monsters else 'NibbitsWeak'
 deck=[x if x in cards else 'DefendIronclad']+['StrikeIronclad']*9
 cmd=mob+'|'+','.join(deck)+'|500|500\n0,0\n'+'end\n'*6
 p=subprocess.run(['dotnet','CardCheck.exe','.'],cwd='Lite',input=cmd.encode(),capture_output=True,timeout=22)
 s=(p.stdout+p.stderr).decode(errors='replace');Path('logs/'+x+'.log').write_text(s)
 print(x,p.returncode,s.count('FRAME '),next((l[:100] for l in s.splitlines() if 'FAIL' in l or 'Fatal' in l),''),flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(check,monsters+cards))
