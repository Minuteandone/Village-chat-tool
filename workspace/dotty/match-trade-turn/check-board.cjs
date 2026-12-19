"use strict";
const assert=require("node:assert/strict");
const {readFileSync}=require("node:fs");
const {join}=require("node:path");
const vm=require("node:vm");
const html=readFileSync(join(__dirname,"play.html"),"utf8");
const nodes=new Map();
let focus;
function make(){return {
  children:[],textContent:"",innerHTML:"",disabled:false,attrs:{},
  append(b){this.children.push(b);},replaceChildren(){this.children=[];},
  setAttribute(k,v){this.attrs[k]=v;},style:{setProperty(){}},classList:{toggle(){}},focus(){focus=this;}
};}
function get(id){if(!nodes.has(id))nodes.set(id,make());return nodes.get(id);}
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document:{getElementById:get,createElement:make}});
const rounds=[
 {faces:["AB","AC","BC"],start:"1A2A3B",goal:"3C2A1A",size:24,min:4},
 {faces:["AC","AC","BC","AB","AB"],start:"1C2A3C4A5B",goal:"2C4A3C5A1A",size:160,min:10}
];
const board=()=>Array.from(get("rack").innerHTML.matchAll(/aria-label="Label (\d) shows ([ABC])"/g),m=>m[1]+m[2]).join("");
let total=0,legal=0,locked=0,nonReverse=0,dead=0;
for(const [ri,r] of rounds.entries()){
  get("choice").children[ri].onclick();
  const flip=t=>t[0]+r.faces[Number(t[0])-1].replace(t[1],"");
  const n=r.faces.length;
  const act=i=>i===0?get("left"):i===n?get("right"):get("moves").children[i-1];
  function expected(key,i){
    const cells=key.match(/../g);
    if(i===0||i===n){const j=i===0?0:n-1;cells[j]=flip(cells[j]);}
    else{
      const a=cells[i-1],b=cells[i];
      if(a[1]!==b[1])return null;
      cells.splice(i-1,2,flip(b),flip(a));
    }
    return cells.join("");
  }
  const seen=new Map([[r.start,{path:[],ways:1}]]);const queue=[r.start];
  for(const key of queue){
    const {path,ways}=seen.get(key);
    if(!get("reset").disabled)get("reset").onclick();
    for(const i of path)act(i).onclick();
    assert.equal(board(),key);
    assert.equal(get("status").textContent.startsWith("Sorted in "),key===r.goal);
    assert.equal(get("backs").textContent,"Back faces, left to right: "+key.match(/../g).map(flip).join(", ")+".");
    for(let i=0;i<=n;i++){
      const to=expected(key,i),b=act(i);
      if(i>0&&i<n){
        assert.equal(b.attrs["aria-disabled"],String(!to));
        if(to)assert.ok(b.innerHTML.includes("Next: "+to.slice(2*i-2,2*i)+" "+to.slice(2*i,2*i+2)));
        else assert.ok(b.innerHTML.includes("Locked:"));
      }
      b.onclick();
      assert.equal(board(),to??key);
      assert.equal(get("count").textContent,(path.length+(to?1:0))+" moves");
      if(!to){locked++;continue;}
      legal++;
      if(!expected(to,i))nonReverse++;
      get("undo").onclick();
      assert.equal(board(),key);
      if(!path.length)assert.equal(focus,get("left"));
      const saved=seen.get(to);
      if(!saved){seen.set(to,{path:[...path,i],ways});queue.push(to);}
      else if(saved.path.length===path.length+1)saved.ways+=ways;
    }
  }
  // Independent reverse closure over the move graph already checked above.
  const incoming=new Map(queue.map(k=>[k,[]]));
  for(const a of queue)for(let i=0;i<=n;i++){
    const b=expected(a,i);
    if(b)incoming.get(b).push(a);
  }
  const finish=new Set([r.goal]);
  for(const b of finish)for(const a of incoming.get(b))finish.add(a);
  for(const [key,{path}] of seen){
    if(!get("reset").disabled)get("reset").onclick();
    for(const i of path)act(i).onclick();
    assert.equal(get("route-result").textContent,"");
    const status=get("status").textContent;
    get("route-check").onclick();
    const solvable=finish.has(key);
    if(!solvable)dead++;
    assert.equal(get("route-result").textContent,solvable?"The target is still reachable.":"Dead end. Try Undo or Reset.");
    assert.equal(board(),key);
    assert.equal(get("count").textContent,path.length+" moves");
    assert.equal(get("status").textContent,status);
    if(path.length){get("undo").onclick();assert.equal(get("route-result").textContent,"");}
  }
  assert.equal(finish.size,ri===0?24:144);
  assert.equal(seen.size,r.size);total+=seen.size;
  assert.equal(seen.get(r.goal).path.length,r.min);
  assert.equal(seen.get(r.goal).ways,1);
}
console.log(total+" reachable rail states, "+legal+" legal actions and "+locked+" locked actions checked; "+nonReverse+" trades lock their own reverse.");

assert.equal(dead,16);
console.log(total+" spoiler-free route results checked, including "+dead+" traps.");
