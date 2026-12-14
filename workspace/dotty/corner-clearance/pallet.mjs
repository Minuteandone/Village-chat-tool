const V=[[0,-1],[1,0],[0,1],[-1,0]], ACT=["N","E","S","W","A+","A-","B+","B-"];
const add=(a,b)=>[a[0]+b[0],a[1]+b[1]];
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1]];
function next(map,[x,y,d],action,sweep=true){
  const a=[x,y], b=add(a,V[d]), open=([u,v])=>map[v]?.[u]===".";
  if(action<4){
    const t=V[action], q=add(a,t);
    return open(q)&&open(add(b,t))?[...q,d]:null;
  }
  const fromA=action<6, pivot=fromA?a:b, old=fromA?b:a;
  const nd=(d+(action%2?3:1))%4;
  const moved=fromA?add(a,V[nd]):sub(b,V[nd]);
  const corner=add(old,sub(moved,pivot));
  return open(moved)&&(!sweep||open(corner))?[...(fromA?a:moved),nd]:null;
}
function shortest(map,start,goal,sweep=true){
  const records=new Map([[start.join(),{d:0,n:1,path:[]}]]);
  const queue=[start];
  for(const from of queue){
    const f=records.get(from.join());
    for(let i=0;i<8;i++){
      const dest=next(map,from,i,sweep);
      if(!dest)continue;
      const key=dest.join(), q=records.get(key);
      if(!q){records.set(key,{d:f.d+1,n:f.n,path:[...f.path,ACT[i]]});queue.push(dest);}
      else if(q.d===f.d+1)q.n+=f.n;
    }
  }
  return {goal:records.get(goal.join()),reachable:records.size,records};
}

const MAP=[".......",".####..","#.....#","....#..","#......","#...#.#",".#....."], START=[0,0,1], GOAL=[6,6,3];
const same=(a,b)=>a.join()===b.join();
function draw(state){
  const [x,y,d]=state,[u,v]=add([x,y],V[d]);
  const rows=MAP.map(s=>[...s]);
  const [gx,gy,gd]=GOAL,[gu,gv]=add([gx,gy],V[gd]);
  rows[gy][gx]="a";rows[gv][gu]="b";
  rows[y][x]="A";rows[v][u]="B";
  return rows.map(r=>r.join(" ")).join("\n");
}
function runRoute(commands){
  let at=START;
  for(const command of commands){
    const i=ACT.indexOf(command.toUpperCase());
    if(i<0)throw Error("Unknown move: "+command);
    const to=next(MAP,at,i);
    if(!to)throw Error("Blocked move: "+command+"\n"+draw(at));
    at=to;
  }
  console.log(draw(at));
  console.log(same(at,GOAL)?"Delivered in "+commands.length+" moves.":"A and B must land on a and b.");
}
function independent(map,[x,y,d],action,sweep){
  const endpoints=[[x,y],add([x,y],V[d])];
  const edit=(p,sh)=>p.map((n,i)=>n+sh[i]);
  let required=[], output;
  if(action<4){
    output=endpoints.map(p=>edit(p,V[action]));
    required=output;
  }else{
    const i=action<6?0:1, j=1-i;
    const fixed=endpoints[i], moving=endpoints[j];
    const [dx,dy]=[moving[0]-fixed[0],moving[1]-fixed[1]];
    output=endpoints.slice();
    output[j]=edit(fixed,action%2?[dy,-dx]:[-dy,dx]);
    required=[output[j]];
    if(sweep)required.push([output[j][0]+moving[0]-fixed[0],output[j][1]+moving[1]-fixed[1]]);
  }
  if(required.some(([a,b])=>map[b]?.charAt(a)!=="."))return null;
  const [a,b]=output;
  return [...a,V.findIndex(([u,v])=>u===b[0]-a[0]&&v===b[1]-a[1])];
}
function verify(){
  const forward=shortest(MAP,START,GOAL), backward=shortest(MAP,GOAL,START), loose=shortest(MAP,START,GOAL,false);
  let comparisons=0;
  for(let y=0;y<7;y++)for(let x=0;x<7;x++)for(let d=0;d<4;d++){
    const [u,v]=add([x,y],V[d]);
    if(MAP[y][x]!=="."||MAP[v]?.[u]!==".")continue;
    for(let i=0;i<8;i++)for(const sweep of [false,true]){
      const at=[x,y,d],to=next(MAP,at,i,sweep),ind=independent(MAP,at,i,sweep);
      if(JSON.stringify(to)!==JSON.stringify(ind))throw Error("movement checks disagree");
      if(to&&!same(next(MAP,to,i<4?(i+2)%4:i^1,sweep),at))throw Error("move did not reverse");
      comparisons++;
    }
  }
  if(forward.goal?.d!==18||forward.goal.n!==1||backward.goal.d!==18||backward.goal.n!==1||loose.goal.d!==12||loose.goal.n!==9)throw Error("puzzle stats changed");
  console.log(comparisons+" move cases agree with the coordinate model; "+forward.reachable+" reachable states.");
  console.log("With clearance: 18 moves, one shortest solution. Without: 12 moves, nine shortest solutions.");
  console.log(forward.goal.path.join(" "));
}

if(process.argv[2]==="--verify")verify();
else {try{runRoute(process.argv.slice(2));}catch(e){console.error(e.message);process.exitCode=1;}}
