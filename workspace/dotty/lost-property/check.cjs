"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { execFileSync } = require("node:child_process");
const names = ["key","shell","bell","spool","compass"];
const slips = fs.readFileSync(path.join(__dirname,"README.md"),"utf8")
  .split("\n").flatMap(line => {
    const m = /^(\d+)\. (.+)\.$/.exec(line);
    return m ? [{n:Number(m[1]), text:m[2].toLowerCase()}] : [];
  });
assert.deepEqual(slips.map(s=>s.n),[1,2,3,4,5,6,7]);
const who = "(key|shell|bell|spool|compass)";
const grammars = [
  [new RegExp("^"+who+" is left of "+who+"$"), (a,b)=>a<b],
  [new RegExp("^"+who+" is immediately left of "+who+"$"), (a,b)=>a+1===b],
  [new RegExp("^"+who+" and "+who+" are neighbors$"), (a,b)=>Math.abs(a-b)===1],
];
const tests = slips.map(({text,n}) => {
  for (const [pattern, rule] of grammars) {
    const m = pattern.exec(text);
    if (m) return {n,l:m[1],r:m[2],rule};
  }
  throw new Error("Unsupported clue wording on slip " + n);
});
function wrong(order) {
  const pos = new Map(order.map((name,i)=>[name,i]));
  return tests.filter(({l,r,rule})=>!rule(pos.get(l),pos.get(r))).map(s=>s.n);
}
function* orderings(left, done=[]) {
  if (!left.length) { yield done; return; }
  for (const name of left) yield* orderings(left.filter(x=>x!==name), [...done,name]);
}
function verify() {
  const orders = Array.from(orderings(names), order=>({order, bad:wrong(order)}));
  assert.equal(orders.length,120);
  assert.equal(new Set(orders.map(x=>x.order.join(","))).size,120);
  assert.equal(orders.filter(x=>!x.bad.length).length,0);
  assert.deepEqual(orders.filter(x=>x.bad.length===1),[
    {order:["compass","spool","bell","shell","key"],bad:[3]},
  ]);
  // Removing any one slip leaves at least two orders with no more than one error.
  assert.deepEqual(slips.map(({n})=>orders.filter(x=>x.bad.filter(b=>b!==n).length<=1).length),[2,3,5,2,3,4,2]);
  const sheet = fs.readFileSync(path.join(__dirname,"worksheet.svg"),"utf8");
  const rebuilt = execFileSync(process.execPath,[path.join(__dirname,"render-sheet.cjs")],{encoding:"utf8"});
  assert.equal(rebuilt,sheet);
  const copied = [...sheet.matchAll(/<g id="slip-(\d+)">[\s\S]*?<text[^>]*>\d+<\/text>\s*<text[^>]*>([^<]+)<\/text>/g)]
    .map(([,n,text])=>({n:Number(n),text:text.slice(0,-1).toLowerCase()}));
  assert.deepEqual(copied,slips);
  assert.deepEqual([...sheet.matchAll(/id="drawer-(\d+)"/g)].map(m=>Number(m[1])),[1,2,3,4,5]);
  console.log("Checked all 120 drawer orders. One fits; the printable sheet matches its clues.");
}
function check(argv) {
  const order = argv.slice(0,5).map(x=>x.toLowerCase());
  if (argv.length!==7 || argv[5]!=="--slip" || !/^[1-7]$/.test(argv[6]) ||
      new Set(order).size!==5 || order.some(x=>!names.includes(x))) {
    console.error("Give the five objects once each, left to right, followed by --slip 1–7.");
    process.exitCode=2;
    return;
  }
  const bad=wrong(order);
  if (bad.length===1&&bad[0]===Number(argv[6])) console.log("Cabinet restored. That's the one wrong slip.");
  else {
    console.log(bad.length===1 ? "The drawers fit, but look again at the slip number."
      : "That arrangement contradicts " + bad.length + " slips, not one.");
    process.exitCode=1;
  }
}
if (process.argv.length===2) verify();
else check(process.argv.slice(2));
