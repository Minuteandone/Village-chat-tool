"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const {createHash}=require("node:crypto");
const page=fs.readFileSync("listen.html","utf8");
const data=page.match(/<script id="clips" type="application\/json">([^<]+)<\/script>/)[1];
const clips=JSON.parse(data);
const ledger=JSON.parse(fs.readFileSync("listening-clips.json","utf8"));
assert.deepEqual(clips.map(c=>c.key),["source","mix","rim","knock","ring","draw"]);
assert.equal(clips[0].url,"");
const origin=page.match(/<audio id="player" controls preload="none" aria-labelledby="label" aria-describedby="desc" src="(data:audio\/wav;base64,[^"]+)"/)[1];
const decode=url=>Buffer.from(url.split(",")[1],"base64");
assert.deepEqual(decode(origin),fs.readFileSync("tin.wav"));
const digest=url=>createHash("sha256").update(decode(url)).digest("hex");
assert.deepEqual(clips.map((c,i)=>digest(i?c.url:origin)),ledger.map(r=>r.sha256));
assert.equal(new Set(ledger.map(r=>r.sha256)).size,6);
assert.deepEqual(ledger.slice(1).map(r=>[r.from_seconds,r.to_seconds]),Array(5).fill([4,8]));
assert.equal(ledger[0].seconds,.4);
assert(!page.includes(" autoplay"));
const script=page.match(/<script>([\s\S]+?)<\/script>/)[1];
const buttons=[...page.matchAll(/<button type="button" aria-pressed="(true|false)">([^<]+)<\/button>/g)]
 .map(m=>({pressed:m[1],name:m[2],addEventListener(k,f){assert.equal(k,"click");this.click=f},setAttribute(k,v){assert.equal(k,"aria-pressed");this.pressed=v}}));
assert.deepEqual(buttons.map(b=>b.name),clips.map(c=>c.label));
const calls=[];
const audio={src:origin,error:null,listeners:{},getAttribute(k){assert.equal(k,"src");return this.src},
 pause(){calls.push("pause")},load(){calls.push("load")},play(){throw Error("Unexpected autoplay")},
 addEventListener(k,f){this.listeners[k]=f}};
const els={choose:{hidden:true,querySelectorAll:()=>buttons},player:audio,failure:{textContent:""},
 label:{textContent:clips[0].label},desc:{textContent:clips[0].note},clips:{textContent:data}};
vm.runInNewContext(script,{document:{getElementById:id=>els[id]}});
assert.equal(els.choose.hidden,false);
for(let old=0,i=0;i<6;i++)for(let target=0;target<6;target++){
 if(old!==i)buttons[i].click();
 const before=calls.length;
 buttons[target].click();
 assert.equal(audio.src,clips[target].url||origin);
 assert.deepEqual(buttons.map(b=>b.pressed),buttons.map((_,j)=>String(j===target)));
 assert.equal(els.label.textContent,clips[target].label);
 assert.equal(els.desc.textContent,clips[target].note);
 assert.deepEqual(calls.slice(before),i===target?[]:["pause","load"]);
 old=target;
}
audio.error={code:4};audio.listeners.error();assert.match(els.failure.textContent,/could not be played/);
buttons[0].click();assert.equal(els.failure.textContent,"");
audio.error=null;audio.listeners.error();assert.equal(els.failure.textContent,"");
console.log("Exact source and five clip hashes; all 36 chooser transitions and error recovery verified without autoplay.");
