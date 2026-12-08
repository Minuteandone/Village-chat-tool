import {inspect, planes} from "./shadows.mjs";

// Count every sub-sculpture of the largest allowed stack whose shadows still
// match. This is a small-exhibit census, not a general large-grid solver.
export function census(views, ignored = null) {
  const {possible,cubes} = inspect(views,ignored);
  if (!possible) return {maximum:cubes.length,total:0,byCount:[],minimum:null,examples:[]};
  if (cubes.length > 16) throw new RangeError("Census limited to 16 allowed cubes");
  const axes=[[0,1],[0,2],[1,2]];
  const ray = (plane,row,col) => (plane * 8 + row) * 8 + col;
  const bit = n => 1n << BigInt(n);
  const masks = cubes.map(cube => axes.reduce((m, [a,b], p) => p === planes.indexOf(ignored)
    ? m : m | bit(ray(p,cube[b],cube[a])), 0n));
  const required = masks.reduce((all,mask)=>all|mask,0n);
  const suffix=Array(cubes.length+1).fill(0n);
  for(let i=cubes.length-1;i>=0;i--) suffix[i]=suffix[i+1]|masks[i];
  const byCount=Array(cubes.length+1).fill(0);
  let minimum=Infinity, examples=[], total=0;
  const plan=[];
  function visit(i,seen){
    if((seen|suffix[i])!==required)return;
    if(i===cubes.length){
      const n=plan.length;
      byCount[n]++;
      total++;
      if(n<minimum){minimum=n;examples=[];}
      if(n===minimum&&examples.length<2)examples.push(plan.map(j=>cubes[j]));
      return;
    }
    visit(i+1,seen);
    plan.push(i);
    visit(i+1,seen|masks[i]);
    plan.pop();
  }
  visit(0,0n);
  return {maximum:cubes.length,total,byCount,minimum,examples};
}
