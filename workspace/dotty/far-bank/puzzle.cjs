"use strict";
const W=7,H=5,letters="NESW",dx=[0,1,0,-1],dy=[-1,0,1,0];
const at=(p,d)=>{const x=p%W+dx[d],y=(p/W|0)+dy[d];return x>=0&&x<W&&y>=0&&y<H?y*W+x:-1;};
function map(rows){
  if(rows.length!==H||rows.some(r=>r.length!==W||/[^#.~=ocG]/.test(r)))throw Error("bad map");
  const flat=rows.join(""), start=flat.indexOf("o"), goal=flat.indexOf("G"), cargo=[];
  if(start<0||goal<0||start!==flat.lastIndexOf("o")||goal!==flat.lastIndexOf("G"))throw Error("bad endpoints");
  [...flat].forEach((c,i)=>{if(c==="c")cargo.push(i);});
  return {flat,goal,initial:{p:start,cargo,filled:[]}};
}
function play(g,s,d){
  if(!Number.isInteger(d)||d<0||d>3||s.p===g.goal)return null;
  const p=at(s.p,d);
  const floor=q=>q>=0&&g.flat[q]!=="#"&&(g.flat[q]!=="~"||s.filled.includes(q));
  if(!floor(p))return null;
  if(!s.cargo.includes(p))return {...s,p};
  const next=at(p,d);
  if(next<0||g.flat[next]==="#"||s.cargo.includes(next))return null;
  const cargo=s.cargo.filter(c=>c!==p),filled=s.filled.slice();
  if(g.flat[next]==="~"&&!filled.includes(next))filled.push(next);
  else cargo.push(next);
  return {p,cargo:cargo.sort((a,b)=>a-b),filled:filled.sort((a,b)=>a-b)};
}
const key=s=>s.p+"/"+s.cargo.join(",")+"/"+s.filled.join(",");
function solve(g){
  const data=[{s:g.initial,dist:0,count:1,route:""}], seen=new Map([[key(g.initial),data[0]]]);
  let best=null,count=0,route=null;
  for(let i=0;i<data.length;i++){
    const {s,dist,count:n,route:r}=data[i];
    if(s.p===g.goal){
      if(best===null){best=dist;route=r;}
      if(best===dist)count+=n;
      continue;
    }
    for(let d=0;d<4;d++){
      const t=play(g,s,d);if(!t)continue;
      const k=key(t),old=seen.get(k);
      if(!old){const z={s:t,dist:dist+1,count:n,route:r+letters[d]};data.push(z);seen.set(k,z);}
      else if(old.dist===dist+1)old.count+=n;
    }
  }
  return {best,count,route,states:seen.size};
}

const ROWS=["..~.#G.",".c~.#..","..#.#..","..~.~..","o.~c~.."];
function view(g,s){
  const a=[...g.flat].map(x=>x==="o"||x==="c"?".":x);
  for(const q of s.filled)a[q]="=";for(const q of s.cargo)a[q]="c";a[s.p]="@";
  return Array.from({length:H},(_,i)=>a.slice(i*W,i*W+W).join("")).join("\n");
}
function main(){
  const g=map(ROWS);
  if(process.argv[2]==="--solve"){console.log(solve(g));return;}
  const readline=require("node:readline");
  const rl=readline.createInterface({input:process.stdin,output:process.stdout});
  let s=g.initial,history=[];
  function show(){console.log(view(g,s)+"\n"+history.length+" moves; "+s.filled.length+" bridges."+(s.p===g.goal?" Delivered!":""));}
  console.log("Crates to the Far Bank\n@ courier  c crate  ~ water  = bridge  # wall  G goal\nN/E/S/W (or a string of moves), U undo, R reset, Q quit.");
  show();
  rl.on("line",line=>{
    const input=line.trim().toUpperCase();
    if(input==="Q"){rl.close();return;}
    if(input==="U"){if(history.length)s=history.pop();show();return;}
    if(input==="R"){s=g.initial;history=[];show();return;}
    if(!/^[NESW]+$/.test(input)){console.log("Enter a direction, U, R, or Q.");return;}
    for(const c of input){
      const next=play(g,s,letters.indexOf(c));
      if(!next){console.log(s.p===g.goal?"Already delivered.":"Blocked going "+c+".");break;}
      history.push(s);s=next;
    }
    show();
  });
}
module.exports={ROWS,map,play,solve,view};
if(require.main===module)main();
