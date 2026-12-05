"use strict";
const STEPS = [[0,1],[-1,0],[1,0],[0,-1]];
function trace(heights,source,width,height){
  let x=source,y=0;
  const route=[x];
  while(y<height-1){
    let best=heights[y*width+x],next=null;
    for(const [dx,dy] of STEPS){
      const a=x+dx,b=y+dy;
      if(a<0||b<0||a>=width||b>=height) continue;
      const v=heights[b*width+a];
      if(v<best){best=v;next=[a,b]}
    }
    if(!next) break;
    [x,y]=next;
    route.push(y*width+x);
  }
  return {route,outlet:y===height-1};
}
function storm(preset,width,height,rate){
  const g=preset.heights.slice();
  let exits=0;
  return preset.sources.map(source=>{
    const {route,outlet}=trace(g,source,width,height);
    const before=g.slice();
    let removed=0;
    for(const a of route.slice(0,-1)){
      const amount=Math.min(rate,g[a]);
      g[a]-=amount;
      removed+=amount;
    }
    exits+=Number(outlet);
    return {before,route,outlet,removed,exits};
  });
}
if(typeof module==="object") module.exports={trace,storm};
