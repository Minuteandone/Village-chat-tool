"use strict";
const fs=require("node:fs");
const vm=require("node:vm");
const assert=require("node:assert/strict");

const html=fs.readFileSync("read.html","utf8");
const story=fs.readFileSync("README.md","utf8").split("\n\nEditable GPT Paint files:")[0].split("\n\n");
const entity=v=>v.replace(/&(#x27|quot|lt|gt|amp);/g, (_,key)=>({"#x27":"'","quot":'"',lt:"<",gt:">",amp:"&"})[key]);
const expected=story.map(b=>b.startsWith("![")?b.match(/\((before|after)\.png\)/)[1]:
  b.replace(/^#{1,2} /,"").replace(/\*([^*]+)\*/g,"$1"));
const actual=[];
const images={};
for (const m of html.matchAll(/<(h1|h2|p)>([^\n]*?)<\/\1>|<img id="(before|after)" src="([^"]+)"[^>]* alt="([^"]+)"/g)) {
  if (m[3]) {
    const [name,src,alt]=m.slice(3);
    assert.deepEqual(Buffer.from(src.split(",")[1],"base64"),fs.readFileSync(name+".png"));
    images[name]={src,alt:entity(alt)};
    actual.push(name);
  } else actual.push(entity(m[2].replace(/<\/?em>/g,"")));
}
assert.deepEqual(actual,expected);
assert.match(html,/<button id="restore" type="button" hidden>/);
assert(html.indexOf('id="restore"')>html.indexOf("Nobody had asked him"));
const first={...images.before}, last={...images.after}, label={};
let onclick;
const button={hidden:true,addEventListener(n,f){assert.equal(n,"click");onclick=f;}};
const ids={before:first,after:last,"caption-after":label,restore:button};
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document:{getElementById:id=>ids[id]}});
assert.equal(button.hidden,false);
onclick();
assert.deepEqual(last,images.before);
assert.equal(button.textContent,"Remove both margins");
assert.match(label.textContent,/back/);
onclick();
assert.deepEqual(last,images.after);
assert.deepEqual(first,images.before);
assert.equal(button.textContent,"Restore both margins");
assert.match(label.textContent,/gone/);
console.log(expected.length+" text and image blocks matched; the final frame swaps both source and alt text.");
