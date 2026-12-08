"use strict";
function check(m){
  const assert=(yes,msg)=>{if(!yes)throw Error(msg);};
  const {voxels,front,right,solid}=m;
  assert(voxels.length===164&&solid===885,"Unexpected sculpture size");
  const encode=p=>p.join(":");
  assert(new Set(voxels.map(encode)).size===voxels.length,"Duplicate voxels");
  for(const [mask,axis] of [[front,0],[right,2]]){
    const cells=new Set(voxels.map(p=>encode([p[axis],p[1]])));
    const expected=mask.flatMap((row,y)=>[...row].flatMap((c,x)=>c==="#"?[encode([x,y])]:[]));
    assert(cells.size===expected.length&&expected.every(k=>cells.has(k)),"View differs");
  }
  // Independent flood-fill walks the voxel list instead of generating neighbors.
  function reachable(points){
    const linked=new Set([0]), todo=[0];
    while(todo.length){
      const point=points[todo.pop()];
      points.forEach((p,i)=>{
        if(!linked.has(i)&&p.reduce((d,x,a)=>d+Math.abs(x-point[a]),0)===1){
          linked.add(i);todo.push(i);
        }
      });
    }
    return linked.size===points.length;
  }
  assert(reachable(voxels),"Not face-connected");
  let bridges=0;
  voxels.forEach(([x,y,z],i)=>{
    const rest=voxels.filter((_,j)=>j!==i), frontCount=rest.some(p=>p[0]===x&&p[1]===y), sideCount=rest.some(p=>p[2]===z&&p[1]===y);
    if(frontCount&&sideCount){assert(!reachable(rest),"A removable voxel remains");bridges++;}
  });
  return {voxels:voxels.length,bridges,frontPixels:front.join("").split("#").length-1,rightPixels:right.join("").split("#").length-1};
}
if(typeof module!=="undefined"){
  const assert=require("node:assert/strict");
  const fs=require("node:fs");
  const path=require("node:path");
  const {model,shadows}=require("./build.cjs"), m=model();
  assert.equal(fs.readFileSync(path.join(__dirname,"model.json"),"utf8"),JSON.stringify(m,null,2)+"\n");
  assert.equal(fs.readFileSync(path.join(__dirname,"shadows.svg"),"utf8"),shadows(m));
  console.log(check(m));
}
