import os,subprocess,sys,webbrowser,secrets,threading,queue
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
os.chdir(Path(__file__).resolve().parent)
import re
encounters=['FuzzyWurmCrawlerWeak', 'NibbitsWeak', 'ShrinkerBeetleWeak', 'SlimesWeak', 'CubexConstructNormal', 'FlyconidNormal', 'FogmogNormal', 'InkletsNormal', 'MawlerNormal', 'NibbitsNormal', 'OvergrowthCrawlers', 'RubyRaidersNormal', 'SlimesNormal', 'SlitheringStranglerNormal', 'SnappingJaxfruitNormal', 'VineShamblerNormal', 'BygoneEffigyElite', 'ByrdonisElite', 'PhrogParasiteElite', 'CeremonialBeastBoss', 'TheKinBoss', 'VantomBoss']
encounters+=['BowlbugsWeak', 'ExoskeletonsWeak', 'ThievingHopperWeak', 'TunnelerWeak', 'BowlbugsNormal', 'ChompersNormal', 'ExoskeletonsNormal', 'HunterKillerNormal', 'LouseProgenitorNormal', 'MytesNormal', 'OvicopterNormal', 'SlumberingBeetleNormal', 'SpinyToadNormal', 'TheObscuraNormal', 'DecimillipedeElite', 'EntomancerElite', 'InfestedPrismsElite', 'KaiserCrabBoss', 'KnowledgeDemonBoss', 'TheInsatiableBoss', 'MysteriousKnightEventEncounter']
encounters+=['DevotedSculptorWeak', 'ScrollsOfBitingWeak', 'TurretOperatorWeak', 'AxebotsNormal', 'ConstructMenagerieNormal', 'FabricatorNormal', 'FrogKnightNormal', 'GlobeHeadNormal', 'OwlMagistrateNormal', 'ScrollsOfBitingNormal', 'SlimedBerserkerNormal', 'TheLostAndForgottenNormal', 'KnightsElite', 'MechaKnightElite', 'SoulNexusElite', 'AeonglassBoss', 'QueenBoss', 'TestSubjectBoss']
encounters+=["BattlewornDummyEventV"+str(i)+"Encounter" for i in (1,2,3)]
encounters+=['CorpseSlugsWeak', 'SeapunkWeak', 'SludgeSpinnerWeak', 'ToadpolesWeak', 'CorpseSlugsNormal', 'CultistsNormal', 'FossilStalkerNormal', 'GremlinMercNormal', 'HauntedShipNormal', 'LivingFogNormal', 'PunchConstructNormal', 'SeapunkNormal', 'SewerClamNormal', 'TwoTailedRatsNormal', 'PhantasmalGardenersElite', 'SkulkingColonyElite', 'TerrorEelElite', 'LagavulinMatriarchBoss', 'SoulFyshBoss', 'WaterfallGiantBoss', 'PunchOffEventEncounter']
encounters+=["Tide"+str(i) for i in range(18)]
cards=['Anger', 'Bash', 'BodySlam', 'Breakthrough', 'Cinder', 'Headbutt', 'IronWave', 'MoltenFist', 'PerfectedStrike', 'PommelStrike', 'SetupStrike', 'StrikeIronclad', 'SwordBoomerang', 'Thunderclap', 'TwinStrike', 'AstralPulse', 'CelestialMight', 'CollisionCourse', 'CrescentSpear', 'CrushUnder', 'FallingStar', 'GuidingStar', 'PhotonCut', 'SolarStrike', 'StrikeRegent', 'WroughtInWar', 'DaggerSpray', 'DaggerThrow', 'FlickFlack', 'LeadingStrike', 'Neutralize', 'PoisonedStab', 'Predator', 'Ricochet', 'Slice', 'StrikeSilent', 'SuckerPunch', 'AshenStrike', 'Bludgeon', 'Bully', 'Dismantle', 'FightMe', 'Hemokinesis', 'HowlFromBeyond', 'Pillage', 'Rampage', 'Spite', 'Stomp', 'Unrelenting', 'Uppercut', 'Whirlwind', 'Devastate', 'GammaBlast', 'Hegemony', 'KinglyKick', 'KinglyPunch', 'KnockoutBlow', 'LunarBlast', 'Radiate', 'ShiningStrike', 'Stardust', 'Supermassive', 'Backstab', 'Dash', 'EchoingSlash', 'Finisher', 'Flechettes', 'MementoMori', 'Pinpoint', 'Pounce', 'PreciseCut', 'Skewer', 'Strangle', 'Break', 'Conflagration', 'Feed', 'FiendFire', 'Mangle', 'PactsEnd', 'TearAsunder', 'Thrash', 'NeowsFury', 'BeatIntoShape', 'Bombardment', 'Comet', 'CrashLanding', 'DyingStar', 'HeavenlyDrill', 'HeirloomHammer', 'MakeItSo', 'MeteorShower', 'SevenStars', 'Assassinate', 'GrandFinale', 'Murder', 'Suppress', 'TheHunt', 'Whistle', 'Maul', 'Armaments', 'BloodWall', 'DefendIronclad', 'Havoc', 'ShrugItOff', 'Taunt', 'Tremble', 'TrueGrit', 'Begone', 'CloakOfStars', 'CosmicIndifference', 'DefendRegent', 'GatherLight', 'Glitterstream', 'Glow', 'HiddenCache', 'KnowThyPlace', 'Patter', 'RefineBlade', 'SpoilsOfBattle', 'Venerate', 'Anticipate', 'Backflip', 'BladeDance', 'CloakAndDagger', 'DeadlyPoison', 'DefendSilent', 'Deflect', 'DodgeAndRoll', 'PiercingWail', 'Prepared', 'Snakebite', 'Survivor', 'Untouchable', 'BattleTrance', 'Bloodletting', 'BurningPact', 'Colossus', 'DrumOfBattle', 'EvilEye', 'ExpectAFight', 'FlameBarrier', 'ForgottenRitual', 'InfernalBlade', 'Rage', 'SecondWind', 'Alignment', 'Bulwark', 'Charge', 'Conqueror', 'Convergence', 'Glimmer', 'ManifestAuthority', 'Monologue', 'ParticleWall', 'Prophesize', 'Quasar', 'Reflect', 'Resonance', 'RoyalGamble', 'SummonForth', 'Terraforming', 'Acrobatics', 'Blur', 'BouncingFlask', 'BubbleBubble', 'CalculatedGamble', 'EscapePlan', 'Expertise', 'Expose', 'Sidestep', 'HandTrick', 'Haze', 'HiddenDaggers', 'LegSweep', 'Mirage', 'Reflex', 'Tactician', 'UpMySleeve', 'Brand', 'Cascade', 'Dominate', 'Impervious', 'NotYet', 'Offering', 'OneTwoPunch', 'PrimalForce', 'Stoke', 'Abundance', 'BigBang', 'BundleOfJoy', 'DecisionsDecisions', 'ForegoneConclusion', 'Guards', 'IAmInvincible', 'TheSmith', 'Adrenaline', 'BladeOfInk', 'BulletTime', 'Burst', 'CorrosiveWave', 'KnifeTrap', 'Malaise', 'Nightmare', 'Outbreak', 'ShadowStep', 'Shadowmeld', 'StormOfSteel', 'Apotheosis', 'Apparition', 'Cruelty', 'FeelNoPain', 'Inferno', 'Inflame', 'Juggling', 'Rupture', 'Stampede', 'StoneArmor', 'Vicious', 'BlackHole', 'ChildOfTheStars', 'Furnace', 'Orbit', 'PaleBlueDot', 'Parry', 'PillarOfCreation', 'SpectrumShift', 'Accelerant', 'Accuracy', 'Footwork', 'InfiniteBlades', 'NoxiousFumes', 'PhantomBlades', 'Speedster', 'Aggression', 'Barricade', 'Corruption', 'CrimsonMantle', 'DarkEmbrace', 'DemonForm', 'Hellraiser', 'Juggernaut', 'Pyre', 'Unmovable', 'Arsenal', 'Genesis', 'MonarchsGaze', 'NeutronAegis', 'Royalties', 'SeekingEdge', 'SwordSage', 'TheSealedThrone', 'Tyranny', 'VoidForm', 'Abrasive', 'Afterimage', 'Envenom', 'FanOfKnives', 'MasterPlanner', 'SerpentForm', 'ToolsOfTheTrade', 'Tracking', 'WellLaidPlans', 'WraithForm', 'Clash', 'Peck', 'ToricToughness', 'ByrdSwoop', 'UltimateStrike', 'UltimateDefend', 'Exterminate', 'Squash', 'Metamorphosis', 'Enlightenment', 'BrightestFlame', 'MightyWeapon', 'MightyShield', 'Relax', 'DingyDagger', 'FeedingFrenzy', 'SpoilsMap', 'ByrdonisEgg', 'Dowsing', 'LanternKey', 'FlashOfSteel', 'Finesse', 'DarkShackles', 'DramaticEntrance', 'Impatience', 'PanicButton', 'Panache', 'Shockwave', 'TheBomb', 'Volley', 'Production', 'Fasten', 'Automation', 'Catastrophe', 'Discovery', 'Equilibrium', 'Fisticuffs', 'JackOfAllTrades', 'MindBlast', 'Omnislice', 'PrepTime', 'Prolong', 'Prowess', 'Purity', 'Restlessness', 'Salvo', 'SeekerStrike', 'Stratagem', 'ThinkingAhead', 'ThrummingHatchet', 'MasterOfStrategy', 'BeatDown', 'Bolas', 'Alchemize', 'Anointed', 'Calamity', 'Entropy', 'EternalArmor', 'GoldAxe', 'HandOfGreed', 'HiddenGem', 'Jackpot', 'Mayhem', 'MyShinies', 'Nostalgia', 'Rend', 'RollingBoulder', 'Scrawl', 'SecretTechnique', 'SecretWeapon', 'Splash', 'TheGambit', 'Wound', 'Debris', 'Soot', 'Shiv', 'GiantRock', 'MinionDiveBomb', 'MinionSacrifice', 'MinionStrike', 'SovereignBlade', 'Luminesce', 'Injury', 'SporeMind', 'PoorSleep', 'Guilty', 'Clumsy', 'AscendersBane', 'Greed', 'Normality', 'Decay', 'BadLuck', 'Regret', 'Shame', 'Doubt', 'Writhe', 'Folly', 'Dazed', 'Infection', 'Slimed', 'Toxic', 'FranticEscape']
upgrades=['Aggression', 'Anger', 'Armaments', 'AshenStrike', 'Barricade', 'Bash', 'BattleTrance', 'BloodWall', 'Bloodletting', 'Bludgeon', 'BodySlam', 'Brand', 'Break', 'Breakthrough', 'Bully', 'BurningPact', 'Cascade', 'Cinder', 'Colossus', 'Conflagration', 'Corruption', 'CrimsonMantle', 'Cruelty', 'DarkEmbrace', 'DefendIronclad', 'DemonForm', 'Dismantle', 'Dominate', 'DrumOfBattle', 'EvilEye', 'ExpectAFight', 'Feed', 'FeelNoPain', 'FiendFire', 'FightMe', 'FlameBarrier', 'ForgottenRitual', 'Havoc', 'Headbutt', 'Hellraiser', 'Hemokinesis', 'HowlFromBeyond', 'Impervious', 'InfernalBlade', 'Inferno', 'Inflame', 'IronWave', 'Juggernaut', 'Juggling', 'Mangle', 'MoltenFist', 'NotYet', 'Offering', 'OneTwoPunch', 'PactsEnd', 'PerfectedStrike', 'Pillage', 'PommelStrike', 'PrimalForce', 'Pyre', 'Rage', 'Rampage', 'Rupture', 'SecondWind', 'SetupStrike', 'ShrugItOff', 'Spite', 'Stampede', 'Stoke', 'Stomp', 'StoneArmor', 'StrikeIronclad', 'SwordBoomerang', 'Taunt', 'TearAsunder', 'Thrash', 'Thunderclap', 'Tremble', 'TrueGrit', 'TwinStrike', 'Unmovable', 'Unrelenting', 'Uppercut', 'Vicious', 'Whirlwind', 'Peck', 'ToricToughness', 'GiantRock', 'ByrdSwoop', 'Finesse', 'NeowsFury', 'Abundance', 'DarkShackles', 'DramaticEntrance', 'Impatience', 'PanicButton', 'Panache', 'Shockwave', 'TheBomb', 'Volley', 'Production', 'Fasten', 'BeatDown', 'Bolas', 'UltimateStrike', 'UltimateDefend', 'Exterminate', 'Squash', 'Metamorphosis', 'Enlightenment', 'BrightestFlame', 'MightyWeapon', 'MightyShield', 'Relax', 'DingyDagger', 'FeedingFrenzy', 'Alignment', 'Arsenal', 'AstralPulse', 'BeatIntoShape', 'Begone', 'BigBang', 'BlackHole', 'Bombardment', 'Bulwark', 'BundleOfJoy', 'CelestialMight', 'Charge', 'ChildOfTheStars', 'CloakOfStars', 'CollisionCourse', 'Comet', 'Conqueror', 'Convergence', 'CosmicIndifference', 'CrashLanding', 'CrescentSpear', 'CrushUnder', 'DecisionsDecisions', 'DefendRegent', 'Devastate', 'DyingStar', 'FallingStar', 'ForegoneConclusion', 'Furnace', 'GammaBlast', 'GatherLight', 'Genesis', 'Glimmer', 'Glitterstream', 'Glow', 'Guards', 'GuidingStar', 'HeavenlyDrill', 'Hegemony', 'HeirloomHammer', 'HiddenCache', 'IAmInvincible', 'KinglyKick', 'KinglyPunch', 'KnockoutBlow', 'KnowThyPlace', 'LunarBlast', 'MakeItSo', 'ManifestAuthority', 'MeteorShower', 'MonarchsGaze', 'Monologue', 'NeutronAegis', 'Orbit', 'PaleBlueDot', 'Parry', 'ParticleWall', 'Patter', 'PhotonCut', 'PillarOfCreation', 'Prophesize', 'Quasar', 'Radiate', 'RefineBlade', 'Reflect', 'Resonance', 'RoyalGamble', 'Royalties', 'SeekingEdge', 'SevenStars', 'ShiningStrike', 'SolarStrike', 'SpectrumShift', 'SpoilsOfBattle', 'Stardust', 'StrikeRegent', 'SummonForth', 'Supermassive', 'SwordSage', 'Terraforming', 'TheSealedThrone', 'TheSmith', 'Tyranny', 'Venerate', 'VoidForm', 'WroughtInWar', 'Alchemize', 'Anointed', 'Automation', 'Calamity', 'Catastrophe', 'Discovery', 'Entropy', 'Equilibrium', 'EternalArmor', 'Fisticuffs', 'GoldAxe', 'HandOfGreed', 'HiddenGem', 'JackOfAllTrades', 'Jackpot', 'Mayhem', 'MindBlast', 'MyShinies', 'Nostalgia', 'Omnislice', 'PrepTime', 'Prolong', 'Prowess', 'Purity', 'Rend', 'Restlessness', 'RollingBoulder', 'Salvo', 'Scrawl', 'SecretTechnique', 'SecretWeapon', 'SeekerStrike', 'Splash', 'Stratagem', 'TheGambit', 'ThinkingAhead', 'ThrummingHatchet', 'MinionDiveBomb', 'MinionSacrifice', 'MinionStrike', 'SovereignBlade', 'Abrasive', 'Accelerant', 'Accuracy', 'Acrobatics', 'Adrenaline', 'Afterimage', 'Anticipate', 'Assassinate', 'Backflip', 'Backstab', 'BladeOfInk', 'BladeDance', 'Blur', 'BouncingFlask', 'BubbleBubble', 'BulletTime', 'Burst', 'CalculatedGamble', 'CloakAndDagger', 'CorrosiveWave', 'DaggerSpray', 'DaggerThrow', 'Dash', 'DeadlyPoison', 'DefendSilent', 'Deflect', 'DodgeAndRoll', 'EchoingSlash', 'Envenom', 'EscapePlan', 'Expertise', 'Expose', 'FanOfKnives', 'Finisher', 'Flechettes', 'FlickFlack', 'Sidestep', 'Footwork', 'GrandFinale', 'HandTrick', 'Haze', 'HiddenDaggers', 'InfiniteBlades', 'KnifeTrap', 'LeadingStrike', 'LegSweep', 'Malaise', 'MasterPlanner', 'MementoMori', 'Mirage', 'Murder', 'Neutralize', 'Nightmare', 'NoxiousFumes', 'Outbreak', 'PhantomBlades', 'PiercingWail', 'Pinpoint', 'PoisonedStab', 'Pounce', 'PreciseCut', 'Predator', 'Prepared', 'Reflex', 'Ricochet', 'SerpentForm', 'ShadowStep', 'Shadowmeld', 'Skewer', 'Slice', 'Snakebite', 'Speedster', 'StormOfSteel', 'Strangle', 'StrikeSilent', 'SuckerPunch', 'Suppress', 'Survivor', 'Tactician', 'TheHunt', 'ToolsOfTheTrade', 'Tracking', 'Untouchable', 'UpMySleeve', 'WellLaidPlans', 'WraithForm', 'Luminesce', 'Whistle', 'Apotheosis', 'Apparition', 'Maul', 'Clash', 'FlashOfSteel', 'MasterOfStrategy', 'Shiv']
combat_relics=['Akabeko', 'Anchor', 'ArtOfWar', 'BagOfMarbles', 'BagOfPreparation', 'BeatingRemnant', 'Bellows', 'BloodVial', 'BoomingConch', 'Bread', 'Brimstone', 'BronzeScales', 'BurningSticks', 'Candelabra', 'CaptainsWheel', 'CentennialPuzzle', 'Chandelier', 'CharonsAshes', 'ChemicalX', 'CloakClasp', 'DemonTongue', 'FestivePopper', 'GamePiece', 'GhostSeed', 'Gorget', 'GremlinHorn', 'HappyFlower', 'HornCleat', 'IceCream', 'IntimidatingHelmet', 'JossPaper', 'Kunai', 'Kusarigama', 'Lantern', 'LetterOpener', 'LizardTail', 'MercuryHourglass', 'MiniatureCannon', 'MummifiedHand', 'MysticLighter', 'Nunchaku', 'OddlySmoothStone', 'Orichalcum', 'OrnamentalFan', 'PaperPhrog', 'ParryingShield', 'PenNib', 'Pendulum', 'Permafrost', 'Pocketwatch', 'RainbowRing', 'RedMask', 'RedSkull', 'RingingTriangle', 'RippleBasin', 'RuinedHelmet', 'ScreamingFlagon', 'SelfFormingClay', 'Shuriken', 'SlingOfCourage', 'StoneCalendar', 'StoneCracker', 'StrikeDummy', 'SturdyClamp', 'TheAbacus', 'TungstenRod', 'TuningFork', 'UnceasingTop', 'UnsettlingLamp', 'Vajra', 'Vambrace', 'VexingPuzzlebox', 'Wuppy', 'HandDrill', 'TheBoot', 'ThrowingAxe', 'IronClub', 'MusicBox', 'JeweledMask', 'ForgottenSoul', 'MightyWings', 'RoyalPoison', 'BigMushroom', 'PaelsBlood', 'PaelsFlesh', 'PaelsTears', 'VeryHotCocoa', 'LostWisp', 'PollinousCore', 'BiiigHug', 'BlessedAntler', 'BrilliantScarf', 'Crossbow', 'DiamondDiadem', 'Fiddle', 'HelicalDart', 'NinjaScroll', 'PaelsLegion', 'PaperKrane', 'RadiantPearl', 'RingOfTheSnake', 'Sai', 'SneckoSkull', 'SpikedGauntlets', 'Tingsha', 'ToughBandages', 'TwistedFunnel', 'DivineRight', 'FencingManual', 'GalacticDust', 'LunarPastry', 'MiniRegent', 'OrangeDough', 'Regalite', 'VitruvianMinion']
def valid_relics(spec):
 if not spec:return True
 seen=set()
 for item in spec.split(","):
  key,sep,count=item.partition(":")
  if key not in combat_relics or key in seen:return False
  if sep and (key not in ("HappyFlower","TuningFork","PenNib","Pendulum","Nunchaku","JossPaper","Wuppy") or not re.fullmatch("[0-9]{1,3}",count)):return False
  seen.add(key)
 return True
