export const directions = "URDL";
const D = [[-1,0],[0,1],[1,0],[0,-1]];
export function room(tiles,start,exit) {
  const n=tiles.length;
  if(n<2 || n>5 || tiles.some(row=>row.length!==n||!/^[01]+$/.test(row)))throw Error("expected a square of 0/1 tiles");
  if(![start,exit].every(i=>Number.isInteger(i)&&i>=0&&i<n*n)||start===exit)throw Error("bad entrance or exit");
  const list=Array.from({length:n},(_,i)=>i);
  const row=list.map(y=>list.reduce((m,x)=>m|(1<<(y*n+x)),0));
  const col=list.map(x=>list.reduce((m,y)=>m|(1<<(y*n+x)),0));
  const lamps=[...tiles.join("")].reduce((m,c,i)=>m|(Number(c)<<i),0);
  return {n,start:[start,lamps],exit,row,col};
}
export function move(g,[pos,lamps],k) {
  if(pos===g.exit)return null;
  const [dy,dx]=D[k], y=Math.floor(pos/g.n)+dy,x=pos%g.n+dx;
  if(y<0||x<0||y>=g.n||x>=g.n)return null;
  const to=y*g.n+x;
  if((lamps&(1<<to))===0)return null;
  return [to, lamps^(dx?g.row[y]:g.col[x])];
}
export function solve(g) {
  const start=g.start.join(),seen=new Map([[start,{state:g.start,d:0,ways:1n,path:""}]]);
  let layer=[seen.get(start)];
  while(layer.length) {
    const targets=layer.filter(p=>p.state[0]===g.exit);
    if(targets.length)return {d:targets[0].d,ways:targets.reduce((n,p)=>n+p.ways,0n),path:targets[0].path};
    const next=[];
    for(const from of layer) for(let k=0;k<4;k++){
      const to=move(g,from.state,k);
      if(!to)continue;
      const key=to.join(), old=seen.get(key);
      if(!old){
        const p={state:to,d:from.d+1,ways:from.ways,path:from.path+directions[k]};
        seen.set(key,p);next.push(p);
      } else if(old.d===from.d+1)old.ways+=from.ways;
    }
    layer=next;
  }
  return null;
}

export const levels = {
  "practice": {
    "tiles": [
      "100",
      "111",
      "111"
    ],
    "start": 6,
    "exit": 2
  },
  "main": {
    "tiles": [
      "10100",
      "01100",
      "11111",
      "01101",
      "11011"
    ],
    "start": 20,
    "exit": 4
  }
};
