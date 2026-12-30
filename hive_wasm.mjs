import assert from 'node:assert/strict';
import {dotnet} from './Mobile/assets/dotnet.js';
const rt=await dotnet.create();
const lib=await rt.getAssemblyExports('Bridge.dll');
function send(cmd){
 const out=lib.CardCheck.Send(cmd);
 assert.ok(!out.startsWith('ERROR'),out);
 return out;
}
const map=send('hive');
assert.ok(map.includes('3_0|Ancient')&&map.includes('3_15|Boss'));
console.log('PASS hive map');
const start=send('KaiserCrabBoss|StrikeIronclad,DefendIronclad,StrikeIronclad,Bash,DefendIronclad|80|80|BurningBlood,VeryHotCocoa|ABCD1122').split('|');
assert.ok(start[14].includes('Crusher')&&start[14].includes('Rocket')&&start[5]==='7');
assert.ok(send('0,0').startsWith('1|play'));
assert.ok(send('end').startsWith('2|play'));
assert.ok(send('dev,win,all').startsWith('2|win'));
console.log('PASS crab, ancient gift, strike, enemy turn, victory');
process.exit(0);