def legal(key):
 m=re.fullmatch(r"([A-Za-z]+)(?:@(Sharp|Nimble|Swift|Sown|Slither|Sharp3|Swift1|RoyallyApproved|Adroit|Momentum|Glam|PerfectFit|Spiral|Steady))?(\+)?",key)
 return bool(m and m[1] in (upgrades if m[3] else cards))
def dev(action):
 if action=="dev,win,all":return True
 f=action.split(",")
 if len(f)<3 or f[0]!="dev":return False
 if f[1]=="add":return len(f)==3 and legal(f[2])
 if f[1] in ("up","down","delete"):return len(f)==3 and len(f[2])==1 and f[2].isdigit()
 return len(f)==4 and f[1] in ("hp","max","energy","stars","block","StrengthPower","DexterityPower","VulnerablePower","WeakPower","FrailPower","ArtifactPower","BarricadePower","DemonFormPower","PyrePower","ThornsPower","NoDrawPower") and f[2].isdigit() and len(f[2])==1 and f[3].isdigit() and len(f[3])<=4 and int(f[3])<=1000
proc=None
def stop():
 global proc
 if proc and proc.poll() is None:
  proc.kill()
  proc.wait()
 proc=None
def start():
 global proc,events
 stop()
 events=queue.Queue()
 proc=subprocess.Popen(["dotnet","CardCheck.exe","."],env=dict(os.environ,PORTRAIT="1"),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf8",errors="replace")
 def collect(p,q):
  with open('session.log','w',encoding='utf8') as f:
   for line in p.stdout:
    f.write(line);f.flush()
    if line.startswith("FRAME "):q.put(line[6:].strip())
   q.put(None)
 threading.Thread(target=collect,args=(proc,events),daemon=True).start()
slot=Path('battle075.json')
class Page(BaseHTTPRequestHandler):
 memory=b""
 def log_message(self,*args):pass
 def send(self,b,mime):
  self.send_response(200)
  self.send_header("Content-Type",mime+"; charset=utf-8")
  self.send_header("Cache-Control","no-store")
  self.send_header("Referrer-Policy","no-referrer")
  self.send_header("X-Frame-Options","DENY")
  self.send_header("Content-Length",str(len(b)))
  self.end_headers();self.wfile.write(b)
 original=b"0"
 asc=b"0"
 regentAsc=b"0"
 silentAsc=b"0"
 def do_GET(self):
  if self.path in (token+"/asc",token+"/silentAsc",token+"/regentAsc") and self.headers.get("Host")==host:
   pref=Path("regentAsc.txt" if self.path.endswith("/regentAsc") else "silentAsc.txt" if self.path.endswith("/silentAsc") else "ascension.txt")
   return self.send((Page.regentAsc if self.path.endswith("/regentAsc") else Page.silentAsc if self.path.endswith("/silentAsc") else Page.asc) if "--test" in sys.argv or not pref.exists() else pref.read_bytes()[:2],"text/plain")
  if self.path==token+"/original" and self.headers.get("Host")==host:
   pref=Path("original.txt")
   return self.send(Page.original if "--test" in sys.argv or not pref.exists() else pref.read_bytes()[:1],"text/plain")
  if self.path==token+"/resume" and self.headers.get("Host")==host:
   return self.send(Page.memory if "--test" in sys.argv else slot.read_bytes() if slot.exists() else b"","application/json")
  if self.path!=token or self.headers.get("Host")!=host:return self.send_error(404)
  self.send(Path("portrait.html").read_bytes(),"text/html")
 def do_POST(self):
  if self.path in (token+"/asc",token+"/silentAsc",token+"/regentAsc") and self.headers.get("Host")==host and self.headers.get("Origin")=="http://"+host:
   n=int(self.headers.get("Content-Length","0"))
   if n not in (1,2):return self.send_error(400)
   value=self.rfile.read(n)
   if not re.fullmatch(b"10|[0-9]",value):return self.send_error(400)
   if self.path.endswith("/regentAsc"):
    if "--test" not in sys.argv:Path("regentAsc.txt").write_bytes(value)
    Page.regentAsc=value
   elif self.path.endswith("/silentAsc"):
    if "--test" not in sys.argv:Path("silentAsc.txt").write_bytes(value)
    Page.silentAsc=value
   else:
    if "--test" not in sys.argv:Path("ascension.txt").write_bytes(value)
    Page.asc=value
   return self.send(b"","text/plain")
  if self.path==token+"/original" and self.headers.get("Origin")=="http://"+host and self.headers.get("Host")==host:
   if self.headers.get("Content-Length")!="1":return self.send_error(400)
   v=self.rfile.read(1)
   if v not in (b"0",b"1"):return self.send_error(400)
   if "--test" not in sys.argv:Path("original.txt").write_bytes(v)
   Page.original=v
   return self.send(b"","text/plain")
  if self.path==token+"/resume" and self.headers.get("Origin")=="http://"+host and self.headers.get("Host")==host:
   size=int(self.headers.get("Content-Length","0"))
   if not 0<=size<=262144:return self.send_error(400)
   Page.memory=self.rfile.read(size)
   if "--test" not in sys.argv:
    tmp=slot.with_suffix(".tmp")
    tmp.write_bytes(Page.memory);tmp.replace(slot)
   return self.send(b"","text/plain")
  if self.path!=token or self.headers.get("Origin")!="http://"+host or self.headers.get("Host")!=host:return self.send_error(403)
  n=int(self.headers.get("Content-Length","0"))
  if not 1<=n<=2500:return self.send_error(400)
  action=self.rfile.read(n).decode("ascii")
  if re.fullmatch(r"(map|hive|glory|underdocks)(?::(?:10|[0-9]))?",action):
   data=subprocess.run(["dotnet","CardCheck.exe",".",*action.split(":")],timeout=15,capture_output=True)
   if data.returncode:return self.send_error(500)
   return self.send(b"\n".join(x[5:] for x in data.stdout.splitlines() if x.startswith(b"NODE ")),"text/plain")
  if "|" in action:
   fields=action.split("|")
   if len(fields) not in (4,5,6,7,8,9,10) or (len(fields)==10 and not re.fullmatch(r"-1|[0-9]{1,8}",fields[9])) or (len(fields)>=9 and fields[8] not in ("Silent","Regent","Ironclad")) or (len(fields)>=7 and fields[6] not in map(str,range(11))) or (len(fields)>=8 and fields[7] not in map(str,range(11))) or (len(fields)>=6 and not re.fullmatch("[A-Z0-9]{8,24}",fields[5])) or (len(fields)>=5 and not valid_relics(fields[4])) or fields[0] not in encounters or not all(legal(v) for v in fields[1].split(",")) or not all(v.isdigit() and len(v)<=4 for v in fields[2:4]) or not 0<int(fields[2])<=int(fields[3])<=1000:return self.send_error(400)
   start()
   proc.stdin.write(action+"\n");proc.stdin.flush()
  elif (dev(action) or (re.fullmatch(r"potion,Draft,[A-Za-z0-9]+(?:\.[A-Za-z0-9]+){0,2},[01],[01]",action) and all(legal(k) for k in action.split(",")[2].split("."))) or re.fullmatch(r"end|pick(?:,[0-9]{1,3}){0,100}|pact,[0-9]{1,8},[0-9]{1,8}|replace,[0-9]{1,10}|potion,(?:(?:StrengthPower|block|energy|DexterityPower|ArtifactPower|Ambergris|GlowwaterPotion),[0-9]{1,4}|PotionShapedRock,[0-9]|(?:StarPotion|CosmicConcoction|KingsCourage|PoisonPotion|GhostInAJar|CunningPotion|DiscardFairy|BloodPotion|SoldiersStew|Ashwater|AttackPotion|BeetleJuice|BlessingOfTheForge|BlockPotion|BottledPotential|Clarity|ColorlessPotion|CureAll|DexterityPotion|DistilledChaos|DropletOfPrecognition|Duplicator|EnergyPotion|EntropicBrew|ExplosiveAmpoule|FairyInABottle|FirePotion|FlexPotion|Fortifier|FruitJuice|FyshOil|GamblersBrew|GigantificationPotion|HeartOfIron|LiquidBronze|LiquidMemories|LuckyTonic|MazalethsGift|OrobicAcid|PotionOfBinding|PowderedDemise|PowerPotion|RadiantTincture|RegenPotion|ShacklingPotion|ShipInABottle|SkillPotion|SneckoOil|SpeedPotion|StableSerum|StrengthPotion|SwiftPotion|TouchOfInsanity|VulnerablePotion|WeakPotion),[0-9]{1,3}(?:\.[0-9]{1,3}){0,9}),[01],[01]|[0-9],[0-9](?:,[0-9]{1,2}){0,3}",action)) and proc and proc.poll() is None:
   proc.stdin.write(action+"\n");proc.stdin.flush()
  else:return self.send_error(409)
  try:frame=events.get(timeout=10)
  except queue.Empty:frame=None
  if not frame:stop();return self.send_error(500)
  self.send(frame.encode(),"text/plain")
if __name__=="__main__":
 server=HTTPServer(("127.0.0.1",0),Page)
 host="127.0.0.1:"+str(server.server_port)
 token="/"+secrets.token_urlsafe(20)
 url="http://"+host+token
 print(url,flush=True)
 if "--test" not in sys.argv:webbrowser.open(url)
 try:server.serve_forever()
 finally:stop();server.server_close()

