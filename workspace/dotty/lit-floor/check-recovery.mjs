import assert from "node:assert/strict";
import {levels,room,move} from "./engine.mjs";
import {audit,hint,recovery,replay} from "./recovery.mjs";

const practice=audit("practice"), main=audit("main");
assert.deepEqual(practice.traps.map(t=>[t.undo,t.choices]),[[1,1],[2,2],[3,2],[4,1]]);
assert.equal(main.traps.length,0);
const l=levels.practice,g=room(l.tiles,l.start,l.exit),a=recovery(g);
const path=replay(g,practice.traps[0].path);
for(let i=0;i<100;i++){
  const tail=path.at(-1), k=a.edges.get(tail.join(":"))[0][0];
  path.push(move(g,tail,k));
}
assert.deepEqual(hint(a.remaining,path),{undo:101,stepsAfterUndo:6});
console.log("Across 145 positions, forward and reverse agree. A 101-step detour still points to the right Undo count.");
