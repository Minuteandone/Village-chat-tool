const loops=[[0,1,4,3],[1,2,5,4]];
function turn(s,k,back=false){const l=loops[k];if(!l.some(i=>s[i]==="."))return null;let a=[...s];l.forEach((v,i)=>a[l[(i+(back?3:1))%4]]=s[v]);return a.join("")}
function catalog(goal){
let d=new Map([[goal,[0,1,""]]]),q=[goal];
for(const s of q)for(let k=0;k<2;k++){let p=turn(s,k,true);if(!p)continue;let [n,c,r]=d.get(s),old=d.get(p);if(!old){d.set(p,[n+1,c,"LR"[k]+r]);q.push(p)}else if(old[0]===n+1)old[1]+=c}
return d
}

const cards=[
 {name:"First pull",start:"C.FADE",goal:"A.CDEF",n:2,count:1},
 {name:"Closing time",start:"EC.FAD",goal:"A.CDEF",n:9,count:1},
 {name:"Spare gap",start:"CA..FD",goal:"A.CD.F",n:10,count:14}
];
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
function audit(){
 let report={};
 for(const [goal,expected] of [["A.CDEF",30],["A.CD.F",120]]){
  const d=catalog(goal);if(d.size!==expected)throw Error("reachability total");
  let checked=0; for(const s of each(goal)){
   for (let k=0;k<2;k++) if(turn(s,k)!==literal(s,k))throw Error("turn "+s);
   if(JSON.stringify(d.get(s)?.slice(0,2)??null)!==JSON.stringify(forward(s,goal)))throw Error("census "+s);
   checked++;
  }
  report[goal]={checked,reachable:d.size};
 }
 for(const c of cards){
  const [n,count,route]=catalog(c.goal).get(c.start);
  let s=c.start;for(const char of route)s=turn(s,"LR".indexOf(char));
  if(n!==c.n||count!==c.count||s!==c.goal)throw Error(c.name);
 }
 return report;
}

const argv=process.argv.slice(2);
if(!argv.length || (argv.length===1 && argv[0]==="--audit")) console.log(JSON.stringify(audit(),null,2));
else {
 const [cardName,moves=""]=argv, card=cards.find(c=>c.name.toLowerCase()===cardName.toLowerCase());
 if(!card||!/^[LR]*$/i.test(moves)||argv.length>2) {
   console.error('Usage: node press.mjs --audit | "card name" LRR'); process.exitCode=2;
 } else {
   let s=card.start;
   const display=s=>s.slice(0,3)+" / "+s.slice(3);
   console.log(display(s)+" → "+display(card.goal));
   for(const [i,c] of [...moves.toUpperCase()].entries()){
     const t=turn(s,"LR".indexOf(c));
     if(t===null){console.error("Locked press at move "+(i+1));process.exitCode=1;break}
     s=t;console.log(c+": "+display(s));
   }
   if(!process.exitCode&&s===card.goal)console.log("Matched in "+moves.length+" turns.");
 }
}
