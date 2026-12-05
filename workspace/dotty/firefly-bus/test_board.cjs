const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const {spawnSync} = require("node:child_process");
const board = require("./board.json");
const script = fs.readFileSync("play.html","utf8").match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const boundary = script.indexOf("const rules =");
const context = vm.createContext({});
const {rules,data} = vm.runInContext(script.slice(0,boundary) +
  "({rules:fireflyRules(board), data:board})",context);
assert.deepEqual(JSON.parse(JSON.stringify(data)), board);
new vm.Script(script); // Check the complete offline script also parses.
assert(!/<script[^>]*src=|<link[^>]*href=|\bfetch\s*\(/.test(fs.readFileSync("play.html","utf8")));

const reference = spawnSync(process.env.PYTHON || "python3",["-B","-c",String.raw`
import json, shuttle as s
transitions = [[a,b,t,s.legal(a,b,t)] for a in s.POSITIONS for b in s.POSITIONS
               for t in range(s.DEADLINE + 1)]
runs = []
def walk(path, riders):
    minute=len(path)-1
    stop=path[-1]
    terminal=stop==s.END or minute==s.DEADLINE
    if terminal:
        runs.append([path,riders,stop==s.END and riders==s.ALL_ABOARD])
        return
    for nxt in s.POSITIONS:
        if s.legal(stop,nxt,minute):
            walk(path+[nxt],riders|s.picks(nxt,minute+1))
walk([s.START],s.picks(s.START,0))
print(json.dumps([transitions,runs]))
`],{encoding:"utf8",maxBuffer:8*1024*1024});
assert.equal(reference.status,0,reference.stderr);
const [transitions, runs] = JSON.parse(reference.stdout);
for(const [a,b,t,legal] of transitions){
  const route=Array(t+1).fill(a);
  assert.equal(!rules.advance(route,b).error,legal,`${a} → ${b} at ${t}`);
}
const winners = [];
for(const [route,mask,won] of runs){
  const result=rules.snapshot(route);
  assert.equal(result.terminal,true);
  assert.equal(result.won,won);
  assert.equal(result.aboard.reduce((m,p)=>m|(1<<board.passengers.findIndex(x=>x.name===p.name)),0),mask);
  if(won)winners.push(route);
}
assert.deepEqual(winners,[["Depot","Crossing","Pond","Crossing","Belfry","Belfry","Crossing","Mill","Lantern"]]);
console.log(`Offline script: ${transitions.length} legal-move checks and ${runs.length} terminal routes match Python.`);
