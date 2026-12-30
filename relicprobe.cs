using System;
using System.IO;
using System.Reflection;
using System.Linq;
using System.Collections;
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
 static string PowerList(object creature){
  return string.Join(",",((IEnumerable)Get(creature,"Powers")).Cast<object>().Select(p=>p.GetType().Name+":"+Get(p,"Amount")));
 }
 static string PileNames(object pile){
  return string.Join(",",((IEnumerable)Get(pile,"Cards")).Cast<object>().Select(c=>c.GetType().Name).OrderBy(n=>n));
 }
 static void Battle(object run){
  var player=((IEnumerable)Get(run,"Players")).Cast<object>().First();
  Do(T("Context.LocalContext"),"set_NetId",Get(player,"NetId"));
  var ctor=T("Combat.CombatState").GetConstructors(flags).Single(x=>x.GetParameters().Length==6);
  var args=Defaults(ctor);args[1]=run;
  var state=ctor.Invoke(args);
  Do(state,"AddPlayer",player);
  var monster=Method(T("Models.ModelDb"),"Monster",0).MakeGenericMethod(T("Models.Monsters.TwoTailedRat")).Invoke(null,null);
  var rat=Do(monster,"ToMutable");
  var enemy=Do(state,"CreateCreature",rat,Enum.Parse(Method(state.GetType(),"CreateCreature",3).GetParameters()[1].ParameterType,"Enemy"),null);
  Do(state,"AddCreature",enemy);
  var cm=Call("Combat.CombatManager","get_Instance");
  Do(cm,"SetUpCombat",state);
  var pcs=Get(player,"PlayerCombatState");
  Do(cm.GetType().GetField("_turnState",flags).GetValue(cm),"set_IsInProgress",true);
  Do(pcs,"set_Energy",3);
  var choice=Activator.CreateInstance(T("GameActions.Multiplayer.ThrowingPlayerChoiceContext"));
  var draw=Get(pcs,"DrawPile");var hand=Get(pcs,"Hand");var discard=Get(pcs,"DiscardPile");
  var hero=Get(player,"Creature");
  Do(enemy,"AfterAddedToRoom");
  int initial=(int)Get(hero,"CurrentHp");
  // Extra HP keeps this short deck demonstration alive through a shuffle.
  Do(enemy,"SetMaxHpInternal",48m);
  Do(enemy,"SetCurrentHpInternal",48m);
  int shuffles=0,total=8;
  for(int k=0;k<8;k++){
   var c=Method(state.GetType(),"CreateCard",1).MakeGenericMethod(T("Models.Cards."+(k==3?"Anger":k%2==0?"StrikeIronclad":"DefendIronclad"))).Invoke(state,new object[]{player});
   Do(draw,"AddInternal",c,0,true);
  }
  bool interactive=Environment.GetEnvironmentVariable("PORTRAIT")=="1";
  int maximum=(int)Get(enemy,"CurrentHp");
  string last="START";
  for(int j=1;j<=100;j++){
   Do(state,"set_CurrentSide",Get(hero,"Side"));
   Do(pcs,"set_Energy",3);
   int old=(int)Get(hero,"Block");
   if(old>0)Do(hero,"LoseBlockInternal",(decimal)old);
   Method(T("Models.MonsterModel"),"set_SpawnedThisTurn",1).Invoke(rat,new object[]{false});
   Do(enemy,"PrepareForNextTurn",Get(state,"PlayerCreatures"),true);
   string intent=Get(Get(rat,"NextMove"),"StateId").ToString();
   int recycled=0, topUp=0;
   for(int i=0;i<5;i++){
    if(Count(draw)==0){
     recycled=Count(discard);topUp=5-i;
     Do(T("Commands.CardPileCmd"),"Shuffle",choice,player);
     if(Count(draw)!=recycled||Count(discard)!=0)throw new Exception("shuffle");
     shuffles++;
    }
    Do(T("Commands.CardPileCmd"),"Draw",choice,1m,player,false);
   }
   if(Count(hand)!=5||Count(draw)+Count(discard)+5!=total)throw new Exception("draw");
   while(true){
    var cards=((IEnumerable)Get(hand,"Cards")).Cast<object>().ToArray();
    bool dead=(bool)Get(enemy,"IsDead");
    var names=string.Join(",",cards.Select(c=>c.GetType().Name));
    Console.WriteLine("FRAME "+string.Join("|",new object[]{j,intent,Get(enemy,"CurrentHp"),maximum,Get(hero,"CurrentHp"),initial,Get(hero,"Block"),Get(pcs,"Energy"),Count(draw),Count(discard),names,last,dead?1:0,PowerList(hero),PileNames(draw),PileNames(discard),shuffles,recycled,topUp,PowerList(enemy),Get(enemy,"Block")}));
    Console.Out.Flush();
    if(dead){
     if((int)Get(enemy,"CurrentHp")!=0||(!interactive&&shuffles<1))throw new Exception("death or retaliation");
     Console.WriteLine("KILL");return;
    }
    int pick=Array.FindIndex(cards,c=>c.GetType().Name=="Anger");
    if(pick<0&&(int)Get(pcs,"Energy")>0)pick=Array.FindIndex(cards,c=>c.GetType().Name=="StrikeIronclad");
    if(pick<0&&(int)Get(pcs,"Energy")>0&&cards.Length>0)pick=0;
    string action=interactive?Console.ReadLine():(pick<0?"end":pick.ToString());
    if(action==null)throw new Exception("closed");
    if(action=="end"){
     foreach(var c in cards){
      Do(hand,"RemoveInternal",c,true);
      Do(discard,"AddInternal",c,-1,true);
     }
     break;
    }
    int index;
    if(!int.TryParse(action,out index)||index<0||index>=cards.Length)continue;
    var card=cards[index];
    bool anger=card.GetType().Name=="Anger",attack=card.GetType().Name!="DefendIronclad";
    int cost=anger?0:1;
    if((int)Get(pcs,"Energy")<cost)continue;
    int hp=(int)Get(enemy,"CurrentHp"),energy=(int)Get(pcs,"Energy"),block=(int)Get(hero,"Block");
    var res=Do(card,"SpendResources");
    var info=Activator.CreateInstance(T("Entities.Cards.ResourceInfo"));
    int spent=(int)res.GetType().GetField("Item1").GetValue(res);
    Do(info,"set_EnergySpent",spent);Do(info,"set_EnergyValue",spent);
    Do(card,"OnPlayWrapper",choice,attack?enemy:null,false,info,true);
    int delta=attack?hp-(int)Get(enemy,"CurrentHp"):(int)Get(hero,"Block")-block;
    last=(attack?"HIT":"BLOCK")+delta;
    if(anger)total++;
    if(spent!=cost||(int)Get(pcs,"Energy")!=energy-cost||delta<=0||(j==1&&delta!=(attack?6:5)))throw new Exception("card effect");
    if(!(bool)Get(enemy,"IsDead")&&(Count(hand)!=cards.Length-1||Count(draw)+Count(discard)+Count(hand)!=total))throw new Exception("piles");
   }
   Do(T("Hooks.Hook"),"AfterSideTurnEnd",state,Get(hero,"Side"),Get(state,"PlayerCreatures"));
   Do(state,"set_CurrentSide",Get(enemy,"Side"));
   int before=(int)Get(hero,"CurrentHp");
   Do(enemy,"TakeTurn");
   Do(T("Hooks.Hook"),"AfterSideTurnEnd",state,Get(enemy,"Side"),Get(state,"Enemies"));
   int after=(int)Get(hero,"CurrentHp");
   Console.WriteLine("REPLY "+intent+" hero="+before+"->"+after);
   last="REPLY"+(before-after);
  }
  throw new Exception("turn limit");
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
using(var w=new System.IO.StreamWriter("../relicdata.txt")){
foreach(var r in ((IEnumerable)Call("Models.ModelDb","get_AllRelics")).Cast<object>()){
try{w.WriteLine(string.Join("|",new object[]{r.GetType().Name,Get(r,"Id"),Get(r,"Rarity"),Get(r,"Pool").GetType().Name,"-",Get(r,"IsAllowedInShops"),string.Join(";",((IEnumerable)Get(r,"DynamicVars")).Cast<object>().Select(v=>Get(v,"Key")+"="+Get(Get(v,"Value"),"BaseValue"))),string.Join(",",r.GetType().GetMethods(flags).Where(m=>m.DeclaringType==r.GetType()&&!m.Name.StartsWith("get_")).Select(m=>m.Name))}));}catch(Exception ex){w.WriteLine("ERROR "+r+" "+ex.Message);}}
}
foreach(var m in T("Models.Events.Neow").GetMethods(flags).Where(x=>x.DeclaringType.Name=="Neow"&&x.Name.Contains("Option"))){
var b=m.GetMethodBody().GetILAsByteArray();Console.Write(m.Name+" ");
for(int i=0;i<b.Length-4;i++)if(b[i]==40||b[i]==111)try{var f=game.ManifestModule.ResolveMethod(BitConverter.ToInt32(b,i+1));if(f.IsGenericMethod)Console.Write(f.GetGenericArguments()[0].Name+" ");}catch{}Console.WriteLine();}
  return 0;
  bool ok=Step("StrikeIronclad"+mode,delegate{Card("StrikeIronclad",1,"Damage",6,9,db);});
  ok&=Step("DefendIronclad"+mode,delegate{Card("DefendIronclad",1,"Block",5,8,db);});
  ok&=Step("Anger"+mode,delegate{Card("Anger",0,"Damage",6,8,db);});
  if(!db)return 12;
  object run=null;
  if(!Step("RunState",delegate{var m=Method(T("Runs.RunState"),"CreateForTest",7);run=m.Invoke(null,Defaults(m));if(run==null)throw new Exception("null run");}))return 13;
  object state=null;
  if(!Step("CombatState",delegate{
   var ctor=T("Combat.CombatState").GetConstructors(flags).Single(x=>x.GetParameters().Length==6);
   object[] a=Defaults(ctor);a[1]=run;
   state=ctor.Invoke(a);Console.WriteLine(state.GetType().Name);
  }))return 14;
  bool combatCard=Step("CombatState.CreateCard",delegate{
   object player=((IEnumerable)Get(run,"Players")).Cast<object>().First();
   Type combat=T("Combat.CombatState");
   Method(combat,"AddPlayer",1).Invoke(state,new object[]{player});
   object card=Method(combat,"CreateCard",1).MakeGenericMethod(T("Models.Cards.StrikeIronclad")).Invoke(state,new object[]{player});
   bool found=(bool)Method(combat,"ContainsCard",1).Invoke(state,new object[]{card});
   Console.WriteLine("Strike registered="+found);
   if(!found)throw new Exception("Combat card missing");
   Check(card,"Damage",6);
   object creature=Get(player,"Creature");
   int start=(int)Get(creature,"Block");
   Method(creature.GetType(),"GainBlockInternal",1).Invoke(creature,new object[]{5m});
   int gain=(int)Get(creature,"Block");
   Method(creature.GetType(),"LoseBlockInternal",1).Invoke(creature,new object[]{3m});
   int end=(int)Get(creature,"Block");
   Console.WriteLine("Block "+start+" -> "+gain+" -> "+end);
   if(gain!=start+5||end!=start+2)throw new Exception("block mismatch");
  });
  if(!combatCard)return 17;
  var test=Method(T("Runs.RunState"),"CreateForTest",7);
  if(!Step("Battle",delegate{Battle(test.Invoke(null,Defaults(test)));}))return 19;return ok?0:18;
 }
}





