// Vacancy Press: verify the ring invariant independently of shortest paths.
const loops=[[0,1,4,3],[1,2,5,4]];
function turn(s,k,back=false){const l=loops[k];if(!l.some(i=>s[i]==="."))return null;let a=[...s];l.forEach((v,i)=>a[l[(i+(back?3:1))%4]]=s[v]);return a.join("")}
function catalog(goal){
let d=new Map([[goal,[0,1,""]]]),q=[goal];
for(const s of q)for(let k=0;k<2;k++){let p=turn(s,k,true);if(!p)continue;let [n,c,r]=d.get(s),old=d.get(p);if(!old){d.set(p,[n+1,c,"LR"[k]+r]);q.push(p)}else if(old[0]===n+1)old[1]+=c}
return d
}

function literal(s,k) {
 return k===0 ? ([s[0],s[1],s[3],s[4]].includes(".")?s[3]+s[0]+s[2]+s[4]+s[1]+s[5]:null)
 : ([s[1],s[2],s[4],s[5]].includes(".")?s[0]+s[4]+s[1]+s[3]+s[5]+s[2]:null);
}
function forward(start,goal) {
 let layer=new Map([[start,1]]), seen=new Set([start]);
 for (let n=0;layer.size;n++){
   if(layer.has(goal))return [n,layer.get(goal)];
   const next=new Map();
   for(const [s,c] of layer)for(let k=0;k<2;k++){const t=literal(s,k);if(t!==null&&!seen.has(t))next.set(t,(next.get(t)||0)+c)}
   for(const t of next.keys())seen.add(t);layer=next;
 }
 return null;
}
function* each(s, prefix="") {
 if(!s.length){yield prefix;return;}
 for(const c of new Set(s)) {const i=s.indexOf(c);yield* each(s.slice(0,i)+s.slice(i+1),prefix+c)}
}

const mask=s=>s.replace(/[^.]/g,"X");
const cases=[
 {goal:"A.CDEF",ring:[0,2,5,4,3],mirror:false,total:30},
 {goal:"A.CD.F",ring:[0,5,2,3],mirror:true,total:120}
];
function routes(goal){
 const root=mask(goal), next=new Map([[root,""]]), queue=[root];
 for(const s of queue)for(let k=0;k<2;k++){
   const t=turn(s,k,true);
   if(t!==null&&!next.has(t)){next.set(t,"LR"[k]+next.get(s));queue.push(t)}
 }
 return next;
}
function necklace(word,mirror){
 const words=[word];if(mirror)words.push([...word].reverse().join(""));
 return words.flatMap(w=>[...w].map((_,i)=>w.slice(i)+w.slice(0,i))).sort()[0];
}
function key(s,c,r){
 const route=r.get(mask(s));if(route===undefined)return null;
 for(const m of route)s=literal(s,"LR".indexOf(m));
 return necklace(c.ring.map(i=>s[i]).join(""),c.mirror);
}
function verify(c){
 const r=routes(c.goal), d=catalog(c.goal), target=key(c.goal,c,r);
 let nodes=0,edges=0,matches=0;
 for(const s of each(c.goal)){
  const id=key(s,c,r);
  if((id===target)!==d.has(s))throw Error("Classification differs: "+s);
  nodes++;matches+=id===target;
  for(const k of [0,1]){
   const t=literal(s,k);if(!t)continue;
   edges++;if(key(t,c,r)!==id)throw Error("Ring changed: "+s+" "+k);
  }
 }
 if(matches!==c.total)throw Error("Unexpected orbit size");
 return {nodes,edges,patterns:r.size,matchingTarget:matches,componentSize:matches};
}

const args=process.argv.slice(2);
if(!args.length) console.log(JSON.stringify(cases.map(verify),null,2));
else if(args.length===1){
 const s=args[0].toUpperCase().replace(/[ /]/g,"");
 const c=cases.find(x=>[...x.goal].sort().join("")===[...s].sort().join(""));
 if(!c){console.error("Use exactly the letters and dots of a target tray.");process.exitCode=2}
 else {
  const r=routes(c.goal);
  const a=key(s,c,r), b=key(c.goal,c,r);
  console.log(a===b?"Reachable.":a===null?"Impossible: gaps cannot reach the target positions.":"Impossible: different ring order.");
  if(a!==null) console.log("Tray ring: "+a+" · target ring: "+b);
 }
} else {console.error("Pass one tray (or no arguments to run the audit).");process.exitCode=2}
