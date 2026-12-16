"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const html=fs.readFileSync("read.html","utf8");
const embs=[...html.matchAll(/src="data:image\/png;base64,([^"]+)"/g)].map(x=>Buffer.from(x[1],"base64"));
assert.equal(embs.length,3);
for(const [i,f] of ["next","next","here"].entries())assert.deepEqual(embs[i],fs.readFileSync(f+".png"));
const source=fs.readFileSync("story.md","utf8").trim().split("\n\n").slice(1);
const content=html.match(/<article>([\s\S]*?)<\/article>/)[1];
assert.deepEqual([...content.matchAll(/<p>(.*?)<\/p>/g)].map(x=>x[1]),source);
assert(!content.includes(embs[2].toString("base64"))&&html.indexOf('id="second"')>html.indexOf("</article>"));
const strokes=[...html.matchAll(/M(\d+) (\d+)h(\d+)v1H(\d+)Z/g)];
const actual=strokes.flatMap(([,xx,yy,width,end])=>{
 assert.equal(xx,end);return Array.from({length:+width},(_,i)=>[+xx+i,+yy]);
});
const expected=require("./change-mask.json").cells;
assert.deepEqual(actual,expected);assert.equal(actual.length,512);
const el=()=>({shown:false,disabled:true,fn:null,attrs:{},getAttribute(){return this.src;},setAttribute(k,v){this.attrs[k]=v;},addEventListener(_,f){this.fn=f;}});
const e=Object.fromEntries(["opening","second","match","caption","status","overlay","flip","mask"].map(id=>[id,el()]));
e.opening.src=e.match.src="next";e.second.content={querySelector:()=>({getAttribute:()=>"here"})};
e.overlay.classList={toggle:(_,value)=>e.overlay.shown=value};
vm.runInNewContext(html.match(/<script id="engine">([\s\S]*?)<\/script>/)[1],{document:{getElementById:id=>e[id]}});
assert(!e.flip.disabled&&!e.mask.disabled);
for(let n=0;n<4;n++){
 e.mask.fn();assert.equal(e.overlay.shown,n%2===0);
 for(let i=0;i<8;i++){
    const shown=(i%2===0?"here":"next");e.flip.fn();
    assert.equal(e.match.src,shown);assert(e.match.alt.includes(shown.toUpperCase()));
    assert(e.status.textContent.includes(shown.toUpperCase()));
    assert.equal(e.overlay.shown,n%2===0);
    assert.equal(e.mask.attrs["aria-pressed"],String(n%2===0));
    assert.equal(e.opening.src,"next");
 }
}
console.log(source.length+" story paragraphs; 512 exact overlay pixels; 32 flip and mask combinations.");
