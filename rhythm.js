// Durations here are wall-clock milliseconds at 1×.
function phaseTitle(title,round){
 if(title!=="战斗开始")sfx.play(title==="敌方回合"?"enemy_turn":"player_turn",.58,240);
 if(quietFX())return Promise.resolve();
 const band=document.createElement("div");
 band.className="phaseTitle";band.textContent=title;
 if(round){
  const sub=document.createElement("small");sub.textContent="第 "+round+" 回合";band.append(sub)
 }
 document.body.append(band);
 const ms=round?1530:1220;
 const anim=band.animate([{opacity:0,transform:"scale(.88)"},{opacity:1,transform:"scale(1)",offset:.2},{opacity:1,offset:.72},{opacity:0,transform:"scale(1.04)"}],{duration:ms/playback.speed,easing:"ease-out"});
 return anim.finished.finally(()=>band.remove())
}
function flareTrail(parent,from,to,ms=560){
 const [x,y]=from,[u,v]=to,dx=u-x,dy=v-y;
 const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg");
 svg.classList.add("flareTrail");svg.setAttribute("viewBox","0 0 "+innerWidth+" "+innerHeight);
 const d="M"+x+" "+y+" Q"+(x+dx*.8)+" "+Math.max(8,Math.min(y,v)-Math.abs(dx)*.52)+" "+u+" "+v;
 const parts=[];
 for(const [color,width,length] of [["#ed4e0c88",11,.38],["#ff9328",5,.26],["#fff9bc",3,.12]]){
  const path=document.createElementNS(ns,"path");svg.append(path);
  path.setAttribute("d",d);path.setAttribute("pathLength","1");path.setAttribute("stroke",color);path.setAttribute("stroke-width",width);
  path.setAttribute("stroke-dasharray",length+" 2");
  parts.push(path.animate([{strokeDashoffset:String(length),opacity:0},{opacity:1,offset:.15},{opacity:1,offset:.86},{strokeDashoffset:"-1",opacity:0}],{duration:ms/playback.speed,easing:"ease-in-out",fill:"both"}).finished)
 }
 parent.append(svg);
 return Promise.all(parts).finally(()=>svg.remove())
}
async function stars(piece,up){
 const count=piece.parentNode.querySelectorAll(".piece").length>4?10:21;
 const particles=[];
 for(let i=0;i<count;i++){
  const star=document.createElement("i");star.className="forgeStar";piece.append(star);
  const angle=i*2.4,x=Math.cos(angle),y=Math.sin(angle),w=piece.offsetWidth;
  star.style.cssText="left:"+(50+x*36)+"%;top:"+(50+y*38)+"%;width:"+(8+i%5*3)+"px;color:"+(up?(i%2?"#fff6a4":"#acffbb"):"#a8c8ee");
  const end="translate("+x*w*.29+"px,"+(up?y*w*.42:w*.65)+"px) scale(.15)";
  particles.push(star.animate([{opacity:0,transform:"scale(0)"},{opacity:1,transform:"scale(1.25)",offset:.28},{opacity:.95,offset:.55},{opacity:0,transform:end}],{delay:i%7*45/playback.speed,duration:680/playback.speed,fill:"both"}).finished.finally(()=>star.remove()))
 }
 await Promise.all(particles)
}
