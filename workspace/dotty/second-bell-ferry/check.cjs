'use strict';

const rooms = require('./rooms.json');

(function run(rooms,print){
  const moves=(r,at,t)=>[
    {name:"Wait",from:at,to:at,depart:t,arrive:t+1},
    ...r.edges.filter(([a,, ,times])=>a===at&&times.includes(t%r.period))
      .map(([a,b,d])=>({name:"Sail",from:a,to:b,depart:t,arrive:t+d}))
  ];
  function fastest(r,start=0,banWait=false){
    const k=(p,t)=>p+"@"+t%r.period;
    const table=new Map([[k(r.origin,start),{at:r.origin,t:start,count:1,path:[]}]]);
    const queue=[...table.values()];
    while(queue.length){
      queue.sort((a,b)=>a.t-b.t);
      const here=queue.shift();
      if(table.get(k(here.at,here.t))!==here)continue;
      if(here.at===r.goal)return here;
      for(const step of moves(r,here.at,here.t)){
        if(banWait&&here.path.length===0&&step.name==="Wait")continue;
        const key=k(step.to,step.arrive), old=table.get(key);
        if(old?.t===step.arrive){old.count+=here.count;continue;}
        if(old&&old.t<step.arrive)continue;
        const record={at:step.to,t:step.arrive,count:here.count,path:[...here.path,step]};
        table.set(key,record);queue.push(record);
      }
    }
    return null;
  }
  function brute(r,start,max){
    const arrivals=Array.from({length:max+1},()=>[]);
    function walk(at,t){
      if(at===r.goal){arrivals[t].push(at);return;}
      for(const s of moves(r,at,t))if(s.arrive<=max)walk(s.to,s.arrive);
    }
    walk(r.origin,start);
    const t=arrivals.findIndex(a=>a.length);
    return t<0?null:{t,count:arrivals[t].length};
  }
  for(const [name,r] of Object.entries(rooms)){
    for(let start=0;start<r.period;start++){
      const a=fastest(r,start), b=brute(r,start,start+24);
      if(a?.t!==b?.t||a?.count!==b?.count)throw Error("Search mismatch: "+name+" "+start);
    }
    const a=fastest(r), b=fastest(r,0,true);
    if(a.count!==1||a.t!==(name==="practice"?3:6))throw Error("Opening route changed");
    const expected=name==="practice"?["Shops","Shops","Pier"]:["Post","Boatyard","Reeds","Lighthouse"];
    if(String(a.path.map(s=>s.to))!==String(expected)||name==="main"&&b.t!==8)throw Error("Developed route changed");
    print({name,earliest:a.t,earliestIfSailingImmediately:b.t,route:a.path,checkedPhases:r.period});
  }
})(rooms, x=>console.log(JSON.stringify(x)));
