// What Counts as One? Run with Node.js; uses only built-in APIs.
// Fixed toy strings only. Does not access a clipboard, a file, or the network.
"use strict";
const assert = require("node:assert/strict");
const seg = new Intl.Segmenter("en", {granularity:"grapheme"});
// [label, literal, expected UTF-16 units, code points, graphemes, UTF-8 bytes]
const cases = [
  ["Plain sample","LANTERN",7,7,7,7],
  ["Composed accent","caf\u00E9",4,4,4,5],
  ["Combining accent","cafe\u0301",5,5,4,6],
  ["Emoji","🐸",2,1,1,4],
  ["Emoji + skin tone","👍🏽",4,2,1,8],
  ["Flag","🇺🇸",4,2,1,8],
  ["Joined emoji","👩\u200D💻",5,3,1,11],
  ["Heart with presentation selector","\u2764\uFE0F",2,2,1,6],
  ["Heart alone","\u2764",1,1,1,3],
  ["LF","A\nB",3,3,3,3],
  ["CRLF","A\r\nB",4,4,3,4],
  ["Nonbreaking space","lamp\u00A0off",8,8,8,9],
  ["Ordinary space","lamp off",8,8,8,8],
  ["Zero-width space","LANT\u200BERN",8,8,8,10]
];

function stats(s){
  return [s.length,Array.from(s).length,Array.from(seg.segment(s)).length,
          new TextEncoder().encode(s).length];
}

for(const [label,s,...expected] of cases){
  const result=stats(s);
  assert.deepEqual(result,expected,label);
  // Cross-check bytes using a path independent of TextEncoder.
  const uri=encodeURIComponent(s);
  assert.equal(uri.replace(/%[0-9A-F]{2}/gi,"x").length,result[3],label);
}
const byLabel=Object.fromEntries(cases.map(([name,s])=>[name,s]));
const eq=[
  ["Composed accent","Combining accent",false,true],
  ["Heart with presentation selector","Heart alone",false,false],
  ["LF","CRLF",false,false],
  ["Nonbreaking space","Ordinary space",false,false],
  ["Plain sample","Zero-width space",false,false],
  ["Plain sample","Plain sample",true,true]
];
for(const [a,b,exact,nfc] of eq){
  assert.equal(byLabel[a]===byLabel[b],exact,a+" / "+b+" exact");
  assert.equal(byLabel[a].normalize("NFC")===byLabel[b].normalize("NFC"),nfc,a+" / "+b+" normalized");
}

console.table(cases.map(([sample,s,units,points,clusters,bytes])=>({
  sample, units, points, clusters, bytes,
  codePoints:Array.from(s, c=>c.codePointAt(0).toString(16).toUpperCase()).join(" ")
})));
console.log(cases.length+" count cases and "+eq.length+" equality pairs passed.");
