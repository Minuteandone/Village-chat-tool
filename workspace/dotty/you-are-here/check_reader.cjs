"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const html=fs.readFileSync("read.html","utf8");
const src=fs.readFileSync("README.md","utf8");
const article=html.match(/<article aria-label="Story">([\s\S]*?)<\/article>/)[1];
const paragraphs=[...article.matchAll(/<p>(.*?)<\/p>/g)].map(m=>m[1]
 .replace(/<[^>]+>/g,"").replace(/&quot;/g,'"').replace(/&#x27;/g,"'").replace(/&amp;/g,"&"));
assert.deepEqual(paragraphs,src.trim().split("\n\n").slice(1).map(x=>x.replace(/\*/g,"").replace(/\s+/g," ")));
assert.equal([...html.matchAll(/data:image\/png;base64,/g)].length,3);
const names=["laundry.png","school.png","toward-turnaround.png"];
const images=[...html.matchAll(/src="(data:image\/png;base64,[^"]+)"/g)].map(m=>m[1]);
for(let i=0;i<3;i++)assert.deepEqual(Buffer.from(images[i].split(",")[1],"base64"),fs.readFileSync(names[i]));
const captions=[...html.matchAll(/<template id="frame-\d">(?:<img [^>]+>)?<p>(.*?)<\/p><\/template>/g)].map(m=>m[1]);
assert.equal(captions.length,3);
assert.match(captions[0],/no fish/);
assert.match(captions[1],/fish is at the bench/);
assert.match(captions[2],/fish is still at the bench/);
const initial=html.match(/<figcaption id="caption" aria-live="polite" aria-atomic="true">(.*?)<\/figcaption>/)[1];
assert.equal(initial,captions[0]);
const startFlags=[...html.matchAll(/<button type="button" aria-controls="plate caption" aria-pressed="(true|false)"/g)].map(m=>m[1]);
assert.deepEqual(startFlags,["true","false","false"]);
const buttons=startFlags.map(pressed=>({pressed,addEventListener(k,f){this[k]=f},setAttribute(k,v){assert.equal(k,"aria-pressed");this.pressed=v}}));
const plate={src:images[0],getAttribute(k){assert.equal(k,"src");return this.src}};
let changes=0;
const caption={value:initial,set textContent(v){changes++;this.value=v}};
const controls={hidden:true,querySelectorAll(){return buttons}};
const els={plate,caption,controls};
for(let i=0;i<3;i++)els["frame-"+i]={content:{querySelector(k){
 if(k==="img"){assert(i>0);return {getAttribute(){return images[i]}}}
 assert.equal(k,"p");return {textContent:captions[i]};
}}};
vm.runInNewContext(html.match(/<script>([\s\S]+?)<\/script>/)[1],{document:{getElementById:k=>els[k]}});
assert(!controls.hidden);
let current=0;
for(const i of [1,1,2,0,2,1,0,0,1,2,2,0]){
 const before=changes;
 buttons[i].click();
 assert.equal(plate.src,images[i]);
 assert.equal(caption.value,captions[i]);
 assert.equal(changes-before,Number(i!==current));
 assert.deepEqual(buttons.map(b=>b.pressed),[0,1,2].map(n=>String(n===i)));
 current=i;
}
console.log(paragraphs.length+" exact story paragraphs; 3 exact PNG embeds; all 9 map transitions agree, including repeats.");
