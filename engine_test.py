from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os,subprocess
os.chdir(Path(__file__).resolve().parent/"Lite")
def sim(deck,moves,mob="NibbitsWeak"):
 cmd=mob+"|"+",".join(deck)+"|80|80\n"+"\n".join(moves)+"\n"
 p=subprocess.run(["dotnet","CardCheck.exe","."],input=cmd.encode(),capture_output=True,timeout=18)
 data=(p.stdout+p.stderr).decode(errors="replace")
 if p.returncode:
  print(data[-1800:]);raise AssertionError(deck)
 return [s[6:].split("|") for s in data.splitlines() if s.startswith("FRAME ")]
def upgrade(k):
 f=sim([k+"+"]+["StrikeIronclad"]*9,["0,0","end"])
 assert f[1][15].startswith(k+":"),k
 if k=="Pyre":assert f[2][5]=="5"
 if k=="PommelStrike":assert len(f[1][7].split(","))==6 and f[1][15].endswith(":10")
 if k=="Barricade":assert f[1][5]=="1"
 print("PASS",k+"+")
if __name__=="__main__":
 with ThreadPoolExecutor(4) as pool:list(pool.map(upgrade,"StrikeIronclad DefendIronclad Bash Anger Feed Bludgeon PommelStrike ShrugItOff Impervious BattleTrance DemonForm Barricade Inflame Pyre Clash MasterOfStrategy FlashOfSteel Shiv".split()))
 s="StrikeIronclad"
 f=sim(["MasterOfStrategy"]+[s]*5,["1,0","2,0","0,0"])[-1]
 assert f[1]=="play" and len(f[7].split(","))==5 and f[10]=="MasterOfStrategy" and f[11]=="1"
 f=sim([s]*5,["dev,WeakPower,0,2","0,0"])
 assert f[1][17].startswith("D:6:4:") and f[2][15].endswith(":4")
 f=sim([s]*5,["dev,StrengthPower,0,2","dev,VulnerablePower,1,2","0,0","end"],"NibbitsNormal")
 assert f[2][17].startswith("D:6:12:8:") and f[3][15].endswith(":12")
 assert f[-1][19].startswith("0!") and "/1!" in f[-1][19]
 print("PASS reshuffle, Weak, target-specific preview and action order")
