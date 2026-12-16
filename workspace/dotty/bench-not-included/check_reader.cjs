const {readFileSync}=require('node:fs');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const html=readFileSync('read.html','utf8');
const story=html.match(/<article [^>]*>([\s\S]*?)<\/article>/)[1];
const blocks=readFileSync('README.md','utf8').split('\n---\n')[0].trim().split('\n\n').slice(1);
const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#x27;');
const entries=story.trim().split('\n');
assert.equal(entries.length,blocks.length);
const images={'warning.png':'sign-story','coat.png':'coat-story'};
function image(id,file){
 const m=html.match(new RegExp('<img id="'+id+'"[^>]+src="data:image/png;base64,([^"]+)"'));
 assert.deepEqual(Buffer.from(m[1],'base64'),readFileSync(file));
}
for(const [i,b] of blocks.entries()){
 const file=b.match(/\((.+\.png)\)$/)?.[1];
 if(file){assert(entries[i].includes('id="'+images[file]+'"'));image(images[file],file);}
 else assert.equal(entries[i],'<p>'+escape(b)+'</p>');
}
image('mirror-image','coat.png');
assert(html.indexOf('id="mirror"')>html.indexOf('</article>'));
assert.match(html,/#mirror-image\.flipped\{transform:scaleX\(-1\)\}/);
const els={'mirror':{disabled:true,setAttribute(k,v){this[k]=v;},addEventListener(k,fn){this[k]=fn;}},
 'mirror-image':{classList:{toggle(k,enabled){assert.equal(k,'flipped');this.flipped=enabled;}}},
 view:{}};
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document:{getElementById:k=>els[k]}});
assert(!els.mirror.disabled);
for(let n=1;n<=16;n++){
 els.mirror.click();
 const active=n%2===1;
 assert.equal(els.mirror['aria-pressed'],String(active));
 assert.equal(els['mirror-image'].classList.flipped,active);
 assert.match(els.view.textContent,active?/reads WET PAINT/:/is backward/);
 assert.match(els['mirror-image'].alt,active?/readable/:/backward/);
}
console.log(blocks.length+' story/image blocks, three exact embedded PNGs, and 16 mirror switches checked.');
