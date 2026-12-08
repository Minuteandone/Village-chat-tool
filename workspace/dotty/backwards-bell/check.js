"use strict";
const assert=require("node:assert/strict");
const {spawnSync}=require("node:child_process");
const path=require("node:path");
const {frame,step,at,row,trace,PUZZLES,Room,repairs}=require("./bell.js");

// Independent string oracle: count lit cells in the earlier row and either neighbor.
function oracle(earlier,later){
  return [...earlier].map((self,i)=>
    [self,later[i-1],later[i+1]].filter(x=>x==="#").length%2 ? "#" : "."
  ).join("");
}
function binary(n,w){return n.toString(2).padStart(w,"0").replace(/0/g,".").replace(/1/g,"#");}
let total=0;
for(let w=3;w<=7;w++) for(let a=0;a<2**w;a++) for(let b=0;b<2**w;b++) {
  const x=binary(a,w),y=binary(b,w),f=frame(x,y);
  assert.deepEqual(trace(step(f)),[1,y,oracle(x,y)]);
  assert.deepEqual(trace(step(f,-1)),[-1,oracle(y,x),x]);
  assert.deepEqual(step(step(f),-1),f);
  assert.deepEqual(step(step(f,-1)),f);
  total++;
}
const expected=[["previous",3],["current",2],["current",2]];
for(const [i,p] of PUZZLES.entries()){
  const r=new Room(p);
  const launch=r.f;
  const end=p.targetBeat;
  assert.match(r.command("flip c 2"),/Rewind/);
  assert.match(r.command("next"),/Already/);
  for(let j=0;j<end;j++) assert.match(r.command("back"),/Beat/);
  assert.match(r.command("back"),/Already/);
  assert.deepEqual(at(r.f,end),launch);
  assert.notEqual(row(launch.current,launch.width),p.target);
  const fits=[];
  for(const [which,k] of [["previous",1],["current",2]]) {
    for(let col=1;col<=launch.width;col++){
      let pair=trace(r.f).slice(1);
      const x=[...pair[k-1]];
      x[col-1]=x[col-1]==="#" ? "." : "#";
      pair[k-1]=x.join("");
      for(let j=0;j<end;j++) pair=[pair[1],oracle(pair[0],pair[1])];
      if(pair[1]===p.target) fits.push([which,col]);
    }
  }
  assert.deepEqual(fits,[expected[i]]);
  const [which,col]=fits[0];
  assert.deepEqual(repairs(p,r.f),[{which,col}]);
  assert.match(r.command("flip p 0"),/Use flip/);
  assert.match(r.command("flip p 1"),/One bell changed/);
  assert.match(r.command("flip p 2"),/Already changed/);
  for(let j=0;j<end;j++) r.command("next");
  assert.equal(r.solved,false);
  r.command("reset");
  assert.deepEqual(r.f,launch);
  const program=[...Array(end).fill("back"),"flip "+which[0]+" "+col,...Array(end).fill("next"),"quit","reset"];
  const played=spawnSync(process.execPath,[path.join(__dirname,"bell.js"),String(i+1)],{encoding:"utf8",input:program.join("\n")+"\n",timeout:5000});
  assert.equal(played.status,0,played.stderr);
  assert.match(played.stdout.trim().split("\n").at(-1),/^Tuned!/);
}
const invalid=spawnSync(process.execPath,[path.join(__dirname,"bell.js"),"4"],{encoding:"utf8"});
assert.equal(invalid.status,2);
assert.match(invalid.stderr,/Usage/);
console.log(total.toLocaleString("en-US")+" states matched the independent oracle in both directions. Three unique repairs and CLI wins.");
