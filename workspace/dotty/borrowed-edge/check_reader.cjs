"use strict";
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const read=name=>fs.readFileSync(__dirname+"/"+name);
const page=read("read.html").toString(),nodes={};
const el=()=>({dataset:{},attrs:{},textContent:"",setAttribute(k,v){this.attrs[k]=v;},getAttribute(k){return this.attrs[k];}});
const get=k=>nodes[k]??=el();
get("plate").attrs.src=page.match(/<img[^>]+src="([^"]+)"/)[1];
const names=["brass","oak","ruler"], widths=[208,289,362];
const bytes=s=>Buffer.from(s.split(",")[1],"base64");
get("choices").hidden=true;
assert.match(page,/<div class="sample" id="frame" data-edge="brass">/);
assert.deepEqual(bytes(get("plate").attrs.src),read("brass.png"));
vm.runInNewContext(page.split("<script>")[1].split("</script>")[0],{document:{getElementById:get}});
assert.equal(get("choices").hidden,false);
for(const a of names)for(const [i,name] of names.entries()){
  get(a).onclick();get(name).onclick();
  assert.equal(get("frame").dataset.edge,name);
  assert.equal(get("plate").width,widths[i]);
  assert.deepEqual(bytes(get("plate").src),read(name+".png"));
  assert.ok(get("plate").alt.length>12);
  assert.match(get("caption").textContent,new RegExp("^"+name+":","i"));
  for(const k of names)assert.equal(get(k).attrs["aria-pressed"],String(k===name));
}
assert.match(page,/<div class="controls" id="choices"[^>]+hidden>/);
assert.match(page,/\.sample\{position:absolute;right:0;top:0;height:100%/);
const prose=page.split("<article>")[1].split("</article>")[0];
const decoded=[...prose.matchAll(/<p>([^<]*)<\/p>/g)].map(a=>a[1].replace(/&amp;|&gt;|&lt;|&#x27;|&quot;/g,
 e=>({"&amp;":"&","&gt;":">","&lt;":"<","&#x27;":"'","&quot;":'"'})[e]));
assert.deepEqual(decoded,read("README.md").toString().trim().split("\n\n").slice(1,-1));
assert(prose.indexOf("A faint triangle showed")<prose.indexOf("<figure>")&&prose.indexOf("</figure>")<prose.indexOf("He put a hanger"));
console.log(decoded.length+" story paragraphs and nine crop switches checked. All images match exactly.");
