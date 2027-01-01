import assert from 'node:assert/strict';
import {dotnet} from './Mobile/assets/dotnet.js';
const rt=await dotnet.create();
const lib=await rt.getAssemblyExports('Bridge.dll');
function send(cmd){
 const out=lib.CardCheck.Send(cmd);
 assert.ok(!out.startsWith('ERROR'),out);
 return out;
}
const frame=cmd=>send(cmd).split('|');
const start=(mob,deck='Anger')=>frame(mob+'|'+deck+',DefendIronclad,DefendIronclad,DefendIronclad,DefendIronclad,DefendIronclad|80|80||ABCD1122');
const test=process.argv[2];
if(test==='segment'){
 start('DecimillipedeElite');frame('dev,hp,1,1');frame('0,0');
 assert.equal(frame('end')[14].split(',').length,2);
 assert.match(frame('end')[14],/SegmentFront~25~/);
}else if(test==='sleep'){
 start('SlumberingBeetleNormal');
 assert.match(frame('end')[14],/~15~PlatingPower/);
}else if(test==='thorns'){
 start('NibbitsWeak');frame('dev,ThornsPower,0,15');frame('dev,hp,1,1');
 const out=frame('end');assert.equal(out[1],'win');assert.ok(!out[24].includes('next'));
}else{
 start('NibbitsNormal','Anger,Offering,Anger,Anger,Anger,Stomp');frame('0,0');
 let f=frame('0,0');assert.equal(f[5],'5');assert.equal(f[20].split(',')[3],'3');
 f=frame('0,0');assert.equal(f[20].split(',')[2],'2');
}
console.log('PASS',test);process.exit(0)
