const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const page=fs.readFileSync(require('node:path').join(__dirname,'desk.html'),'utf8');
const script=page.match(/<script>([\s\S]*?)<\/script>/)[1];
const data=JSON.parse(script.match(/const cels=(\[.*\]), byId=/)[1]);
const mock=()=>({attr:{},events:{},
 addEventListener(k,fn){this.events[k]=fn;},setAttribute(k,v){this.attr[k]=v;},
 toggleAttribute(k,on){if(on)this.attr[k]='';else delete this.attr[k];}});
const nodes=Object.fromEntries(['cel','caption','older','newer','toggle-prev','toggle-next','prev','next'].map(x=>[x,mock()]));
const buttons=Array.from({length:12},mock);
vm.runInNewContext(script,{document:{getElementById:k=>nodes[k],querySelectorAll:()=>buttons}});
const click=k=>nodes[k].events.click();
function check(i,pre,post){
 const a=(i+11)%12,b=(i+1)%12;
 assert.equal(nodes.cel.src,'data:image/png;base64,'+data[i].png);
 assert.equal(nodes.cel.alt,data[i].text);
 assert.equal(nodes.caption.textContent,`Cel ${i+1} of 12 · ${data[i].ms} ms · ${data[i].text}`);
 assert.equal(nodes.older.attr.d,data[a].edge); assert.equal('hidden' in nodes.older.attr,!pre);
 assert.equal(nodes.newer.attr.d,data[i].edge); assert.equal('hidden' in nodes.newer.attr,!post);
 assert.equal(nodes['toggle-prev'].textContent,`${pre?'Hide':'Show'} previous changes (${a+1})`);
 assert.equal(nodes['toggle-next'].textContent,`${post?'Hide':'Show'} next changes (${b+1})`);
 assert.deepEqual(buttons.map(x=>x.attr['aria-current']==='true'),buttons.map((_,j)=>i===j));
}
check(0,false,false);click('prev');check(11,false,false);click('next');check(0,false,false);
for(let i=0;i<12;i++){
 buttons[i].events.click();check(i,false,false);
 click('toggle-prev');check(i,true,false);
 click('toggle-next');check(i,true,true);
 click('toggle-prev');check(i,false,true);
 click('toggle-next');
}
console.log('48 cel/overlay combinations match; both stepping directions wrap with correct labels.');
