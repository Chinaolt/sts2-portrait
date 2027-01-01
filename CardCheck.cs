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
 static object Remove(object hand,object c){Do(hand,"RemoveInternal",c,true);return c;}
 static object[] Items(object obj,string k){return ((IEnumerable)Get(obj,k)).Cast<object>().ToArray();}
 static bool Dead(object o){return (bool)Get(o,"IsDead");}
 static string Effects(object o){return PowerList(o).Replace(",",";");}
 static string Intent(object foe,object state){
  if(Dead(foe))return "-";
  var move=Get(Get(foe,"Monster"),"NextMove");
  if(move==null)return "-";
  var lines=new System.Collections.Generic.List<string>();
  foreach(var it in Items(move,"Intents")){
   string name=Get(it,"IntentType").ToString();
   var m=it.GetType().GetMethods(flags).FirstOrDefault(z=>z.Name=="GetTotalDamage"&&z.GetParameters().Length==2);
   if(m!=null)name+=":"+m.Invoke(it,new object[]{Get(state,"PlayerCreatures"),foe});
   lines.Add(name);
  }
  return string.Join(";",lines);
 }
 static string Foe(object f,object state){
  return string.Join("~",new object[]{Get(f,"Monster").GetType().Name,Get(f,"CurrentHp"),Get(f,"MaxHp"),Get(f,"Block"),Effects(f),Intent(f,state)});
 }
 static object[] Enemies(object s){return Items(s,"Enemies").Where(f=>!Dead(f)).ToArray();}
 static void Battle(object run){
  var sm=T("Saves.SaveManager");
  var mock=System.Runtime.Serialization.FormatterServices.GetUninitializedObject(sm);
  var field=sm.GetField("_prefsSaveManager",flags);
  var prefs=System.Runtime.Serialization.FormatterServices.GetUninitializedObject(field.FieldType);
  field.FieldType.GetField("<Prefs>k__BackingField",flags).SetValue(prefs,Activator.CreateInstance(T("Saves.PrefsSave")));
  field.SetValue(mock,prefs);
  Do(sm,"MockInstanceForTesting",mock);
  string[] config=Console.ReadLine().Split('|');
  var player=Items(run,"Players").First();
  Do(T("Context.LocalContext"),"set_NetId",Get(player,"NetId"));
  var ctor=T("Combat.CombatState").GetConstructors(flags).Single(x=>x.GetParameters().Length==6);
  var args=Defaults(ctor);args[1]=run;
  var encounter=Do(Method(T("Models.ModelDb"),"Encounter",0).MakeGenericMethod(T("Models.Encounters."+config[0])).Invoke(null,null),"ToMutable");
  Do(encounter,"GenerateMonstersWithSlots",run);args[0]=encounter;
  var state=ctor.Invoke(args);
  Do(state,"AddPlayer",player);
  if((int)Get(run,"AscensionLevel")!=0)throw new Exception("A0 required");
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
  var hero=Get(player,"Creature");
  Do(hero,"SetMaxHpInternal",decimal.Parse(config[3]));
  Do(hero,"SetCurrentHpInternal",decimal.Parse(config[2]));
  foreach(var f in Enemies(state))Do(f,"AfterAddedToRoom");
  foreach(string k in config[1].Split(',')){
   var c=Method(state.GetType(),"CreateCard",1).MakeGenericMethod(T("Models.Cards."+k)).Invoke(state,new object[]{player});
   Do(draw,"AddInternal",c,-1,true);
  }
  var hook=T("Hooks.Hook");
  var cardsCmd=T("Commands.CardPileCmd");
  int shuffles=0;
  string last="START";
  for(int j=1;j<201;j++){
   if(Dead(hero)){Console.WriteLine("FRAME "+j+"|loss|0|"+Get(hero,"MaxHp")+"|0|0||||||0|0|0||REPLY:0|");return;}
   Do(state,"set_CurrentSide",Get(hero,"Side"));
   Do(pcs,"set_Energy",3);
   if(j>1)Do(hero,"ClearBlock");
   Do(hero,"BeforeTurnStart",Get(hero,"Side"));
   Do(hook,"BeforeSideTurnStart",state,Get(hero,"Side"),Get(state,"PlayerCreatures"));
   Do(hero,"AfterTurnStart",Get(hero,"Side"));
   Do(hook,"AfterSideTurnStart",state,Get(hero,"Side"),Get(state,"PlayerCreatures"));
   foreach(var f in Enemies(state)){
    Method(T("Models.MonsterModel"),"set_SpawnedThisTurn",1).Invoke(Get(f,"Monster"),new object[]{false});
    Do(f,"PrepareForNextTurn",Get(state,"PlayerCreatures"),true);
   }
   int recycled=0,topUp=0;
   for(int i=0;i<5&&!Dead(hero);i++){
    if(Count(draw)==0){
     if(Count(discard)==0)break;
     recycled=Count(discard);topUp=Math.Min(5-i,recycled);
     Do(cardsCmd,"Shuffle",choice,player);shuffles++;
    }
    Do(cardsCmd,"Draw",choice,1m,player,false);
   }
   while(true){
    var cards=Items(hand,"Cards");
    var foes=Enemies(state);
    string result=Dead(hero)?"loss":foes.Length==0?"win":"play";
    Console.WriteLine("FRAME "+string.Join("|",new object[]{j,result,Get(hero,"CurrentHp"),Get(hero,"MaxHp"),Get(hero,"Block"),Get(pcs,"Energy"),PowerList(hero),string.Join(",",cards.Select(c=>c.GetType().Name)),PileNames(draw),PileNames(discard),PileNames(Get(pcs,"ExhaustPile")),shuffles,recycled,topUp,string.Join(",",foes.Select(f=>Foe(f,state))),last,string.Join(",",cards.Select(c=>(bool)Do(c,"CanPlay")?"1":"0"))}));
    Console.Out.Flush();
    if(result!="play")return;
    string action=Console.ReadLine();
    if(action==null)return;
    if(action=="end"){
     foreach(var c in cards){
      if(c.GetType().Name=="Infection")Do(c,"OnTurnEndInHandWrapper",choice);
      if(Dead(hero))break;
      if(c.GetType().Name=="Dazed"){Do(Get(pcs,"ExhaustPile"),"AddInternal",Remove(hand,c),-1,true);continue;}
      Do(discard,"AddInternal",Remove(hand,c),-1,true);
     }
     break;
    }
    var fields=action.Split(',');
    int idx=int.Parse(fields[0]),target=int.Parse(fields[1]);
    if(idx>=cards.Length||target>=foes.Length)continue;
    var card=cards[idx];string key=card.GetType().Name;
    int cost=Convert.ToInt32(T("Models.CardModel").GetProperty("CanonicalEnergyCost",flags).GetValue(card,null));
    bool attack=Get(card,"Type").ToString()=="Attack";
    if(!(bool)Do(card,"CanPlay")||cost<0||cost>(int)Get(pcs,"Energy")||key=="Clash"&&cards.Any(c=>Get(c,"Type").ToString()!="Attack"))continue;
    int energy=(int)Get(pcs,"Energy");
    var foe=foes[target];int hp=(int)Get(foe,"CurrentHp");
    var res=Do(card,"SpendResources");
    var info=Activator.CreateInstance(T("Entities.Cards.ResourceInfo"));
    int spent=(int)res.GetType().GetField("Item1").GetValue(res);
    Do(info,"set_EnergySpent",spent);Do(info,"set_EnergyValue",spent);
    Do(card,"OnPlayWrapper",choice,attack?foe:null,false,info,true);
    last=key+":"+(hp-(int)Get(foe,"CurrentHp"));
   }
   if(Dead(hero))continue;
   Do(hook,"AfterSideTurnEnd",state,Get(hero,"Side"),Get(state,"PlayerCreatures"));
   Do(state,"set_CurrentSide",side);
   int before=(int)Get(hero,"CurrentHp");
   foreach(var f in Enemies(state)){Do(f,"ClearBlock");Do(f,"BeforeTurnStart",side);}
   Do(hook,"BeforeSideTurnStart",state,side,Get(state,"Enemies"));
   foreach(var f in Enemies(state))Do(f,"AfterTurnStart",side);
   Do(hook,"AfterSideTurnStart",state,side,Get(state,"Enemies"));
   foreach(var f in Enemies(state))if(!Dead(f)&&!Dead(hero))Do(f,"TakeTurn");
   if(!Dead(hero))Do(hook,"AfterSideTurnEnd",state,side,Get(state,"Enemies"));
   last="REPLY:"+(before-(int)Get(hero,"CurrentHp"));
  }
 }
 static string Pos(object node){
  var coord=node.GetType().GetField("coord",flags).GetValue(node);
  return coord.GetType().GetField("col",flags).GetValue(coord)+"_"+coord.GetType().GetField("row",flags).GetValue(coord);
 }
 static void Map(){
  var act=Do(Method(T("Models.ModelDb"),"Act",0).MakeGenericMethod(T("Models.Acts.Overgrowth")).Invoke(null,null),"ToMutable");
  ulong seed=(ulong)DateTime.UtcNow.Ticks;
  var rng=Activator.CreateInstance(T("Random.Rng"),new object[]{seed});
  var map=Activator.CreateInstance(T("Map.StandardActMap"),flags,null,new object[]{rng,act,false,false,false,null,true},null);
  var points=((IEnumerable)Do(map,"GetAllMapPoints")).Cast<object>().Concat(new[]{Get(map,"StartingMapPoint"),Get(map,"BossMapPoint")}).Distinct();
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
  if(args.Length>1)return Step("Map",Map)?0:22;
  bool ok=Step("Battle",delegate{var m=Method(T("Runs.RunState"),"CreateForTest",7);Battle(m.Invoke(null,Defaults(m)));});
  return ok?0:19;
 }
}


