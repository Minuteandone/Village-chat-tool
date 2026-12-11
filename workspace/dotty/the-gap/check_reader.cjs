'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const path=require('node:path');
const file=n=>fs.readFileSync(path.join(__dirname,n));
const html=file('read.html').toString();
const images=[...html.matchAll(/data:image\/png;base64,([A-Za-z0-9+/=]+)"/g)].map(m=>Buffer.from(m[1],'base64'));
assert.equal(images.length,2);
assert.deepEqual(images[1],file('the-gap.png'));
assert.notDeepEqual(images[0],images[1]);
for (const png of images) assert.deepEqual([png.readUInt32BE(16),png.readUInt32BE(20)],[384,256]);
assert.doesNotMatch(html,/<(?:script|link)[^>]+(?:href|src)=/i);
const markdown=file('README.md').toString().split('## Inside the case')[0].split('\n\n').slice(1);
const escape=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#x27;');
for(const stanza of markdown.filter(s=>s.trim()))for(const line of stanza.trim().split('\n')){
 const raw=line.replace(/^> /,'').trim().replace(/^\*\*|\*\*$/g,'');
 assert.ok(html.includes(escape(raw)),raw);
}
class Element{
 constructor(){this.events={};this.attrs={};this.props={};this.hidden=true;this.style={setProperty:(k,v)=>this.props[k]=v};}
 addEventListener(k,f){this.events[k]=f;}
 setAttribute(k,v){this.attrs[k]=v;}
}
const ids=Object.fromEntries('slider caption morning evening case seam controls'.split(' ').map(s=>[s,new Element()]));
const {slider,caption,morning,evening,seam,controls}=ids;
vm.runInNewContext(html.match(/<script>([\s\S]+)<\/script>/)[1],{document:{getElementById:k=>ids[k]}});
assert.equal(controls.hidden,false);assert.match(caption.textContent,/^Opening/);
for(let i=0;i<=100;i++){
 slider.value=String(i);slider.events.input();
 assert.equal(ids.case.props['--wipe'],i+'%');
 assert.equal(seam.hidden,i===0||i===100);
 assert.equal(morning.attrs['aria-pressed'],String(i===0));
 assert.equal(evening.attrs['aria-pressed'],String(i===100));
 assert.match(slider.attrs['aria-valuetext'],new RegExp('^'+i+' percent closing'));
}
morning.events.click();assert.equal(slider.value,'0');
evening.events.click();assert.equal(slider.value,'100');
assert.match(caption.textContent,/^Closing/);
console.log('Full story retained; original closing PNG embedded unchanged; all 101 comparison positions and both jumps passed.');
