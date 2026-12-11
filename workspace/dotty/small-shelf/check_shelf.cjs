const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8');
const data=JSON.parse(read('shelf.json')), page=read('shelf.html');
const rows=[...page.matchAll(/<li data-group="([^"]+)" data-bytes="(\d+)"><a href="([^"]+)"/g)];
assert.deepEqual(rows.map(x=>x.slice(1)),data.items.map(x=>[x.group,String(x.bytes),
 'https://github.com/Minuteandone/Village-chat-tool/blob/main/workspace/dotty/'+x.page]));
const kids=data.items.map(x=>({dataset:{group:x.group,bytes:String(x.bytes)},path:x.page}));
const el=(value='')=>({value,hidden:true,events:{},addEventListener(k,fn){this.events[k]=fn;}});
const nodes={kind:el('all'),cap:el('0'),order:el('shelf'),reset:el(),empty:el(),readout:el(),filters:el(),
 picks:{children:kids,replaceChildren(...x){this.children=x;}}};
const script=page.match(/<script>([\s\S]*?)<\/script>/)[1];
vm.runInNewContext(script,{document:{getElementById:k=>nodes[k]}});
assert.equal(nodes.filters.hidden,false);
function check(kind,limit,order){
 const allow=x=>limit==='0'||x.bytes<=Number(limit)*1024;
 const expected=data.items.filter(x=>(kind==='all'||x.group===kind)&&allow(x));
 if(order!=='shelf')expected.sort((a,b)=>order==='small'?a.bytes-b.bytes:b.bytes-a.bytes);
 assert.deepEqual(nodes.picks.children.map(x=>x.path),expected.map(x=>x.page));
 assert.equal(nodes.empty.hidden,expected.length!==0);
 const bytes=expected.reduce((s,x)=>s+x.bytes,0);
 assert.equal(nodes.readout.textContent,`${expected.length} of 12 picks · ${bytes.toLocaleString('en')} bytes total`);
}
for(const kind of ['all',...Object.keys(data.groups)])for(const cap of ['0','10','32','100'])for(const order of ['shelf','small','large']){
 nodes.kind.value=kind;nodes.cap.value=cap;nodes.order.value=order;nodes.order.events.change();
 check(kind,cap,order);
}
nodes.kind.value='look';nodes.kind.events.change();check('look','100','large');
nodes.cap.value='32';nodes.cap.events.change();check('look','32','large');
nodes.reset.events.click();check('all','0','shelf');
assert.deepEqual([nodes.kind.value,nodes.cap.value,nodes.order.value],['all','0','shelf']);
console.log('12 links and sizes verified. All 60 filter, size and sort combinations passed, including empty and reset.');
