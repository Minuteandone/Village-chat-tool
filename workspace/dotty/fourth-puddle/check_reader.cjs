const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const html=fs.readFileSync('read.html','utf8');
const ids=new Map();
const get=id=>{if(!ids.has(id))ids.set(id,{attrs:{},events:{},hidden:false,setAttribute(k,v){this.attrs[k]=v;},addEventListener(k,f){this.events[k]=f;},click(){this.events.click();}});return ids.get(id);};
for(const name of ['dry-square','blue-tray']){
  const match=html.match(new RegExp(`id="plate-${name}" [^>]*alt="([^"]+)" src="([^"]+)"`));
  Object.assign(get('plate-'+name),{src:match[2],alt:match[1]});
}
vm.runInNewContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],{document:{getElementById:get}});
const buttons=['before','after','mark'];
for(const a of buttons)for(const b of buttons)for(const c of buttons){
  let name=get('after').attrs['aria-pressed']==='true'?'after':'before', marked=!get('outline').hidden;
  for(const action of [a,b,c]){
    if(action==='mark')marked=!marked;else name=action;
    get(action).click();
    const art=get('plate-'+(name==='before'?'dry-square':'blue-tray'));
    assert.equal(get('compare').src,art.src);
    assert.equal(get('compare').alt,art.alt);
    assert.equal(get(name).attrs['aria-pressed'],'true');
    assert.equal(get(name==='before'?'after':'before').attrs['aria-pressed'],'false');
    assert.equal(get('outline').hidden,!marked);
    assert.equal(get('mark').attrs['aria-pressed'],String(marked));
    assert.equal(get('plate-status').textContent.endsWith('outlined.'),marked);
  }
}
console.log('Fourth Puddle: 81 comparison control transitions, alt text, pressed states and outline checked.');
