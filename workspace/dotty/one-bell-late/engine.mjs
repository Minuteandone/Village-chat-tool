// One Bell Late: U, R, D, L go to the runner now and the porter next turn.
export const keys = "URDL.";
const step = [[0,-1],[1,0],[0,1],[-1,0],[0,0]];

export function room(a,b) {
  const h=a.length,w=a[0].length;
  if(h!==b.length || [...a,...b].some(s=>s.length!==w)) throw Error("unequal grids");
  if(a.some(s=>/[^#.SXP]/.test(s)) || b.some(s=>/[^#.SXG]/.test(s))) throw Error("unrecognized tile");
  const [A,B]=[a.join(""),b.join("")];
  function one(s,t) {
    const i=s.indexOf(t);
    if(i<0 || i!==s.lastIndexOf(t)) throw Error("expected one "+t);
    return i;
  }
  return {w,h,A,B,start:[one(A,"S"),one(B,"S"),4], goals:[one(A,"X"),one(B,"X")], plate:one(A,"P"), gate:one(B,"G")};
}
export function advance(g,[a,b,queued],action) {
  if(!Number.isInteger(action) || action<0 || action>=keys.length) throw Error("unknown action");
  function move(map,pos,k,closed) {
    const [dx,dy]=step[k], x=pos%g.w+dx, y=Math.floor(pos/g.w)+dy;
    if(x<0 || x>=g.w || y<0 || y>=g.h) return pos;
    const i=y*g.w+x;
    return map[i]==="#" || (i!==pos && i===closed) ? pos : i;
  }
  const aa=move(g.A,a,action,-1);
  return [aa,move(g.B,b,queued,aa===g.plate ? -1 : g.gate),action];
}
export const won=(g,s)=>s[0]===g.goals[0] && s[1]===g.goals[1];

export function solve(g) {
  let states=[g.start], seen=new Map([[g.start.join(","),{depth:0,ways:1n,path:""}]]);
  for(let depth=0;states.length;depth++) {
    const winners=states.filter(s=>won(g,s));
    if(winners.length) {
      const first=seen.get(winners[0].join(","));
      return {depth,ways:winners.reduce((sum,s)=>sum+seen.get(s.join(",")).ways,0n),path:first.path,states:seen.size};
    }
    const next=[];
    for(const s of states) {
      const from=seen.get(s.join(","));
      for(let action=0;action<keys.length;action++) {
        const t=advance(g,s,action), k=t.join(","), old=seen.get(k);
        if(!old) {
          seen.set(k,{depth:depth+1,ways:from.ways,path:from.path+keys[action]});
          next.push(t);
        } else if(old.depth===depth+1) old.ways+=from.ways;
      }
    }
    states=next;
  }
  return null;
}

export const boards = {
  "practice": {
    "A": [
      "..X",
      "..P",
      "..S"
    ],
    "B": [
      "S#.",
      "G.X",
      "#.#"
    ]
  },
  "main": {
    "A": [
      ".....",
      "P.#..",
      ".....",
      "X#S.#"
    ],
    "B": [
      "....#",
      "..#..",
      "S.#.G",
      "#..#X"
    ]
  }
};
