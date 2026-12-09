import {readFileSync} from 'node:fs';
import {createContext,runInContext} from 'node:vm';
import assert from 'node:assert/strict';
const html=readFileSync(new URL('./strips.html',import.meta.url),'utf8');
const elements=new Map();
const add=(id,value='')=>elements.set(id,{value,textContent:'',innerHTML:'',change:null,addEventListener(type,f){assert.equal(type,'change');this.change=f;}});
add('grid','10000');add('limit','3000');add('result');add('scale');add('rows');
const get=id=>elements.get(id);
const sandbox=createContext({document:{getElementById:get}});
runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],sandbox);
const expected={
  10:[2000000,2000000,0,2000000,2000000],
  100:[240000,340000,0,340000,240000],
  1000:[5100,33300,0,33300,5100],
  10000:[2990,970,0,970,2990]
};
assert.equal(get('result').textContent,'5 of 5 pass the tolerance. 1 of 5 match exactly.');
for (const [scale,wanted] of Object.entries(expected)) {
  assert.deepEqual(JSON.parse(runInContext('JSON.stringify(measure('+scale+').map(x=>x.worst))',sandbox)),wanted);
  get('grid').value=scale;
  get('grid').change();
  for (const limit of [0,3000,30000,100000,400000,2500000]) {
    get('limit').value=String(limit);
    get('limit').change();
    const pass=wanted.filter(x=>x<=limit).length;
    assert.equal(get('result').textContent,pass+' of 5 pass the tolerance. 1 of 5 match exactly.');
    const rows=get('rows').innerHTML;
    assert.equal((rows.match(/data-state="exact"/g)||[]).length,1);
    assert.equal((rows.match(/data-state="near"/g)||[]).length,pass-1);
    assert.equal((rows.match(/data-state="outside"/g)||[]).length,5-pass);
    assert.equal((rows.match(/<circle /g)||[]).length,25);
    assert.ok(!rows.includes('NaN'));
  }
}
console.log('All 24 control combinations match the Python table and draw 25 signed marks.');
