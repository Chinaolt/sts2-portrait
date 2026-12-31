import * as S from '@esotericsoftware/spine-core'
import fs from "node:fs"
const load=n=>fs.readFileSync("art-tools/"+n)
function bake(item){
 const atlas=new S.TextureAtlas(load("rig.atlas").toString())
 const data=new S.SkeletonBinary(new S.AtlasAttachmentLoader(atlas)).readSkeletonData(new Uint8Array(load("rig.skel")))
 const sk=new S.Skeleton(data)
 if(process.argv[2]){
  if(!data.findSkin(process.argv[2])){console.error(data.skins.map(sk=>sk.name).join());process.exit(2)}
  sk.setSkinByName(process.argv[2]);sk.setSlotsToSetupPose()
 }
 const anim=data.animations.find(a=>a.name===process.env.POSE_ANIM)||data.animations.find(a=>/^idle$/i.test(a.name))||data.animations.find(a=>/idle/i.test(a.name))
 if(anim)anim.apply(sk,0,0.17,true,[],1,S.MixBlend.replace,S.MixDirection.mixIn)
 sk.updateWorldTransform(S.Physics.update)
 const imgs=atlas.pages.map((p,i)=>({w:p.width,h:p.height,pix:load(i+".rgba")}))
 const parts=[]
 for(const slot of sk.drawOrder){
  const a=slot.getAttachment()
  if(!a||slot.color.a<.1||!slot.bone.active||!a.region||!a.uvs)continue
  const mesh=a instanceof S.MeshAttachment
  const v=new Float32Array(a.uvs.length)
  if(mesh)a.computeWorldVertices(slot,0,v.length,v,0,2)
  else a.computeWorldVertices(slot,v,0,2)
  const page=imgs[atlas.pages.indexOf(a.region.page)]
  parts.push({v,uv:a.uvs,tr:mesh?a.triangles:[0,1,2,2,3,0],page,col:slot.color})
 }
 const xs=[],ys=[]
 for(const {v} of parts)for(let j=0;j<v.length;j+=2){xs.push(v[j]);ys.push(v[j+1])}
 if(!xs.length)throw Error("empty pose")
 const x0=Math.min(...xs),y0=Math.max(...ys),w=Math.max(...xs)-x0,h=y0-Math.min(...ys),s=720/Math.max(w,h)
 const W=Math.ceil(w*s),H=Math.ceil(h*s),pix=Buffer.alloc(W*H*4)
 for(const {v,uv,tr,page,col} of parts){
  for(let j=0;j<v.length;j+=2){v[j]=(v[j]-x0)*s;v[j+1]=(y0-v[j+1])*s}
  for(let j=0;j<tr.length;j+=3){
   const a=2*tr[j],b=2*tr[j+1],c=2*tr[j+2]
   const ax=v[a],ay=v[a+1],bx=v[b],by=v[b+1],cx=v[c],cy=v[c+1]
   const d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
   if(Math.abs(d)<.001)continue
   const maxX=Math.min(W,Math.ceil(Math.max(ax,bx,cx))),maxY=Math.min(H,Math.ceil(Math.max(ay,by,cy)))
   for(let y=Math.max(0,Math.floor(Math.min(ay,by,cy)));y<maxY;y++)
    for(let x=Math.max(0,Math.floor(Math.min(ax,bx,cx)));x<maxX;x++){
     const u=((by-cy)*(x+.5-cx)+(cx-bx)*(y+.5-cy))/d
     const t=((cy-ay)*(x+.5-cx)+(ax-cx)*(y+.5-cy))/d
     const r=1-u-t
     if(u<0||t<0||r<0)continue
     const px=Math.floor((uv[a]*u+uv[b]*t+uv[c]*r)*page.w),py=Math.floor((uv[a+1]*u+uv[b+1]*t+uv[c+1]*r)*page.h)
     const m=4*(py*page.w+px),q=4*(y*W+x),alpha=page.pix[m+3]/255*col.a
     if(!alpha)continue
     const bg=pix[q+3]/255*(1-alpha),result=alpha+bg
     for(let z=0;z<3;z++)pix[q+z]=(page.pix[m+z]*alpha*(z==0?col.r:z==1?col.g:col.b)+pix[q+z]*bg)/result
     pix[q+3]=255*result
    }
  }
 }
 fs.writeFileSync("art-tools/out.rgba",pix)
 console.log(W,H,anim?.name)
}
bake()
