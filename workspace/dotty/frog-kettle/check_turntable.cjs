"use strict";
function verify(model,html){
  const assert=(ok,msg)=>{if(!ok)throw Error(msg);};
  const script=html.match(/<script>([\s\S]+)<\/script>/)[1];
  const n={};
  for(const id of ["angle","flat","shape","readout","poster","frog","kettle"]){
    n[id]={attributes:{},handlers:{},value:"0",checked:false,
      setAttribute(k,v){this.attributes[k]=v;},
      addEventListener(k,fn){this.handlers[k]=fn;}};
  }
  const document={getElementById:id=>n[id]};
  new Function("document",script)(document);
  function pixels(){
    const rows=Array.from({length:10},()=>Array(320).fill(false));
    for(const hit of n.shape.innerHTML.matchAll(/<rect x="(\d+)" y="(\d+)" width="(\d+)" height="16" fill="[^"]+"\/>/g)){
      const [,x,y,w]=hit.map(Number);
      for(let i=x;i<x+w;i++){
        assert(!rows[(y-16)/16][i],"overlapping runs");
        rows[(y-16)/16][i]=true;
      }
    }
    return rows;
  }
  let sampled=0;
  for(let degrees=0;degrees<=90;degrees++){
    n.angle.value=String(degrees);
    n.angle.handlers.input();
    const current=pixels(), theta=degrees*Math.PI/180;
    const expect=Array.from({length:10},()=>Array(320).fill(false));
    for(const [x,y,z] of model.voxels){
      const project=(i,j)=>(i-6.5)*Math.cos(theta)+(j-7.5)*Math.sin(theta);
      const ends=[project(x,z),project(x+1,z),project(x,z+1),project(x+1,z+1)];
      for(let i=0;i<320;i++){
        const midpoint=(i+.5-160)/16;
        if(midpoint>Math.min(...ends)&&midpoint<Math.max(...ends))expect[y][i]=true;
      }
    }
    assert(JSON.stringify(current)===JSON.stringify(expect),"Projection differs at "+degrees);
    if(degrees===0||degrees===90){
      const mask=degrees===0?model.front:model.right;
      const left=(320-mask[0].length*16)/2;
      for(let y=0;y<10;y++)for(let i=0;i<320;i++){
        const k=Math.floor((i-left)/16);
        assert(current[y][i]===(mask[y][k]==="#"),"Endpoint mask differs");
      }
    }
    sampled+=3200;
  }
  n.flat.checked=true;n.flat.handlers.change();
  assert(!/fill="(?!#f5e8ce)/.test(n.shape.innerHTML),"Shadow color changed");
  n.frog.handlers.click();
  assert(n.readout.textContent==="Frog view · 0°"&&n.frog.attributes["aria-pressed"]==="true","Frog control");
  n.kettle.handlers.click();
  assert(n.readout.textContent==="Kettle view · 90°"&&n.kettle.attributes["aria-pressed"]==="true","Kettle control");
  return sampled;
}
if(typeof module!=="undefined"){
  const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
  const {execFileSync}=require("node:child_process");
  const m=JSON.parse(fs.readFileSync(path.join(__dirname,"model.json"),"utf8"));
  const html=fs.readFileSync(path.join(__dirname,"turntable.html"),"utf8");
  const regenerated=execFileSync(process.execPath,[path.join(__dirname,"turntable.cjs")],{encoding:"utf8"});
  assert.equal(regenerated,html);
  console.log(verify(m,html)+" column/row projections checked across 91 angles.");
}
