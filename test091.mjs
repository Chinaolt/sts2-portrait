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
assert.ok(send('glory').includes('3_14|Boss'));
if(process.argv[2]==='head'){
 send('TunnelerWeak|DefendIronclad,OneTwoPunch,Headbutt,Anger,Bash,StrikeIronclad|80|80||ABCD1122');
 send('0,0');send('0,0');
 const f=send('0,0,0,0').split('|');
 console.log('piles',f[8],f[9]);
 assert.equal(f[9],'Headbutt');
 assert.ok(f[8].includes('OneTwoPunch')&&f[8].includes('DefendIronclad'));
}else{
 send('KaiserCrabBoss|Anger+,Anger+,StrikeIronclad,Bash,DefendIronclad|80|80||ABCD1122');
 const target=process.argv[2]==='left'?0:1;
 send('dev,hp,'+(target+1)+',1');
 assert.ok(send('0,'+target).split('|')[14].includes('StrengthPower'));
 send('dev,hp,1,1');send('dev,block,1,0');
 assert.equal(send('0,0').split('|')[1],'win');
}
console.log('PASS',process.argv[2]);process.exit(0)
