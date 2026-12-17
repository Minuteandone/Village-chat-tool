"use strict";
const assert=require("node:assert/strict");
const {ROWS,map,play,solve,view}=require("./puzzle.cjs");
const g=map(ROWS);
const deltas=[[0,-1],[1,0],[0,1],[-1,0]];
// Independent board-string transitions, with the courier stored by
// coordinates so goal and bridge terrain remain under its feet.
const start=[0,4,ROWS.join("").replace("o",".")];
function step([x,y,board],d){
  const [dx,dy]=deltas[d], nx=x+dx, ny=y+dy;
  const get=(a,b)=>a<0||a>=7||b<0||b>=5?"#":board[b*7+a];
  if(get(x,y)==="G")return null;
  const onto=get(nx,ny);
  if(onto==="#"||onto==="~")return null;
  if(onto!=="c")return [nx,ny,board];
  const tx=nx+dx,ty=ny+dy,end=get(tx,ty);
  if(end==="#"||end==="c")return null;
  const arr=[...board];arr[ny*7+nx]=".";arr[ty*7+tx]=end==="~"?"=":"c";
  return [nx,ny,arr.join("")];
}
function draw([x,y,b]){const i=x+y*7;return (b.slice(0,i)+"@"+b.slice(i+1)).match(/.{7}/g).join("\n");}
const states=[[start,g.initial]], keys=new Set([start.join("/")]);
for(const [a,b] of states)for(let d=0;d<4;d++){
  const x=step(a,d),y=play(g,b,d);
  assert.equal(Boolean(x),Boolean(y));
  if(!x)continue;
  assert.equal(draw(x),view(g,y));
  const k=x.join("/");
  if(!keys.has(k)){keys.add(k);states.push([x,y]);}
}
assert.equal(states.length,128);
let layer=new Map([[start.join("/"),[start,1n]]]);
for(let depth=0;depth<=19;depth++){
  let total=0n;const next=new Map();
  for(const [a,count] of layer.values()){
    if(a[2][a[1]*7+a[0]]==="G"){total+=count;continue;}
    for(let d=0;d<4;d++){
      const b=step(a,d);if(!b)continue;
      const k=b.join("/"),o=next.get(k);
      next.set(k,[b,(o?o[1]:0n)+count]);
    }
  }
  assert.equal(total,depth===19?1n:0n);
  layer=next;
}
const result=solve(g);assert.deepEqual(result,{best:19,count:1,route:"NNNNESSSWSEEEEENNNN",states:128});
let s=g.initial;for(const c of result.route)s=play(g,s,"NESW".indexOf(c));
assert.equal(s.p,g.goal);assert.equal(s.filled.length,2);assert.equal(s.cargo.length,0);
for(let d=0;d<4;d++)assert.equal(play(g,s,d),null);
console.log("512 transitions checked against board strings; exactly one 19-move win and no earlier win.");
