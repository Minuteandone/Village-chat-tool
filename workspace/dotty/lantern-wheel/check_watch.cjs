const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'watch.html'),'utf8');
const exposed=vm.runInNewContext(html.match(/<script id="model">([\s\S]*?)<\/script>/)[1]+'\nexposure');
const rows=JSON.parse(fs.readFileSync(path.join(__dirname,'viewer-checks.json'),'utf8'));
for(const [n,marked,tiles,difference] of rows){
 const e=exposed(n,marked);
 assert.equal(JSON.stringify(e.tiles),JSON.stringify(tiles));
 assert.equal(JSON.stringify(exposed(n-16,marked)),JSON.stringify(e));
 assert.equal(JSON.stringify(exposed(n+16,marked)),JSON.stringify(e));
 assert.equal(e.tiles[0]!==e.tiles[1],difference>0);
}
console.log('32 paired exposures and wrapping matched the GIF-checked atlas map.');
