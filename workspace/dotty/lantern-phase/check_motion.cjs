"use strict";
const fs=require("node:fs"),assert=require("node:assert/strict"),vm=require("node:vm"),crypto=require("node:crypto");
const html=fs.readFileSync("motion.html","utf8");
const raw=html.match(/<script id="mask" type="application\/json">(.+?)<\/script>/)[1],gray=Buffer.from(JSON.parse(raw),"base64");
const report=JSON.parse(fs.readFileSync("phases.json","utf8"));
assert.equal(crypto.createHash("sha256").update(gray).digest("hex"),report.mask_sha256);
const cells={mask:{textContent:raw}},frames={};
const get=id=>cells[id]??={textContent:"",value:"0",checked:false,hidden:true,attrs:{},ev:{},
 setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this.ev[k]=f},
 getContext(kind){assert.equal(kind,"2d");return {
  createImageData(w,h){return {data:new Uint8ClampedArray(w*h*4),width:w,height:h}},
  putImageData(data,x,y){assert(x===0&&y===0);frames[id]=data},
 }}};
const ctx=vm.createContext({document:{getElementById:get},atob:s=>Buffer.from(s,"base64").toString("latin1")});
vm.runInContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],ctx);
const screen=[[0,2],[3,1]];
function expected(x,y,dx,dy){
 const sx=(x+dx+8)%4,sy=(y+dy+8)%4;
 const rank=4*screen[sy%2][sx%2]+screen[Math.floor(sy/2)][Math.floor(sx/2)];
 return Math.floor(gray[y*56+x]/16+.5)>rank;
}
const mine=vm.runInContext("phase",ctx);
let checks=0;
for(let dy=-7;dy<=7;dy++)for(let dx=-7;dx<=7;dx++){
 const bits=mine(dx,dy);
 let change=0,light=0;
 for(let y=0;y<56;y++)for(let x=0;x<56;x++){
  const on=expected(x,y,dx,dy),i=y*56+x;
  assert.equal(bits[i],Number(on));checks++;
  light+=on;change+=on!==expected(x,y,0,0);
 }
 const phase=report.phases.find(p=>p.dx===(dx+8)%4&&p.dy===(dy+8)%4);
 assert.equal(change,phase.changed);assert.equal(light,phase.lit);
}
assert(!get("app").hidden);
const click=id=>get(id).ev.click();
const color=(name,x,y)=>Array.from(frames[name].data.slice(4*(72*y+x),4*(72*y+x)+4));
const gold=[255,214,144,255],dark=[27,37,45,255],pink=[237,113,154,255];
function draw(dx,dy,mark){
 for(const kind of ["ride","fixed"]){
  assert.equal(frames[kind].width,72);
  assert.equal(frames[kind].height,72);
  for(let wy=0;wy<72;wy++)for(let wx=0;wx<72;wx++){
   const x=wx-8-dx,y=wy-8-dy;
   let expect=dark;
   if(x>=0&&x<56&&y>=0&&y<56){
    const old=expected(x,y,0,0);
    if(kind==="ride")expect=old?gold:dark;
    else{const now=expected(x,y,dx,dy);expect=mark&&(old!==now)?pink:now?gold:dark}
   }
   assert.deepEqual(color(kind,wx,wy),expect);
  }
 }
}
draw(0,0,false);
click("right");draw(1,0,false);assert.match(get("status").textContent,/509 gold pixels, 632 local changes/);
get("diff").checked=true;get("diff").ev.change();draw(1,0,true);
for(let i=0;i<3;i++)click("right");
draw(4,0,true);assert.match(get("status").textContent,/Fixed grid: 501 gold pixels, 0 local changes/);
get("x").value="-7";get("y").value="7";get("y").ev.input();draw(-7,7,true);
assert.equal(get("left").attrs["aria-disabled"],"true");
assert.equal(get("down").attrs["aria-disabled"],"true");
click("down");assert.equal(get("y").value,"7");
click("reset");draw(0,0,true);
console.log(checks+" exact local pixels plus independent translated canvas pixels, highlight, step bounds and reset.");
