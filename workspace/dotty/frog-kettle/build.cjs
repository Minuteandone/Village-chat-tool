"use strict";
// Coordinates are [column from front, row from top, column from right].
const front = [".##.......##.",".###.....###.","..#########..",".###########.",".###########.","#############","#############",".###########.",".####...####.","####.....####"];
const right = ["......###......","......###......","....#######....","...########..#.",".##########.##.","##.###########.","#..##########..","##.#########...","..#########....","....#######...."];
const key = p => p.join(",");
const mark = row => [...row].flatMap((c,i)=>c==="#"?[i]:[]);
const steps = [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];

function connected(voxels){
  if(!voxels.size)return false;
  const q=[voxels.values().next().value], seen=new Set([key(q[0])]);
  for(let i=0;i<q.length;i++){
    const [x,y,z]=q[i];
    for(const [dx,dy,dz] of steps){
      const k=key([x+dx,y+dy,z+dz]);
      if(voxels.has(k)&&!seen.has(k)){seen.add(k);q.push(voxels.get(k));}
    }
  }
  return seen.size===voxels.size;
}

function model(){
  const voxels=new Map(), fx=new Map(), rz=new Map();
  for(const [y,row] of front.entries()){
    for(const x of mark(row))for(const z of mark(right[y])){
      const p=[x,y,z], a=key([x,y]), b=key([z,y]);
      voxels.set(key(p),p);
      fx.set(a,(fx.get(a)||0)+1);rz.set(b,(rz.get(b)||0)+1);
    }
  }
  const solid=voxels.size, order=[...voxels.values()];
  if(!connected(voxels))throw Error("The full silhouette intersection is disconnected.");
  // Try the far corners first. Keep every projection pixel and a single face-connected piece.
  const distance=([x,y,z])=>Math.abs(x-6)+Math.abs(z-7);
  order.sort((a,b)=>distance(b)-distance(a)||a[1]-b[1]||a[0]-b[0]||a[2]-b[2]);
  let removed;
  do {
    // A previous connectivity blocker may become removable after branches disappear.
    removed=false;
    for(const p of order){
      const [x,y,z]=p, k=key(p), a=key([x,y]), b=key([z,y]);
      if(!voxels.has(k)||fx.get(a)===1||rz.get(b)===1)continue;
      voxels.delete(k);
      if(!connected(voxels)){voxels.set(k,p);continue;}
      fx.set(a,fx.get(a)-1);rz.set(b,rz.get(b)-1);removed=true;
    }
  } while(removed);
  const sorted=[...voxels.values()].sort((a,b)=>a[1]-b[1]||a[0]-b[0]||a[2]-b[2]);
  return {front,right,solid,voxels:sorted};
}

function shadows(m){
  const panels=[[30,"Front · Frog",0,"#b4db8a"],[312,"Right · Kettle",2,"#e7ad72"]];
  const draw=([left,label,axis,color])=>{
    const seen=new Set(m.voxels.map(v=>key([v[axis],v[1]])));
    const tiles=[...seen].map(k=>{
      const [x,y]=k.split(",").map(Number);
      return '<rect x="'+(left+18+x*15)+'" y="'+(134+y*15)+'" width="15" height="15"/>';
    }).join("\n");
    return '<rect x="'+left+'" y="89" width="261" height="221" rx="12" fill="#283232"/><text x="'+(left+18)+'" y="119" font-size="18">'+label+'</text><g fill="'+color+'">\n'+tiles+'\n</g>';
  };
  return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 603 354" role="img" aria-labelledby="ttl desc">\n'
    +'<title id="ttl">Frog / Kettle, two shadows from the same sculpture</title><desc id="desc">The front shows a frog with two raised eyes and broad feet. At right is a kettle with a handle, lid, and raised spout.</desc>\n'
    +'<rect width="603" height="354" fill="#182321"/>\n'
    +'<g font-family="system-ui, sans-serif" fill="#fff4dc">\n'
    +'<text x="30" y="49" font-family="Georgia, serif" font-size="34">Frog / Kettle</text>\n'
    +'<text x="32" y="72" font-size="14">One face-connected sculpture, seen from two sides.</text>\n'
    +panels.map(draw).join("\n")+'\n'
    +'<text x="31" y="334" font-size="14">'+m.voxels.length+' cubes remain out of the '+m.solid+'-cube starting solid.</text>\n'
    +'</g></svg>\n';
}

if(typeof module!=="undefined"){
  module.exports={model,shadows};
  if(require.main===module)process.stdout.write(process.argv.includes("--shadows")?shadows(model()):JSON.stringify(model(),null,2)+"\n");
}
