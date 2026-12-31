using System;
using System.IO;
using System.Reflection;
using System.Linq;
using System.Collections;
using System.Collections.Generic;
using System.Threading.Tasks;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.TestSupport;
using MegaCrit.Sts2.Core.Entities.Cards;
using MegaCrit.Sts2.Core.Entities.CardRewardAlternatives;
sealed class PortraitChoice : ICardSelector {
 public CardModel[] Cards;
 public int Min,Max;
 TaskCompletionSource<IEnumerable<CardModel>> source;
 public Task<IEnumerable<CardModel>> GetSelectedCards(IEnumerable<CardModel> options,int min,int max){
  Cards=options.ToArray();Max=Math.Min(Cards.Length,max);Min=Math.Min(min,Max);
  if(Max==0||Min==Cards.Length)return Task.FromResult(Cards.AsEnumerable());
  source=new TaskCompletionSource<IEnumerable<CardModel>>();
  return source.Task;
 }
 public void Answer(string action){
  var ids=action.Split(',').Skip(1).Select(int.Parse).Distinct().ToArray();
  if(ids.Length<Min||ids.Length>Max||ids.Any(n=>n<0||n>=Cards.Length))throw new Exception("Invalid card choice");
  var current=source;source=null;
  current.SetResult(ids.Select(i=>Cards[i]).ToArray());
 }
 public CardRewardSelection GetSelectedCardReward(IReadOnlyList<CardCreationResult> cards,IReadOnlyList<CardRewardAlternative> alternatives){
  return new TestCardSelector().GetSelectedCardReward(cards,alternatives);
 }
}
class CardCheck {
 static Assembly game;
 static BindingFlags flags=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static;
 static Type T(string n){return game.GetType("MegaCrit.Sts2.Core."+n,true);}
 static MethodInfo Method(Type t,string n,int count){
  return t.GetMethods(flags).Single(x=>x.Name==n && x.GetParameters().Length==count);
 }
 static object Get(object o,string n){return o.GetType().GetProperty(n,flags).GetValue(o,null);}
 static object[] Defaults(MethodBase m){
  return m.GetParameters().Select(p=>p.HasDefaultValue?p.DefaultValue:(p.ParameterType.IsValueType?Activator.CreateInstance(p.ParameterType):null)).ToArray();
 }
 static bool Step(string label,Action work){
  Console.WriteLine("BEGIN "+label);Console.Out.Flush();
  try{work();Console.WriteLine("PASS "+label);return true;}
  catch(Exception ex){Exception e=ex.GetBaseException();Console.WriteLine("FAIL "+label+" "+e.GetType().Name+" "+e.Message);Console.WriteLine(e.StackTrace);return false;}
 }
 static void Check(object c,string field,int expected){
  decimal v=Convert.ToDecimal(Get(Get(Get(c,"DynamicVars"),field),"BaseValue"));
  Console.WriteLine(field+"="+v+" expected="+expected);
  if(v!=expected)throw new InvalidOperationException(field+" mismatch");
 }
 static void Card(string name,int cost,string field,int normal,int upgraded,bool db){
  Type kind=T("Models.Cards."+name);
  object c;
  if(db){
   object canonical=Method(T("Models.ModelDb"),"Card",0).MakeGenericMethod(kind).Invoke(null,null);
   c=Method(T("Models.CardModel"),"ToMutable",0).Invoke(canonical,null);
  }else c=Activator.CreateInstance(kind,true);
  if(Convert.ToInt32(T("Models.CardModel").GetProperty("CanonicalEnergyCost",flags).GetValue(c,null))!=cost)throw new Exception("cost mismatch");
  Check(c,field,normal);
  if(!db)return;
  Method(T("Models.CardModel"),"UpgradeInternal",1).Invoke(c,new object[]{false});
  Method(T("Models.CardModel"),"FinalizeUpgradeInternal",0).Invoke(c,null);
  Check(c,field,upgraded);
 }
 static object Call(string type,string method){
  return Method(T(type),method,0).Invoke(null,null);
 }
 static object Do(object obj,string name,params object[] args){
  var t=obj as Type??obj.GetType();
  Console.WriteLine("CALL "+t.Name+"."+name);
  var m=t.GetMethods(flags).Single(x=>x.Name==name&&!x.IsGenericMethod&&x.GetParameters().Length==args.Length);
  var result=m.Invoke(obj is Type?null:obj,args);
  var task=result as System.Threading.Tasks.Task;
  if(task!=null){
   if(!task.Wait(4000))throw new TimeoutException(name);
   if(task.GetType().GetProperty("Result")!=null)return Get(task,"Result");
  }
  return result;
 }
 static int Count(object pile){return ((IEnumerable)Get(pile,"Cards")).Cast<object>().Count();}
 static readonly HashSet<string> ArrowKeys=new HashSet<string>{"ArrowStab","FoolishShot","QuickShot","RainShot","TwinShot","BlossomShot","EpicRetrieval","HeavyShot","HobblingShot","RhythmStrike","TrickShot","WahBlast","Coda","DivineShot","MelodicShot","RepeatShot","SkyShot","ChoFirm","ChoReady","Nock","Recall","Brace","ChoLimbs","HarmonicShield","KiRest","SteadyCadence","Uproot","WhistlingArrows","Wrest","ShowOff","Quiver","SongPath","Tune","ViolentChord","Archery","Honing","LostLute","Lullaby","Motif","Yah","TheShot"};
 static readonly HashSet<string> OrbKeys=new HashSet<string>{"BallLightning","Barrage","ColdSnap","CompileDriver","Null","Refract","TeslaCoil","IceLance","MeteorStrike","Shatter","Coolheaded","Dualcast","LightningRod","Zap","Chaos","Chill","Darkness","Fusion","Glacier","Glasswork","ShadowShield","Synchronize","Tempest","Modded","MultiCast","Quadcast","Rainbow","Voltaic","BulkUp","Capacitor","Hailstorm","Loop","Storm","Thunder","ConsumingShadow","Coolant","Spinner","TrashToTreasure","TheMagician"};
 static string PowerList(object creature){
  return string.Join(",",((IEnumerable)Get(creature,"Powers")).Cast<object>().Select(p=>p.GetType().Name+":"+(p.GetType().Name=="OrbitPower"?(4-Convert.ToInt32(Get(p,"DisplayAmount")))%4:Get(p,"Amount"))));
 }
 static string PileNames(object pile){
  return string.Join(",",((IEnumerable)Get(pile,"Cards")).Cast<object>().Select(Key).OrderBy(n=>n));
 }
 static object Remove(object hand,object c){Do(hand,"RemoveInternal",c,true);return c;}
 static object[] Items(object obj,string k){return ((IEnumerable)Get(obj,k)).Cast<object>().ToArray();}
 static bool Dead(object o){return (bool)Get(o,"IsDead");}
 static string Effects(object o){return PowerList(o).Replace(",",";");}
 static string[] tideTable={
  "62 G10A8 A15 A6x2",
  "58 A11 W1A7 A16",
  "35 A8 G8 A10|31 G9 A10 A6",
  "88 A14 G15S2 A6x3",
  "83 V2 A17 G10A9 A12",
  "76 A5x3 W2 A19 G12A8",
  "103 S3 A21 A6x2 G14",
  "48 G10 A13 A7|36 A8 S3 A8",
  "39 A7 W1 A9|51 A5x2 A10 G12",
  "95 G16A8 A14 A9S2 A21",
  "77 A10 V1A7 A7x2",
  "43 A7 S2 G9A6|43 G8 A6x2 A9",
  "149 G18A10 V2 A21 A6x3 S4",
  "92 W1A7 A14 S3 A10x2|57 A10 A6 G10A7 V1",
  "169 S3 A5x3 G18A12 A25",
  "268 A16 G24S3 A7x3 V2 A22 G12A14",
  "138 A15 G16 A12 A6S3|132 G12 A14 W1A6 A7x2",
  "248 W2A9 A10x2 V1 A24 G25S4 A16"
 };
 static System.Collections.Generic.Dictionary<object,string[]> tide=new System.Collections.Generic.Dictionary<object,string[]>();
 static System.Collections.Generic.Dictionary<object,string> aliases=new System.Collections.Generic.Dictionary<object,string>();
 static object tideHero,tideRun;
 static int tideRound;
 static string TideAction(object f,object state,object choice){
  var pattern=tide[f];var move=pattern[(tideRound-1)%(pattern.Length-1)+1];
  var lines=new System.Collections.Generic.List<string>();
  var props=Enum.Parse(T("ValueProps.ValueProp"),"Move");
  foreach(System.Text.RegularExpressions.Match match in System.Text.RegularExpressions.Regex.Matches(move,"([AGSWV])([0-9]+)(?:x([0-9]+))?")){
   var code=match.Groups[1].Value;
   int n=int.Parse(match.Groups[2].Value),times=match.Groups[3].Success?int.Parse(match.Groups[3].Value):1;
   if(code=="A"){
    if(choice==null){
     var value=Method(T("Hooks.Hook"),"ModifyDamage",11).Invoke(null,new object[]{tideRun,state,tideHero,f,(decimal)n,props,null,null,Enum.Parse(T("Hooks.ModifyDamageHookType"),"All"),Enum.Parse(T("Entities.Cards.CardPreviewMode"),"Normal"),null});
     lines.Add("Attack:"+(Math.Max(0,(int)(decimal)value)*times)+":"+times);
    }else for(int h=0;h<times&&!Dead(f)&&!Dead(tideHero);h++)Do(T("Commands.CreatureCmd"),"Damage",choice,tideHero,(decimal)n,props,f,null,null);
   }else if(code=="G"){
    lines.Add("Defend:"+n);
    if(choice!=null)Do(f,"GainBlockInternal",(decimal)n);
   }else{
    bool self=code=="S";
    lines.Add((self?"Buff:":"Debuff:")+n);
    if(choice!=null){
     var type=T("Models.Powers."+(self?"StrengthPower":code=="W"?"WeakPower":"VulnerablePower"));
     var apply=T("Commands.PowerCmd").GetMethods(flags).Single(m=>m.Name=="Apply"&&m.IsGenericMethod&&m.GetParameters().Length==6&&m.GetParameters()[1].ParameterType.Name=="Creature");
     var task=(System.Threading.Tasks.Task)apply.MakeGenericMethod(type).Invoke(null,new object[]{choice,self?f:tideHero,(decimal)n,f,null,true});
     if(!task.Wait(4000))throw new TimeoutException("tide");
    }
   }
  }
  return string.Join(";",lines);
 }
 static string Intent(object foe,object state){
  if(tide.ContainsKey(foe))return TideAction(foe,state,null);
  if(Dead(foe))return "-";
  var move=Get(Get(foe,"Monster"),"NextMove");
  if(move==null)return "-";
  var lines=new System.Collections.Generic.List<string>();
  foreach(var it in Items(move,"Intents")){
   string name=Get(it,"IntentType").ToString();
   var m=it.GetType().GetMethods(flags).FirstOrDefault(z=>z.Name=="GetTotalDamage"&&z.GetParameters().Length==2);
   if(m!=null)name+=":"+m.Invoke(it,new object[]{Get(state,"PlayerCreatures"),foe});
   var count=it.GetType().GetProperty("CardCount",flags);
   if(count!=null)name+=":"+count.GetValue(it,null);
   var repeat=it.GetType().GetProperty("Repeats",flags);
   if(repeat!=null&&m!=null&&Convert.ToInt32(repeat.GetValue(it,null))>1)name+=":"+repeat.GetValue(it,null);
   if(!name.Contains(":")){
    var mob=Get(foe,"Monster").GetType().Name;
    var moveId=Get(move,"StateId").ToString();
    if(name=="Defend")name+=mob=="CrossbowRubyRaider"?":3":":5";
    else if(name=="Buff"){
     int value=mob=="BruteRubyRaider"?3:mob=="BygoneEffigy"?10:mob=="FuzzyWurmCrawler"?7:mob=="Fogmog"?1:mob=="CeremonialBeast"&&moveId=="STAMP_MOVE"?150:2;
     name+=":"+value;
    }
    else if(name.Contains("Debuff"))name+=mob=="SlitheringStrangler"||mob=="Mawler"?":3":mob=="Flyconid"||mob=="TrackerRubyRaider"?":2":mob=="ShrinkerBeetle"?":30%":":1";
   }
   lines.Add(name);
  }
  return string.Join(";",lines);
 }
 static string Foe(object f,object state){
  return string.Join("~",new object[]{aliases.ContainsKey(f)?aliases[f]:Get(f,"Monster").GetType().Name,Get(f,"CurrentHp"),Get(f,"MaxHp"),Get(f,"Block"),Effects(f),Intent(f,state)});
 }
 static object[] Enemies(object s){return Items(s,"Enemies").Where(f=>!Dead(f)||WaitingSubject(f)).ToArray();}
 static bool WaitingSubject(object f){return Get(f,"Monster").GetType().Name=="TestSubject"&&Items(f,"Powers").Any(p=>p.GetType().Name=="AdaptablePower");}
 static string Key(object c){var enc=Get(c,"Enchantment");var name=enc==null?"":enc.GetType().Name;
  if(name=="Sharp"&&Convert.ToInt32(Get(enc,"Amount"))==3)name="Sharp3";
  if(name=="Swift"&&Convert.ToInt32(Get(enc,"Amount"))==1)name="Swift1";
  return c.GetType().Name+(enc==null?"":"@"+name)+((bool)Get(c,"IsUpgraded")?"+":"");}
 static int Growth(object c){
  switch(c.GetType().Name){
   case "GeneticAlgorithm":return Convert.ToInt32(Get(c,"IncreasedBlock"));
   case "TheScythe":return Convert.ToInt32(Get(c,"IncreasedDamage"));
   case "ShowOff":return Convert.ToInt32(Get(c,"IncreasedAim"));
   default:return 0;
  }
 }
 static object Make(object state,object player,string key){
  var gain=System.Text.RegularExpressions.Regex.Match(key,@"~[0-9]+");
  if(gain.Success)key=key.Replace(gain.Value,"");
  var c=Method(state.GetType(),"CreateCard",1).MakeGenericMethod(T("Models.Cards."+key.TrimEnd('+').Split('@')[0])).Invoke(state,new object[]{player});
  if(key.EndsWith("+"))Upgrade(c);
  if(gain.Success)Do(c,c.GetType().Name=="ShowOff"?"IncreaseAim":"BuffFromPlay",int.Parse(gain.Value.Substring(1)));
  if(key.Contains("@")){
   var name=key.TrimEnd('+').Split('@')[1];
   var level=name=="Sharp3"?3m:name=="Momentum"?5m:name=="Sharp"||name=="Nimble"||name=="Swift"?2m:1m;
   if(name=="Sharp3")name="Sharp";if(name=="Swift1")name="Swift";
   var model=Method(T("Models.ModelDb"),"Enchantment",0).MakeGenericMethod(T("Models.Enchantments."+name)).Invoke(null,null);
   var enchant=Do(model,"ToMutable");
   Do(c,"EnchantInternal",enchant,level);
   if(name=="SoulsPower")Do(enchant,"OnEnchant");
   if(name=="Adroit")Do(enchant,"RecalculateValues");
  }
  return c;
 }
 static void Upgrade(object c){
  if((int)Get(c,"CurrentUpgradeLevel")>=(int)Get(c,"MaxUpgradeLevel"))return;
  var cl=T("Models.CardModel");
  Method(cl,"UpgradeInternal",1).Invoke(c,new object[]{false});
  Method(cl,"FinalizeUpgradeInternal",0).Invoke(c,null);
 }
 static int Energy(object hero){
  return 3+Items(hero,"Powers").Where(x=>x.GetType().Name=="PyrePower").Sum(x=>Convert.ToInt32(Get(x,"Amount")));
 }
 static string Preview(object card,object hero,object[] foes,object state,object run){
  var vars=Get(card,"DynamicVars");
  var hook=T("Hooks.Hook");
  var pieces=new System.Collections.Generic.List<string>();
  foreach(var v in (IEnumerable)vars){
   var key=Get(v,"Key").ToString();
   if(key!="Damage"&&key!="Block"&&key!="CalculatedDamage")continue;
   var dyn=Get(v,"Value");var amount=Get(dyn,"BaseValue");var props=Get(dyn,"Props");
   if(key=="Block"){
    var value=Method(hook,"ModifyBlock",7).Invoke(null,new object[]{state,hero,amount,props,card,null,null});
    pieces.Add("B:"+amount+":"+Math.Max(0,(int)(decimal)value));continue;
   }
   var mod=Method(hook,"ModifyDamage",11);
   var all=Enum.Parse(T("Hooks.ModifyDamageHookType"),"All");
   var normal=Enum.Parse(T("Entities.Cards.CardPreviewMode"),"Normal");
   var vals=foes.Concat(new object[]{null}).Select(f=>Math.Max(0,(int)(decimal)mod.Invoke(null,new object[]{run,state,f,hero,key=="CalculatedDamage"?Do(dyn,"Calculate",f):amount,props,card,null,all,normal,null})));
   pieces.Insert(0,"D:"+amount+":"+string.Join(":",vals));
  }
  return pieces.Count==0?"-":string.Join(";",pieces);
 }
 static void Edit(string command,object state,object player,object pcs,object choice,object hero,object[] foes,object hand){
  var f=command.Split(',');var op=f[1];
  if(op=="add"){if(Count(hand)<10)Do(hand,"AddInternal",Make(state,player,f[2]),-1,true);return;}
  if(op=="delete"||op=="up"||op=="down"){
   int i=int.Parse(f[2]);if(i>=Count(hand))return;
   var card=Items(hand,"Cards")[i];
   if(op=="delete")Remove(hand,card);
   else if(op=="up")Upgrade(card);
   else if((bool)Get(card,"IsUpgraded")){
    var plain=Make(state,player,Key(card).TrimEnd('+'));
    Remove(hand,card);Do(hand,"AddInternal",plain,i,true);
   }
   return;
  }
  int num=int.Parse(f[2]);if(num>foes.Length)return;
  var subject=num==0?hero:foes[num-1];
  int value=int.Parse(f[3]);
  if(op=="hp"){Do(subject,"SetCurrentHpInternal",(decimal)Math.Min((int)Get(subject,"MaxHp"),Math.Max(1,value)));return;}
  if(op=="max"){
   int hp=(int)Get(subject,"CurrentHp");
   Do(subject,"SetMaxHpInternal",(decimal)Math.Max(1,value));
   Do(subject,"SetCurrentHpInternal",(decimal)Math.Min(hp,Math.Max(1,value)));return;
  }
  if(op=="stars"){Do(pcs,"set_Stars",value);return;}
  if(op=="energy"){Do(pcs,"set_Energy",value);return;}
  if(op=="block"){
   int diff=value-(int)Get(subject,"Block");
   if(diff!=0)Do(subject,diff>0?"GainBlockInternal":"LoseBlockInternal",(decimal)Math.Abs(diff));return;
  }
  var power=T("Models.Powers."+op);
  var prev=Items(subject,"Powers").FirstOrDefault(p=>p.GetType()==power);
  if(prev!=null)Do(T("Commands.PowerCmd"),"Remove",prev);
  if(value==0)return;
  var apply=T("Commands.PowerCmd").GetMethods(flags).Single(m=>m.Name=="Apply"&&m.IsGenericMethod&&m.GetParameters().Length==6&&m.GetParameters()[1].ParameterType.Name=="Creature");
  var task=(System.Threading.Tasks.Task)apply.MakeGenericMethod(power).Invoke(null,new object[]{choice,subject,(decimal)value,hero,null,true});
  if(!task.Wait(4000))throw new TimeoutException("power");
 }
 static string Snapshot(object creature){
  return Get(creature,"CurrentHp")+"~"+Get(creature,"Block")+"~"+Effects(creature);
 }
 static string[] opening;
 static object NewBattle(MethodInfo method,string line){
  opening=line.Split('|');
  var args=Defaults(method);
  if(opening.Length>5)args[6]=opening[5];
  int level=opening.Length>6?int.Parse(opening[6]):0;
  args[5]=level;
  var run=method.Invoke(null,args);
  SetDifficulty(run,level);
  return run;
 }
 static void SetDifficulty(object run,int level){
  var rm=Call("Runs.RunManager","get_Instance");
  var manager=Activator.CreateInstance(T("Entities.Ascension.AscensionManager"),new object[]{Get(run,"GameMode"),level});
  rm.GetType().GetField("<AscensionManager>k__BackingField",flags).SetValue(rm,manager);
  rm.GetType().GetField("<State>k__BackingField",flags).SetValue(rm,level>0?run:null);
 }
 static System.Collections.Generic.Queue<System.Threading.Tasks.TaskCompletionSource<System.Collections.Generic.IEnumerable<int>>> QueueChoices(object selector){
     var pendingChoices=new System.Collections.Generic.Queue<System.Threading.Tasks.TaskCompletionSource<System.Collections.Generic.IEnumerable<int>>>();
     var queue=selector.GetType().GetField("_indicesToSelectTaskQueue",flags).GetValue(selector);
     for(int n=0;n<6;n++){
      var source=new System.Threading.Tasks.TaskCompletionSource<System.Collections.Generic.IEnumerable<int>>();
      pendingChoices.Enqueue(source);Do(queue,"Enqueue",source);
     }
     return pendingChoices;
 }
 static void Battle(object run){
  var sm=T("Saves.SaveManager");
  var mock=System.Runtime.Serialization.FormatterServices.GetUninitializedObject(sm);
  var field=sm.GetField("_prefsSaveManager",flags);
  var prefs=System.Runtime.Serialization.FormatterServices.GetUninitializedObject(field.FieldType);
  field.FieldType.GetField("<Prefs>k__BackingField",flags).SetValue(prefs,Activator.CreateInstance(T("Saves.PrefsSave")));
  field.SetValue(mock,prefs);
  var progressField=sm.GetField("_progressSaveManager",flags);
  var progressManager=System.Runtime.Serialization.FormatterServices.GetUninitializedObject(progressField.FieldType);
  Do(progressManager,"set_Progress",Activator.CreateInstance(T("Saves.ProgressState")));
  progressField.SetValue(mock,progressManager);
  Do(sm,"MockInstanceForTesting",mock);
  string[] config=opening;
  var role=config.Length>8?config[8]:"Ironclad";
  if(!new[]{"Ironclad","Silent","Regent","Defect","Necrobinder","Fool"}.Contains(role))throw new Exception("Unknown role");
  bool interactiveRole=role!="Ironclad"&&role!="Silent";
  bool silent=config.Length>8&&config[8]=="Silent";
  var player=Items(run,"Players").First();
  player.GetType().GetField("<Character>k__BackingField",flags).SetValue(player,Method(T("Models.ModelDb"),"Character",0).MakeGenericMethod(T("Models.Characters."+role)).Invoke(null,null));
  player.GetType().GetField("<UnlockState>k__BackingField",flags).SetValue(player,T("Unlocks.UnlockState").GetField("all",flags).GetValue(null));
  Do(player,"set_BaseOrbSlotCount",Get(Get(player,"Character"),"BaseOrbSlotCount"));
  var rm=Call("Runs.RunManager","get_Instance");
  Do(rm,"set_CardSelectorStack",Activator.CreateInstance(T("CardSelection.CardSelectorStack"),flags,null,new object[]{run},null));
  var selector=Activator.CreateInstance(T("TestSupport.TestCardSelector"));
  var selection=(IDisposable)Do(T("CardSelection.CardSelectorStack"),"SetTestSelector",selector);
  Action resetSelector=delegate{
   selection.Dispose();selector=Activator.CreateInstance(T("TestSupport.TestCardSelector"));
   selection=(IDisposable)Do(T("CardSelection.CardSelectorStack"),"SetTestSelector",selector);
  };
  var choose=selector.GetType().GetMethods(flags).Single(x=>x.Name=="PrepareToSelect"&&x.ToString().Contains("Int32"));
  
  Do(T("Context.LocalContext"),"set_NetId",Get(player,"NetId"));
  var ctor=T("Combat.CombatState").GetConstructors(flags).Single(x=>x.GetParameters().Length==6);
  var args=Defaults(ctor);args[1]=run;
  tide.Clear();aliases.Clear();
  var recipe=config[0].StartsWith("Tide")?tideTable[int.Parse(config[0].Substring(4))].Split('|'):null;
  var template=recipe==null?config[0]:recipe.Length==1?"NibbitsWeak":"NibbitsNormal";
  var encounter=Do(Method(T("Models.ModelDb"),"Encounter",0).MakeGenericMethod(T("Models.Encounters."+template)).Invoke(null,null),"ToMutable");
  Do(encounter,"GenerateMonstersWithSlots",run);args[0]=encounter;
  var state=ctor.Invoke(args);
  Do(state,"AddPlayer",player);

  var side=Enum.Parse(Method(state.GetType(),"CreateCreature",3).GetParameters()[1].ParameterType,"Enemy");
  foreach(var pair in Items(encounter,"MonstersWithSlots")){
   var monster=pair.GetType().GetField("Item1").GetValue(pair);
   var slot=pair.GetType().GetField("Item2").GetValue(pair);
   var f=Do(state,"CreateCreature",(bool)Get(monster,"IsMutable")?monster:Do(monster,"ToMutable"),side,slot);
   Do(state,"AddCreature",f);
  }
  var cm=Call("Combat.CombatManager","get_Instance");
  Do(cm,"SetUpCombat",state);
  var pcs=Get(player,"PlayerCombatState");
  Do(cm.GetType().GetField("_turnState",flags).GetValue(cm),"set_IsInProgress",true);
  var choice=Activator.CreateInstance(T("GameActions.Multiplayer.ThrowingPlayerChoiceContext"));
  var draw=Get(pcs,"DrawPile");var hand=Get(pcs,"Hand");var discard=Get(pcs,"DiscardPile");
  var orbs=Get(pcs,"OrbQueue");
  if((int)Get(orbs,"Capacity")==0)Do(orbs,"set_Capacity",1);
  if(Items(pcs,"Arrows").Length==0)Do(pcs,"GainArrow");
  var hero=Get(player,"Creature");
  bool showOrb=false,showArrow=false;
  Func<string> mechanics=delegate{
   var parts=new List<string>();
   if(role=="Necrobinder"){
    var pet=Get(player,"Osty");
    parts.Add("Osty:"+(pet==null?"0":Get(pet,"CurrentHp").ToString()));
   }
   if(role=="Defect"||Items(orbs,"Orbs").Length>0||(int)Get(orbs,"Capacity")>1||showOrb)parts.Add("Orbs:"+Get(orbs,"Capacity")+":"+string.Join(",",Items(orbs,"Orbs").Select(o=>o.GetType().Name+"~"+Get(o,"PassiveVal")+"~"+Get(o,"EvokeVal"))));
   if(role=="Fool"||showArrow||Items(pcs,"Arrows").Length>1||(int)Get(pcs,"AvailableArrowCount")==0)parts.Add("Arrows:"+Get(pcs,"AvailableArrowCount")+":"+Items(pcs,"Arrows").Length+":"+string.Join(",",new[]{"Wah","Cho","Ki"}.Where(k=>(bool)Do(T("Commands.MelodyCmd"),"Has"+k+"Melody",player))));
   return string.Join("/",parts);
  };
  int sealGold=config.Length>9?int.Parse(config[9]):-1;
  int fairyCount=config.Length>7?int.Parse(config[7]):0;
  Func<string,object> bottle=k=>Do(Method(T("Models.ModelDb"),"Potion",0).MakeGenericMethod(T("Models.Potions."+k)).Invoke(null,null),"ToMutable");
  var knownFairies=new HashSet<object>();
  Do(player,"SetMaxPotionCountInternal",10);
  if(fairyCount>0){

   for(int q=0;q<fairyCount;q++){var fairy=bottle("FairyInABottle");knownFairies.Add(fairy);Do(player,"AddPotionInternal",fairy,q,true);}
  }
  Do(hero,"SetMaxHpInternal",decimal.Parse(config[3]));
  Do(hero,"SetCurrentHpInternal",decimal.Parse(config[2]));
  foreach(var f in Enemies(state))Do(f,"AfterAddedToRoom");
  // The original SoulNexus death handler only plays Spine on a Godot scene node.
    foreach(var enemy in Enemies(state)){
     var model=Get(enemy,"Monster");
     if(model.GetType().Name!="SoulNexus")continue;
     var died=enemy.GetType().GetEvent("Died",flags);
     died.RemoveEventHandler(enemy,Method(model.GetType(),"AfterDeath",1).CreateDelegate(died.EventHandlerType,model));
    }
  if(recipe!=null){
   tideHero=hero;tideRun=run;
   foreach(var f in Enemies(state)){
    int i=tide.Count;var parts=recipe[i].Split(' ');tide.Add(f,parts);aliases.Add(f,config[0]+"_"+i);
    Do(f,"SetMaxHpInternal",decimal.Parse(parts[0]));Do(f,"SetCurrentHpInternal",decimal.Parse(parts[0]));
   }
  }
  var growingCards=new Dictionary<int,object>();
  int deckIndex=0,stolen=-1;bool fled=false;
  var originals=new Dictionary<object,int>();
  Func<object,int> priority=delegate(object c){
   var rarity=Get(c,"Rarity").ToString();
   if(Key(c).Contains("@"))return 3;
   switch(rarity){case "Uncommon":return 0;case "Common":case "Event":case "Rare":return 1;case "Basic":case "Quest":return 2;case "Ancient":return 3;default:return 4;}
  };
  foreach(string k in config[1].Split(',')){
   var c=Make(state,player,k);
   if(new[]{"TheScythe","ShowOff","GeneticAlgorithm"}.Contains(c.GetType().Name))growingCards.Add(deckIndex,c);
   if(k!="Dazed")originals[c]=deckIndex;
   deckIndex++;
   Do(draw,"AddInternal",c,-1,true);
  }
  var hook=T("Hooks.Hook");
  var relics=new System.Collections.Generic.List<object>();
  var tracked=new System.Collections.Generic.Dictionary<object,FieldInfo>();
  Func<string> allies=delegate{
   var companions=Items(pcs,"Pets").ToList();
   var entries=new List<string>();
   foreach(var friend in companions){
    string kind=Get(friend,"Monster").GetType().Name;
    entries.Add(kind+"~"+Get(friend,"CurrentHp")+"~"+Get(friend,"MaxHp")+"~"+Get(friend,"Block")+"~"+PowerList(friend).Replace(",",";"));
   }
   var soldier=relics.FirstOrDefault(x=>x.GetType().Name=="PaelsLegion");
   if(soldier!=null)entries.Add("Soldier~"+Get(soldier,"Cooldown"));
   return string.Join(",",entries);
  };
  var room=Activator.CreateInstance(T("Rooms.CombatRoom"),flags,null,new object[]{state},null);
  Do(run,"PushRoom",room);
  if(config.Length>4)foreach(string spec in config[4].Split(new[]{','},StringSplitOptions.RemoveEmptyEntries)){
   var kv=spec.Split(':');
   var model=Method(T("Models.ModelDb"),"Relic",0).MakeGenericMethod(T("Models.Relics."+kv[0])).Invoke(null,null);
   var relic=Do(model,"ToMutable");
   Do(player,"AddRelicInternal",relic,-1,true);
   relics.Add(relic);
   if(kv[0]=="Byrdpip"&&kv.Length==2){
    Do(relic,"set_SwoopsPlayed",int.Parse(kv[1]));
    tracked[relic]=relic.GetType().GetField("_swoopsPlayed",flags);
   }else if(kv[0]=="Wuppy"&&kv.Length>=2){
    int wh=int.Parse(kv[1]);Do(relic,"set_MaxHp",kv.Length>2?int.Parse(kv[2]):wh<=30?30:60);Do(relic,"set_CurrentHp",wh);
    tracked[relic]=relic.GetType().GetField("_currentHp",flags);
   }else if(kv.Length==2){
    var fieldX=relic.GetType().GetFields(flags).First(f=>new[]{"_turnsSeen","_attacksPlayed","_cardsExhausted","_skillsPlayed"}.Contains(f.Name));
    fieldX.SetValue(relic,Convert.ChangeType(kv[1],fieldX.FieldType));tracked[relic]=fieldX;
   }
  }
  if(relics.Count>0){
   Do(hook,"AfterRoomEntered",run,room);
   Do(hook,"BeforeCombatStart",run,state);
  }
  var cardsCmd=T("Commands.CardPileCmd");
  int shuffles=0;
  string last="START",openingUpgrades="";
  var initialKeys=config[1].Split(',');
  var moves=new System.Collections.Generic.List<string>();
  var history=Get(cm,"History");
  var ids=new System.Collections.Generic.Dictionary<object,int>();
  Func<object,string> serial=c=>{if(!ids.ContainsKey(c))ids[c]=ids.Count+1;return ids[c].ToString();};
  Func<object,string> token=c=>Key(c)+":"+serial(c);
  int cursor=0;
  var trace=new System.Collections.Generic.List<string>();
  Action capture=delegate{
   var entries=Items(history,"Entries");
   for(;cursor<entries.Length;cursor++){
    var entry=entries[cursor];
    var kind=entry.GetType().Name;
    if(kind=="BlockGainedEntry")trace.Add("block:"+Get(Get(entry,"Receiver"),"CombatId")+":"+Get(entry,"Amount"));
    else if(kind=="EnergySpentEntry")trace.Add("energy:"+Get(entry,"Amount"));
    else if(kind=="DamageReceivedEntry"){
     var d=Get(entry,"Result");
     trace.Add("hit:"+Get(Get(entry,"Receiver"),"CombatId")+":"+Get(d,"BlockedDamage")+":"+Get(d,"UnblockedDamage"));
    }else if(kind=="CardPlayStartedEntry"){
     var play=Get(entry,"CardPlay");
     var target=Get(play,"Target");
     trace.Add("play:"+token(Get(play,"Card"))+":"+((bool)Get(play,"IsAutoPlay")?"1":"0")+":"+(target==null?"":Get(target,"CombatId").ToString()));
    }else if(kind=="CardPlayFinishedEntry"){
     var play=Get(entry,"CardPlay");
     trace.Add("finish:"+token(Get(play,"Card"))+":"+Get(play,"ResultPile")+":"+((bool)Get(play,"IsLastInSeries")?"1":"0"));
    }else if(kind=="CardGeneratedEntry"){
     trace.Add("born:"+token(Get(entry,"Card")));
    }else if(kind=="PowerReceivedEntry"){
     var power=Get(entry,"Power");
     var owner=Get(entry,"Actor");
     if(owner!=null && owner.GetType().GetProperty("CombatId",flags)!=null)
      trace.Add("status:"+Get(owner,"CombatId")+":"+power.GetType().Name+":"+Get(entry,"Amount"));
    }else if(kind=="CardDrawnEntry"||kind=="CardExhaustedEntry"||kind=="CardDiscardedEntry"){
     trace.Add((kind=="CardDrawnEntry"?"draw":kind=="CardExhaustedEntry"?"burn":"drop")+":"+token(Get(entry,"Card")));
    }
   }
  };
  // Only attacks played while this copy was in hand reduce its cost.
  Func<object[]> stomps=()=>new[]{hand,draw,discard,Get(pcs,"ExhaustPile")}.SelectMany(p=>Items(p,"Cards")).Where(c=>c.GetType().Name=="Stomp").ToArray();
  var held=new System.Collections.Generic.HashSet<object>();
  int checkedPlays=0;
  bool extra=false,trainingExpired=false;
  for(int j=1;j<201;j++){
   tideRound=j;int temporary=0;
   if(Dead(hero)){capture();Console.WriteLine("FRAME "+j+"|loss|0|"+Get(hero,"MaxHp")+"|0|0||||||0|0|0||REPLY:0|||3|"+string.Join("/",moves)+"|||||"+string.Join("/",trace)+"|"+Get(hero,"CombatId"));return;}
   if(j>1)foreach(var c in new[]{hand,draw,discard,Get(pcs,"ExhaustPile")}.SelectMany(p=>Items(p,"Cards")))Do(c,"EndOfTurnCleanup");
   held.Clear();checkedPlays=Items(history,"Entries").Length;
   Do(state,"set_RoundNumber",j);
   if(j>1)Do(pcs,"IncrementTurnNumber");
   Do(state,"set_CurrentSide",Get(hero,"Side"));
   int carry=j>1&&relics.Any(o=>o.GetType().Name=="IceCream")?(int)Get(pcs,"Energy"):0;
   int capacity=Energy(hero)-Items(hero,"Powers").Where(p=>p.GetType().Name=="WasteAwayPower").Sum(p=>Convert.ToInt32(Get(p,"Amount")))+relics.Count(r=>r.GetType().Name=="WhisperingEarring"||r.GetType().Name=="BlessedAntler"||r.GetType().Name=="SpikedGauntlets");
   if(j>=3&&relics.Any(o=>o.GetType().Name=="PaelsFlesh"))capacity++;
   if(relics.Any(o=>o.GetType().Name=="Bread"))capacity+=j==1?0:1;
   int bonus=sealGold>=3?1:0;
   sealGold-=bonus*3;
   Do(pcs,"set_Energy",capacity+carry+bonus);
   Do(hook,"AfterEnergyReset",state,player);
   

   Do(hero,"BeforeTurnStart",Get(hero,"Side"));
   Do(hook,"BeforeSideTurnStart",state,Get(hero,"Side"),Get(state,"PlayerCreatures"));
   Do(hero,"AfterTurnStart",Get(hero,"Side"));
   if(relics.Count>0)Do(hook,"AfterBlockCleared",state,hero);
   Do(hook,"AfterSideTurnStart",state,Get(hero,"Side"),Get(state,"PlayerCreatures"));
   if(Items(orbs,"Orbs").Length>0)Do(orbs,"AfterTurnStart",choice);
   foreach(var f in Enemies(state)){
    Method(T("Models.MonsterModel"),"set_SpawnedThisTurn",1).Invoke(Get(f,"Monster"),new object[]{false});
    Do(f,"PrepareForNextTurn",Get(state,"PlayerCreatures"),true);
   }
   capture();
   trace.Add("turn:"+Get(pcs,"Energy")+":"+Get(hero,"Block")+":"+j);
   int drawCount=5;
   if(relics.Count>0||silent||interactiveRole||Items(hero,"Powers").Any(p=>p.GetType().Name=="ClarityPower"||p.GetType().Name=="MindRotPower")){
    if(interactiveRole){
     var interactive=new PortraitChoice();
     selection.Dispose();
     selection=(IDisposable)Do(T("CardSelection.CardSelectorStack"),"SetTestSelector",interactive);
     var actionTask=(Task)Method(hook,"BeforeHandDraw",3).Invoke(null,new object[]{state,player,choice});
     while(!actionTask.IsCompleted){
      if(interactive.Cards==null)throw new Exception("Unexpected wait for selection");
      Console.WriteLine("FRAME "+"PICK|"+"ForegoneConclusion"+"|"+interactive.Min+"|"+string.Join(",",interactive.Cards.Select(c=>Key(c)))+"|"+interactive.Max);
      Console.Out.Flush();
      interactive.Answer(Console.ReadLine());
     }
     actionTask.GetAwaiter().GetResult();resetSelector();
    }else Do(hook,"BeforeHandDraw",state,player,choice);
    var drawArgs=new object[]{state,player,5m,null};
    drawCount=(int)(decimal)Method(hook,"ModifyHandDraw",4).Invoke(null,drawArgs);
    Do(hook,"AfterModifyingHandDraw",state,drawArgs[3]);
   }
   for(int i=0;i<drawCount&&Count(hand)<10&&!Dead(hero);i++){
    if(Count(draw)==0){
     if(Count(discard)==0)break;
     capture();trace.Add("shuffle");
     Do(cardsCmd,"Shuffle",choice,player);shuffles++;
    }
    Do(cardsCmd,"Draw",choice,1m,player,true);
   }
   if(j==1&&relics.Any(r=>r.GetType().Name=="StoneCracker"))openingUpgrades=string.Join(",",originals.Where(pair=>Key(pair.Key).EndsWith("+")&&!initialKeys[pair.Value].EndsWith("+")).Select(pair=>Key(pair.Key)));
   // Selection pauses and final results must use the same wire format on desktop and WebAssembly.
   Func<object[],object[],string,object[],string> encodeFrame=(activeHand,targets,outcome,generated)=>
    string.Join("|",new object[]{j,outcome,Get(hero,"CurrentHp"),Get(hero,"MaxHp"),Get(hero,"Block"),Get(pcs,"Energy"),PowerList(hero),string.Join(",",activeHand.Select(Key)),PileNames(draw),string.Join(",",Items(discard,"Cards").Select(Key)),string.Join(",",Items(Get(pcs,"ExhaustPile"),"Cards").Select(Key)),shuffles,0,0,string.Join(",",targets.Select(f=>Foe(f,state))),last,string.Join(",",activeHand.Select(c=>(bool)Do(c,"CanPlay")?"1":"0")),string.Join(",",activeHand.Select(c=>Preview(c,hero,targets,state,run))),capacity,string.Join("/",moves),string.Join(",",activeHand.Select(c=>(bool)Get(c,"HasEnergyCostX")?"X":Do(Get(c,"EnergyCost"),"GetResolved").ToString())),string.Join(",",tracked.Select(t=>t.Key.GetType().Name+":"+t.Value.GetValue(t.Key))),string.Join(",",targets.Select(f=>Get(f,"CombatId"))),string.Join(",",relics.Where(r=>r.GetType().Name=="LizardTail"&&(bool)Get(r,"WasUsed")).Select(r=>r.GetType().Name)),string.Join("/",trace),Get(hero,"CombatId"),string.Join(",",activeHand.Select(serial)),string.Join(",",activeHand.Select(c=>(bool)Get(c,"ShouldGlowGold")?"1":"0")),string.Join(",",new[]{hand,draw,discard,Get(pcs,"ExhaustPile")}.SelectMany(pile=>Items(pile,"Cards")).Select(token)),Items(player,"Potions").Count(x=>x!=null&&x.GetType().Name=="FairyInABottle"),sealGold,Get(pcs,"Stars"),string.Join(",",activeHand.Select(c=>(bool)Get(c,"HasStarCostX")?"X":Do(c,"GetStarCostWithModifiers").ToString())),mechanics(),string.Join(",",growingCards.Select(pair=>pair.Key+":"+Growth(pair.Value))),allies(),string.Join(",",generated.Select(x=>x.GetType().Name)),targets.Length>0&&Get(targets[0],"Monster").GetType().Name=="TestSubject"?Get(Get(targets[0],"Monster"),"Respawns"):0,stolen,fled?1:0,openingUpgrades});
   Func<string> selectionFrame=delegate{
    capture();var cards=Items(hand,"Cards");var foes=Enemies(state);
    var display=encodeFrame(cards,foes,"play",new object[0]);
    trace.Clear();moves.Clear();return display;
   };
   var toolsPower=Items(hero,"Powers").FirstOrDefault(p=>p.GetType().Name=="ToolsOfTheTradePower");
   if(interactiveRole||Items(hero,"Powers").Any(p=>p.GetType().Name=="TyrannyPower")){
     var interactive=new PortraitChoice();
     selection.Dispose();
     selection=(IDisposable)Do(T("CardSelection.CardSelectorStack"),"SetTestSelector",interactive);
     var actionTask=(Task)Method(hook,"AfterPlayerTurnStart",3).Invoke(null,new object[]{state,choice,player});
     while(!actionTask.IsCompleted){
      if(interactive.Cards==null)throw new Exception("Unexpected wait for selection");
      Console.WriteLine("FRAME "+"PICK|"+(toolsPower!=null&&!Items(hero,"Powers").Any(p=>p.GetType().Name=="TyrannyPower")?"ToolsOfTheTrade":"Tyranny")+"|"+interactive.Min+"|"+string.Join(",",interactive.Cards.Select(c=>Key(c)))+"|"+interactive.Max+"|"+selectionFrame());
      Console.Out.Flush();
      interactive.Answer(Console.ReadLine());
     }
     actionTask.GetAwaiter().GetResult();resetSelector();
    }else if(toolsPower==null)Do(hook,"AfterPlayerTurnStart",state,choice,player);
   else{
    resetSelector();
    var toolsChoices=QueueChoices(selector);
    var startTask=(System.Threading.Tasks.Task)Method(hook,"AfterPlayerTurnStart",3).Invoke(null,new object[]{state,choice,player});
    if(!startTask.IsCompleted){
     var turnHand=Items(hand,"Cards");
     int amount=Math.Min(turnHand.Length,Convert.ToInt32(Get(toolsPower,"Amount")));
     Console.WriteLine("FRAME "+"PICK|ToolsOfTheTrade|"+amount+"|"+string.Join(",",turnHand.Select(Key))+"|"+amount+"|"+selectionFrame());
     Console.Out.Flush();
     var response=Console.ReadLine();
     var indices=response.Split(',').Skip(1).Select(int.Parse).Distinct().ToArray();
     if(indices.Length!=amount||indices.Any(n=>n<0||n>=turnHand.Length))throw new Exception("Invalid discard");
     toolsChoices.Dequeue().SetResult(indices);
    }
    startTask.GetAwaiter().GetResult();resetSelector();
   }
   if(j>1)foreach(var lesson in relics.Where(r=>r.GetType().Name=="HistoryCourse"))Do(lesson,"AfterAutoPrePlayPhaseEntered",choice,player);
   publishFrame:
   while(true){
    var cards=Items(hand,"Cards");
    foreach(var c in cards){
     var mechanicKey=c.GetType().Name;
     showArrow|=ArrowKeys.Contains(mechanicKey);
     showOrb|=OrbKeys.Contains(mechanicKey);
    }
    var records=Items(history,"Entries");
    var copies=stomps();
    for(;checkedPlays<records.Length;checkedPlays++){
     var record=records[checkedPlays];
     if(record.GetType().Name=="CardDrawnEntry")held.Add(Get(record,"Card"));
     if(record.GetType().Name=="CardPlayStartedEntry"){
      var played=Get(Get(record,"CardPlay"),"Card");held.Remove(played);
      if(Get(played,"Type").ToString()=="Attack")foreach(var c in copies)if(!held.Contains(c))Do(Get(c,"EnergyCost"),"AddThisTurn",1,false);
     }
     if(record.GetType().Name=="CardDiscardedEntry"||record.GetType().Name=="CardExhaustedEntry")held.Remove(Get(record,"Card"));
    }
    held.Clear();foreach(var c in cards)held.Add(c);
    var foes=last=="DEVWIN"?new object[0]:Enemies(state);
    string result=Dead(hero)?"loss":trainingExpired?"timeout":foes.Length==0?"win":"play";
    capture();
    var brewed=Items(player,"Potions").Where(x=>x!=null&&!knownFairies.Contains(x)).ToArray();
    foreach(var item in brewed){
     if(item.GetType().Name=="FairyInABottle")knownFairies.Add(item);
     else Do(player,"DiscardPotionInternal",item,true);
    }
    Console.WriteLine("FRAME "+encodeFrame(cards,foes,result,brewed));
    trace.Clear();
    moves.Clear();
    Console.Out.Flush();
    if(result!="play")return;
    string action=Console.ReadLine();
    if(action==null)return;
    if(action.StartsWith("replace,")){
     var selected=action.Substring(8).Select(z=>z-'0').Distinct().Where(n=>n>=0&&n<cards.Length).Select(n=>cards[n]).ToArray();
     foreach(var c in selected){trace.Add("drop:"+token(c));Do(discard,"AddInternal",Remove(hand,c),-1,true);}
     Do(cardsCmd,"Draw",choice,(decimal)selected.Length,player,false);
     last="EDIT";continue;
    }
    if(action.StartsWith("potion,")){
     var argsP=action.Split(',');
     if(argsP[1]=="Draft"){
      foreach(var name in argsP[2].Split('.'))if(Count(hand)<10){
       var created=Make(state,player,name);
       Do(created,"SetToFreeThisTurn");
       Do(hand,"AddInternal",created,-1,true);
      }
     }else if(argsP[1]=="DropletOfPrecognition"||argsP[1]=="LiquidMemories"){
      bool memory=argsP[1]=="LiquidMemories";
      var source=memory?discard:draw;
      var list=Items(source,"Cards");
      var selected=(memory?list:list.OrderBy(Key).ToArray())[int.Parse(argsP[2])];
      if(Count(hand)<10){
       Do(hand,"AddInternal",Remove(source,selected),-1,true);
       if(memory)Do(selected,"SetToFreeThisTurn");
      }
     }else if(argsP[1]=="EntropicBrew"){
      // The persistent belt is owned by the portrait client.
     }else if(argsP[1]=="DiscardFairy"){
      Do(player,"DiscardPotionInternal",Items(player,"Potions").First(x=>x!=null),true);last="EDIT";continue;
     }else if(argsP[1]=="GlowwaterPotion"){
      var water=Do(Method(T("Models.ModelDb"),"Potion",0).MakeGenericMethod(T("Models.Potions.GlowwaterPotion")).Invoke(null,null),"ToMutable");
      Do(water,"set_Owner",player);Do(water,"OnUse",choice,player.GetType().GetProperty("Creature",flags).GetValue(player,null));
     }else if(argsP[1]=="PotionShapedRock"){
      var obj=Do(Method(T("Models.ModelDb"),"Potion",0).MakeGenericMethod(T("Models.Potions.PotionShapedRock")).Invoke(null,null),"ToMutable");
      Do(obj,"set_Owner",player);
      Do(obj,"OnUse",choice,foes[int.Parse(argsP[2])]);
     }else if(argsP[1]=="Ambergris"){
      extra=true;
      Do(hero,"SetCurrentHpInternal",Math.Min((decimal)(int)Get(hero,"MaxHp"),(int)Get(hero,"CurrentHp")+Math.Floor((int)Get(hero,"MaxHp")*.5m)));
     }else if((" FocusPotion EssenceOfDarkness PotionOfCapacity PrecisionPotion BottledSong CrystallineEuphoria PotionOfDoom PotOfGhouls BoneBrew StarPotion CosmicConcoction KingsCourage PoisonPotion GhostInAJar CunningPotion BloodPotion SoldiersStew Ashwater AttackPotion BeetleJuice BlessingOfTheForge BlockPotion BottledPotential Clarity ColorlessPotion CureAll DexterityPotion DistilledChaos DropletOfPrecognition Duplicator EnergyPotion EntropicBrew ExplosiveAmpoule FairyInABottle FirePotion FlexPotion Fortifier FruitJuice FyshOil GamblersBrew GigantificationPotion HeartOfIron LiquidBronze LiquidMemories LuckyTonic MazalethsGift OrobicAcid PotionOfBinding PowderedDemise PowerPotion RadiantTincture RegenPotion ShacklingPotion ShipInABottle SkillPotion SneckoOil SpeedPotion StableSerum StrengthPotion SwiftPotion TouchOfInsanity VulnerablePotion WeakPotion ").Contains(" "+argsP[1]+" ")){
      var potion=bottle(argsP[1]);Do(potion,"set_Owner",player);
      if(new[]{"Ashwater","GamblersBrew","TouchOfInsanity"}.Contains(argsP[1])){
       selection.Dispose();selector=Activator.CreateInstance(T("TestSupport.TestCardSelector"));
       selection=(IDisposable)Do(T("CardSelection.CardSelectorStack"),"SetTestSelector",selector);
       choose.Invoke(selector,new object[]{argsP[2].Split('.').Select(int.Parse).ToArray()});
      }
      Do(potion,"OnUse",choice,Get(potion,"TargetType").ToString()=="AnyEnemy"?foes[int.Parse(argsP[2])]:hero);
     }else Edit("dev,"+argsP[1]+",0,"+argsP[2],state,player,pcs,choice,hero,foes,hand);
     if(argsP[3]=="1"){
      var st=Items(hero,"Powers").FirstOrDefault(x=>x.GetType().Name=="StrengthPower");
      int str=st==null?0:Convert.ToInt32(Get(st,"Amount"));
      Edit("dev,StrengthPower,0,"+(str+3),state,player,pcs,choice,hero,foes,hand);temporary+=3;
     }
     if(argsP[4]=="1"){
      var dx=Items(hero,"Powers").FirstOrDefault(x=>x.GetType().Name=="DexterityPower");
      Edit("dev,DexterityPower,0,"+((dx==null?0:Convert.ToInt32(Get(dx,"Amount")))+2),state,player,pcs,choice,hero,foes,hand);
     }
     last="EDIT";continue;
    }
    if(action=="dev,win,all"){last="DEVWIN";continue;}
    if(action.StartsWith("dev,")){Edit(action,state,player,pcs,choice,hero,foes,hand);last="EDIT";continue;}
    finishPlayerTurn:
    if(action=="end"){
     foreach(var power in Items(hero,"Powers").Where(x=>x.GetType().Name=="StampedePower"||x.GetType().Name=="SimpletonPower")){
      Do(power,"AfterAutoPostPlayPhaseEntered",choice,player);
     }
     foreach(var top in Items(draw,"Cards").Where(c=>c.GetType().Name=="IAmInvincible").ToArray())
      Do(top,"AfterAutoPostPlayPhaseEntered",choice,player);
     foreach(var howl in Items(Get(pcs,"ExhaustPile"),"Cards").Where(c=>c.GetType().Name=="HowlFromBeyond")){
      if(Dead(hero)||Enemies(state).Length==0)break;
      Do(howl,"AfterAutoPostPlayPhaseEntered",choice,player);
     }
     if(Dead(hero)||Enemies(state).Length==0){last="AUTO:0";continue;}
     if(temporary>0){
      var st=Items(hero,"Powers").FirstOrDefault(x=>x.GetType().Name=="StrengthPower");
      Edit("dev,StrengthPower,0,"+((st==null?0:Convert.ToInt32(Get(st,"Amount")))-temporary),state,player,pcs,choice,hero,foes,hand);
     }
     if(Items(orbs,"Orbs").Length>0)Do(orbs,"BeforeTurnEnd",choice);
     if(Dead(hero)||Enemies(state).Length==0){last="AUTO:0";continue;}
     Do(hook,"BeforeSideTurnEnd",state,Get(hero,"Side"),Get(state,"PlayerCreatures"),(Action)delegate{});
     capture();
     cards=Items(hand,"Cards");
     foreach(var c in cards){
      if(Dead(hero))break;
      if((bool)Get(c,"HasTurnEndInHandEffect")){Do(c,"OnTurnEndInHandWrapper",choice);capture();}
     }
     foreach(var c in Items(hand,"Cards")){
      if(Dead(hero))break;
      if(Items(c,"Keywords").Any(keyword=>keyword.ToString()=="Ethereal")){
       Do(T("Commands.CardCmd"),"Exhaust",choice,c,true,true);capture();continue;
      }
      if(Key(c).Contains("@Steady")||c.GetType().Name=="PoorSleep"||Key(c).Contains("@RoyallyApproved"))continue;
      if(relics.Any(o=>o.GetType().Name=="GhostSeed")&&new[]{"StrikeIronclad","DefendIronclad","StrikeSilent","DefendSilent","StrikeRegent","DefendRegent","StrikeNecrobinder","DefendNecrobinder","StrikeDefect","DefendDefect","StrikeFool","DefendFool"}.Contains(c.GetType().Name)){trace.Add("burn:"+token(c));Do(Get(pcs,"ExhaustPile"),"AddInternal",Remove(hand,c),-1,true);continue;}
      if(j==1&&relics.Any(o=>o.GetType().Name=="RingingTriangle")&&c.GetType().Name!="Clumsy"&&c.GetType().Name!="Dazed")continue;
      if(Items(c,"Keywords").Any(w=>w.ToString()=="Retain")||Items(hero,"Powers").Any(p=>p.GetType().Name=="RetainHandPower"||p.GetType().Name=="WellLaidPlansPower"))continue;
      trace.Add("drop:"+token(c));Do(discard,"AddInternal",Remove(hand,c),-1,true);
     }
     break;
    }
    var fields=action.Split(',');
    if(fields[0]=="pact"){
     var source=cards.FirstOrDefault(c=>serial(c)==fields[1]);
     if(source==null||(source.GetType().Name!="BurningPact"&&source.GetType().Name!="Brand"))continue;
     int slot=Array.FindIndex(cards.Where(c=>c!=source).ToArray(),c=>serial(c)==fields[2]);
     if(slot<0)continue;
     fields=new[]{Array.IndexOf(cards,source).ToString(),"0",slot.ToString()};
    }
    int idx=int.Parse(fields[0]),target=int.Parse(fields[1]);
    if(idx>=cards.Length||target>=foes.Length)continue;
    var card=cards[idx];string key=card.GetType().Name;
    if((key=="BurningPact"||key=="Brand")&&cards.Length>1&&(fields.Length!=3||int.Parse(fields[2])>=cards.Length-1))continue;
    int cost=Convert.ToInt32(Do(Get(card,"EnergyCost"),"GetResolved"));
    bool attack=Get(card,"TargetType").ToString()=="AnyEnemy";
    if(!(bool)Do(card,"CanPlay")||key=="Clash"&&cards.Any(c=>Get(c,"Type").ToString()!="Attack"))continue;
    int energy=(int)Get(pcs,"Energy");
    var foe=foes[target];if(attack&&Dead(foe))continue;int hp=(int)Get(foe,"CurrentHp");
    var res=Do(card,"SpendResources");
    var info=Activator.CreateInstance(T("Entities.Cards.ResourceInfo"));
    int spent=(int)res.GetType().GetField("Item1").GetValue(res);
    int starSpent=(int)res.GetType().GetField("Item2").GetValue(res);
    Do(info,"set_StarsSpent",starSpent);Do(info,"set_StarValue",starSpent);
    Do(info,"set_EnergySpent",spent);Do(info,"set_EnergyValue",spent);
    int drawBefore=Count(draw),discardBefore=Count(discard);
    if(fields.Length>2||new[]{"Abundance","NeowsFury","Armaments","Brand","Headbutt","BurningPact","TrueGrit"}.Contains(key)){
     selection.Dispose();selector=Activator.CreateInstance(T("TestSupport.TestCardSelector"));
     selection=(IDisposable)Do(T("CardSelection.CardSelectorStack"),"SetTestSelector",selector);
     if(key=="Headbutt"&&fields.Length>2){
      foreach(var slot in fields.Skip(2))choose.Invoke(selector,new object[]{new int[]{int.Parse(slot)}});
     }else choose.Invoke(selector,new object[]{fields.Length>2?fields.Skip(2).Select(int.Parse).ToArray():new int[]{0}});
    }
    if((interactiveRole||key=="PhotonCut"||key=="Splash"||key=="Discovery"||key=="Abundance")&&fields.Length==2){
     var interactive=new PortraitChoice();
     selection.Dispose();
     selection=(IDisposable)Do(T("CardSelection.CardSelectorStack"),"SetTestSelector",interactive);
     var actionTask=(Task)Method(card.GetType(),"OnPlayWrapper",5).Invoke(card,new object[]{choice,attack?foe:null,false,info,true});
     while(!actionTask.IsCompleted){
      if(interactive.Cards==null)throw new Exception("Unexpected wait for selection");
      Console.WriteLine("FRAME "+"PICK|"+key+"|"+interactive.Min+"|"+string.Join(",",interactive.Cards.Select(c=>Key(c)))+"|"+interactive.Max+"|"+selectionFrame());
      Console.Out.Flush();
      interactive.Answer(Console.ReadLine());
     }
     actionTask.GetAwaiter().GetResult();resetSelector();
    }else if(new[]{"Survivor","Acrobatics","DaggerThrow","Prepared","HiddenDaggers","Nightmare"}.Contains(key)&&fields.Length==2){
     resetSelector();
     var pendingChoices=QueueChoices(selector);
     var pendingPlay=(System.Threading.Tasks.Task)Method(card.GetType(),"OnPlayWrapper",5).Invoke(card,new object[]{choice,attack?foe:null,false,info,true});
     while(!pendingPlay.IsCompleted){
      var options=Items(hand,"Cards");
      int required=Math.Min(options.Length,key=="HiddenDaggers"||key=="Prepared"&&(bool)Get(card,"IsUpgraded")?2:1);
      if(required<1||pendingChoices.Count==0)throw new Exception("Empty choice "+key);
      Console.WriteLine("FRAME "+"PICK|"+key+"|"+required+"|"+string.Join(",",options.Select(Key)));
      Console.Out.Flush();
      var input=Console.ReadLine();
      if(input==null)throw new Exception("Selection closed");
      var slots=input.Split(',').Skip(1).Select(int.Parse).Distinct().ToArray();
      if(slots.Length!=required||slots.Any(n=>n<0||n>=options.Length))throw new Exception("Invalid card choice");
      pendingChoices.Dequeue().SetResult(slots);
     }
     pendingPlay.GetAwaiter().GetResult();resetSelector();
    }else Do(card,"OnPlayWrapper",choice,attack?foe:null,false,info,true);
    if((int)Get(pcs,"Energy")!=energy-spent){capture();trace.Add("balance:"+Get(pcs,"Energy"));}
    if(discardBefore>0 && Count(discard)<discardBefore && Count(draw)+Count(hand)>drawBefore+cards.Length-1){
     shuffles++;
    }
    last=key+":"+(hp-(int)Get(foe,"CurrentHp"));
    if(key=="VoidForm"&&!Dead(hero)&&Enemies(state).Length>0){action="end";goto finishPlayerTurn;}
   }
   if(Dead(hero))continue;
   capture();trace.Add("enemy");
   var order=Enemies(state);
   var dormant=Items(state,"Enemies").Where(f=>Dead(f)&&Get(f,"Monster").GetType().Name.StartsWith("DecimillipedeSegment")).ToArray();
   trace.Add("order:"+string.Join(",",order.Select(f=>Get(f,"CombatId"))));
   int before=(int)Get(hero,"CurrentHp");
   string preEnd=Snapshot(hero);
   var bind=Items(hero,"Powers").FirstOrDefault(x=>x.GetType().Name=="ConstrictPower");
   Do(hook,"AfterSideTurnEnd",state,Get(hero,"Side"),Get(state,"PlayerCreatures"));
   if(Snapshot(hero)!=preEnd)moves.Add("-1!"+(bind!=null?"Constrict":"TurnEnd")+"!0="+Snapshot(hero));
   capture();
   if(Dead(hero))continue;
   if(extra){extra=false;last="EDIT";continue;}
   Do(state,"set_CurrentSide",side);
   foreach(var f in Enemies(state)){Do(f,"ClearBlock");Do(f,"BeforeTurnStart",side);}
   Do(hook,"BeforeSideTurnStart",state,side,Get(state,"Enemies"));
   foreach(var f in Enemies(state))Do(f,"AfterTurnStart",side);
   Do(hook,"AfterSideTurnStart",state,side,Get(state,"Enemies"));
   foreach(var segment in dormant)if(Enemies(state).Length>0){
    Do(segment,"TakeTurn");
    if(Dead(segment))Do(segment,"PrepareForNextTurn",Get(state,"PlayerCreatures"),true);
   }
   foreach(var f in order)if((!Dead(f)||WaitingSubject(f))&&!Dead(hero)&&Enemies(state).Contains(f)){
    var subjects=new object[]{hero}.Concat(order).ToArray();
    var prior=subjects.Select(Snapshot).ToArray();
    var intent=Intent(f,state);
    if(Get(f,"Monster").GetType().Name=="Wriggler" && intent=="Stun")
     Method(T("Models.MonsterModel"),"set_SpawnedThisTurn",1).Invoke(Get(f,"Monster"),new object[]{false});
    capture();trace.Add("actor:"+Array.IndexOf(order,f));if(Get(f,"Monster").GetType().Name=="ThievingHopper"){
     if(intent.Contains("Escape"))fled=true;
     if(j==1){
      var theft=new Random(unchecked((int)Convert.ToUInt32((config.Length>5?config[5]:"0").PadLeft(8,'0').Substring(0,8),16)));
      var victim=Items(draw,"Cards").Concat(Items(discard,"Cards")).Where(c=>originals.ContainsKey(c)).OrderBy(priority).ThenBy(c=>theft.Next()).FirstOrDefault();
      if(victim!=null){stolen=originals[victim];Remove(Items(draw,"Cards").Contains(victim)?draw:discard,victim);}
     }
    }
    if(tide.ContainsKey(f))TideAction(f,state,choice);else if(Get(f,"Monster").GetType().Name=="KnowledgeDemon"){
     var dilemma=new PortraitChoice();
     selection.Dispose();
     selection=(IDisposable)Do(T("CardSelection.CardSelectorStack"),"SetTestSelector",dilemma);
     var enemyAction=(Task)Method(f.GetType(),"TakeTurn",0).Invoke(f,null);
     while(!enemyAction.IsCompleted){
      if(dilemma.Cards==null||dilemma.Cards.Length!=2)throw new Exception("Invalid knowledge choices");
      var offers=dilemma.Cards.Select(c=>c.GetType().Name+":"+string.Join(",",Items(c,"DynamicVars").Select(v=>Get(Get(v,"Value"),"BaseValue").ToString())));
      Console.WriteLine("FRAME "+"CURSE|"+string.Join("|",offers));
      Console.Out.Flush();
      var answer=Console.ReadLine();
      if(answer!="pick,0"&&answer!="pick,1")throw new Exception("Invalid curse");
      dilemma.Answer(answer);
     }
     enemyAction.GetAwaiter().GetResult();resetSelector();
    }else Do(f,"TakeTurn");
    var updates=subjects.Select((o,k)=>prior[k]==Snapshot(o)?"":k+"="+Snapshot(o)).Where(x=>x.Length>0);
    moves.Add(Array.IndexOf(order,f)+"!"+intent+"!"+string.Join(",",updates));
   }
   if(!Dead(hero)&&Enemies(state).Length>0){
    var dummy=Enemies(state).FirstOrDefault(f=>Get(f,"Monster").GetType().Name.StartsWith("BattleFriendV"));
    Do(hook,"BeforeSideTurnEnd",state,side,Get(state,"Enemies"),(Action)delegate{});
    Do(hook,"AfterSideTurnEnd",state,side,Get(state,"Enemies"));
    trainingExpired=dummy!=null&&Enemies(state).Length==0;
   }
   capture();
   last="REPLY:"+(before-(int)Get(hero,"CurrentHp"));
   if(!Dead(hero)&&Enemies(state).Length==0)goto publishFrame;
   trace.Add("next");
  }
 }
 static string Pos(object node){
  var coord=node.GetType().GetField("coord",flags).GetValue(node);
  return coord.GetType().GetField("col",flags).GetValue(coord)+"_"+coord.GetType().GetField("row",flags).GetValue(coord);
 }
 static bool hiveMap,gloryMap,docksMap;
 static void Map(int level=0){
  if(level>0){
   var m=Method(T("Runs.RunState"),"CreateForTest",7);
   var args=Defaults(m);args[5]=level;SetDifficulty(m.Invoke(null,args),level);
  }
  var act=Do(Method(T("Models.ModelDb"),"Act",0).MakeGenericMethod(T(docksMap?"Models.Acts.Underdocks":gloryMap?"Models.Acts.Glory":hiveMap?"Models.Acts.Hive":"Models.Acts.Overgrowth")).Invoke(null,null),"ToMutable");
  ulong seed=(ulong)DateTime.UtcNow.Ticks;
  var rng=Activator.CreateInstance(T("Random.Rng"),new object[]{seed});
  var map=Activator.CreateInstance(T("Map.StandardActMap"),flags,null,new object[]{rng,act,false,false,gloryMap&&level>=10,null,true},null);
  var points=((IEnumerable)Do(map,"GetAllMapPoints")).Cast<object>().Concat(new[]{Get(map,"StartingMapPoint"),Get(map,"BossMapPoint"),Get(map,"SecondBossMapPoint")}).Where(p=>p!=null).Distinct();
  foreach(var node in points)Console.WriteLine("NODE "+Pos(node)+"|"+Get(node,"PointType")+"|"+string.Join(",",Items(node,"Children").Select(Pos)));
 }
 static int Main(string[] args){
  string root=args[0];
  AppDomain.CurrentDomain.AssemblyResolve+=delegate(object sender,ResolveEventArgs e){
   string path=Path.Combine(root,new AssemblyName(e.Name).Name+".dll");
   return File.Exists(path)?Assembly.LoadFrom(path):null;
  };
  Console.WriteLine("Runtime "+Environment.Version);
  if(!Step("Assembly",delegate{game=Assembly.LoadFrom(Path.GetFullPath("sts2.dll"));Console.WriteLine(game.ManifestModule.ModuleVersionId);}))return 10;
  if(!Step("TestMode",delegate{Type t=T("TestSupport.TestMode");Method(t,"TurnOnInternal",0).Invoke(null,null);if(!(bool)Method(t,"get_IsOn",0).Invoke(null,null))throw new Exception("Test mode off");}))return 11;
  if(game.ManifestModule.ModuleVersionId.ToString()!="6672e056-6803-48b0-bd60-8036a84e7fbd"){
   Console.WriteLine("Different sts2.dll build. Stop before version-specific checks.");return 15;
  }
  if(!Step("VanillaMods",delegate{
   Type mods=T("Modding.ModManager");
   MethodInfo setter=Method(mods,"set_State",1);
   Type stateType=setter.GetParameters()[0].ParameterType;
   object skip=Enum.Parse(stateType,"Skipped");
   setter.Invoke(null,new object[]{skip});
   if(!skip.Equals(Call("Modding.ModManager","get_State")))throw new Exception("Mod state mismatch");
   Call("Modding.AssemblyInfo","Init");
   int count=((IEnumerable)Call("Helpers.ReflectionHelper","get_ModTypes")).Cast<object>().Count();
   Console.WriteLine("Mod state=Skipped; external types="+count);
   if(count!=0)throw new Exception("Expected vanilla only");
  }))return 16;
  bool db=Step("ModelDb.Init",delegate{
   Method(T("Models.ModelDb"),"Init",1).Invoke(null,new object[]{null});
   int count=((IEnumerable)Call("Models.ModelDb","get_All")).Cast<object>().Count();
   Console.WriteLine("Registered models="+count);
   if(count<1)throw new Exception("Empty model database");
  });
  if(db)db=Step("ModelIdSerializationCache.Init",delegate{Call("Multiplayer.Serialization.ModelIdSerializationCache","Init");});
  if(db)db=Step("ModelDb.InitIds",delegate{Call("Models.ModelDb","InitIds");});
  string mode=db?" + upgrade":" base only";
  if(args.Length>1)return Step("Map",delegate{hiveMap=args[1]=="hive";gloryMap=args[1]=="glory";docksMap=args[1]=="underdocks";Map(args.Length>2?int.Parse(args[2]):0);})?0:22;
  bool ok=Step("Battle",delegate{var m=Method(T("Runs.RunState"),"CreateForTest",7);Battle(NewBattle(m,Console.ReadLine()));});
  return ok?0:19;
 }
}





