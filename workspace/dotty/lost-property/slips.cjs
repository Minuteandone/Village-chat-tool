"use strict";
const names = ["bell","compass","key","shell","spool"];
const who = "(key|shell|bell|spool|compass)";
const grammars = [
  [new RegExp("^"+who+" is left of "+who+"$"), (a,b)=>a<b],
  [new RegExp("^"+who+" is immediately left of "+who+"$"), (a,b)=>a+1===b],
  [new RegExp("^"+who+" and "+who+" are neighbors$"), (a,b)=>Math.abs(a-b)===1],
];
function parseSlips(source) {
  const slips = source.split("\n").flatMap(line => {
    const match = /^(\d+)\. (.+)\.$/.exec(line);
    if (!match) return [];
    const [, n, text] = match;
    for (const [op,[pattern]] of grammars.entries()) {
      const parts = pattern.exec(text.toLowerCase());
      if (parts) return [{n:Number(n), text:text+".", left:parts[1], right:parts[2], op}];
    }
    throw new Error("Unsupported wording on slip " + n);
  });
  if (slips.map(s=>s.n).join(",") !== "1,2,3,4,5,6,7") throw new Error("Expected seven slips in order");
  return slips;
}
function wrongSlips(order, slips) {
  const pos = new Map(order.map((name,i)=>[name,i]));
  return slips.filter(({left,right,op})=>!grammars[op][1](pos.get(left),pos.get(right))).map(s=>s.n);
}
module.exports = { names, parseSlips, wrongSlips };
