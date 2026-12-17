'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8');
const geometry=read('geometry.cjs');
const {faceSlots,visibleFaces,project,faceCorners}=Function(geometry+'\nreturn {faceSlots,visibleFaces,project,faceCorners}')();
const data=JSON.parse(read('atlas.json'));
let mapped=0;
for(const shape of data.shapes){
 assert.equal(shape.diagram.join('').replace(/\./g,'').split('').sort().join(''),'ABCDEF');
 const slots=faceSlots(shape);
 if(!slots){assert.equal(shape.verdict,'hinge conflict');continue;}
 mapped++;
 assert.equal(slots.flatMap(f=>f.letters).sort().join(''),'ABCDEF');
 assert.deepEqual(slots.filter(f=>f.letters.length>1).map(f=>f.letters.join('')).sort(),[...shape.overlap].sort());
 assert.equal(slots.every(f=>f.letters.length===1),shape.verdict==='net');
 const visible=[0,1].flatMap(i=>visibleFaces(slots,i).map(f=>f.name));
 assert.equal(new Set(visible).size,6);
 for(const view of [0,1]){
   const faces=visibleFaces(slots,view).map(({axis,value})=>faceCorners(axis,value));
   assert.equal(faces.length,3);
   const shared=faces[0].filter(p=>faces.slice(1).every(f=>f.some(q=>q.join()===p.join())));
   assert.equal(shared.length,1);
   for(const face of faces){
     const points=face.map(p=>project(p,view));
     assert.ok(points.flatMap(([x,y])=>[x>0&&x<260,y>0&&y<200]).every(Boolean));
     const [a,b,c]=points;
     assert.notEqual((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]),0);
   }
 }
}
assert.equal(mapped,27);
const html=read('inspect.template.html').replace('@GEOM@',()=>geometry).replace('@DATA@',()=>JSON.stringify(data));
const dest=path.join(__dirname,'inspect.html');
if(process.argv.includes('--check')) assert.equal(read('inspect.html'),html);
else fs.writeFileSync(dest,html);
console.log('Verified 35 flat cards and 162 face assignments across two cube views.');
