"use strict";
function showShape(model,degree,shadow){
  const scale=16,W=320,H=192;
  const a=degree*Math.PI/180;
  const c=degree===90?0:Math.cos(a), s=Math.sin(a);
  const colors=["#b1cf8d","#deb180","#8fa875","#b48a5a"];
  const rows=Array.from({length:10},()=>[]);
  for(const [x,y,z] of model.voxels)rows[y].push([x,z]);
  function slab(origin,direction,lo){
    if(direction===0)return origin>=lo&&origin<lo+1?[-Infinity,Infinity]:null;
    const a=(lo-origin)/direction,b=(lo+1-origin)/direction;
    return a<b?[a,b]:[b,a];
  }
  let rects=[];
  for(const [y,points] of rows.entries()){
    let last=-1,start=0;
    for(let i=0;i<=W;i++){
      const u=(i+.5-W/2)/scale;
      let near=Infinity,shade=-1;
      if(i<W)for(const [x,z] of points){
        const xx=slab(c*u+6.5,-s,x);
        if(!xx)continue;
        const zz=slab(s*u+7.5,c,z);
        if(!zz)continue;
        const d=Math.max(xx[0],zz[0]), far=Math.min(xx[1],zz[1]);
        if(d<far&&d<near){
          near=d;
          shade=shadow?0:(xx[0]>zz[0]?1:0)+(d>0?2:0);
        }
      }
      if(shade!==last){
        if(last>=0)rects.push('<rect x="'+start+'" y="'+(16+y*scale)+'" width="'+(i-start)+'" height="'+scale+'" fill="'+(shadow?"#f5e8ce":colors[last])+'"/>');
        start=i;last=shade;
      }
    }
  }
  return rects.join("");
}

function turntable(model,doc){
  const el=id=>doc.getElementById(id), angle=el("angle"), flat=el("flat");
  function paint(){
    const value=Number(angle.value), name=value===0?"Frog view":value===90?"Kettle view":"Between shadows";
    el("shape").innerHTML=showShape(model,value,flat.checked);
    el("readout").textContent=name+" · "+value+"°";
    el("poster").setAttribute("aria-label",name+" at "+value+" degrees");
    el("frog").setAttribute("aria-pressed",String(value===0));
    el("kettle").setAttribute("aria-pressed",String(value===90));
  }
  for(const [id,v] of [["frog","0"],["kettle","90"]]){
    el(id).addEventListener("click",()=>{angle.value=v;paint();});
  }
  angle.addEventListener("input",paint);
  flat.addEventListener("change",paint);
  paint();
}

if(typeof module!=="undefined"){
  module.exports={showShape,turntable};
  if(require.main===module){
    const fs=require("node:fs"),path=require("node:path");
    const model=JSON.parse(fs.readFileSync(path.join(__dirname,"model.json"),"utf8"));
    const template=fs.readFileSync(path.join(__dirname,"turntable.html.in"),"utf8");
    const engine=fs.readFileSync(__filename,"utf8").split("\nif(typeof module")[0];
    process.stdout.write(template.replace("<!-- FIRST -->",()=>showShape(model,0,false))
      .replace("/* MODEL */",()=>JSON.stringify({voxels:model.voxels}))
      .replace("/* ENGINE */",()=>engine));
  }
}
