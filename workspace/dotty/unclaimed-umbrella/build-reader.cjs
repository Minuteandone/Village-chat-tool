'use strict';
const fs=require('node:fs');
const story=fs.readFileSync(__dirname+'/story.json','utf8').trim().replace(/</g,'\\u003c');
const html=fs.readFileSync(__dirname+'/reader.template','utf8').replace('__STORY__',()=>story);
const out=__dirname+'/read.html';
if(process.argv.includes('--check'))require('node:assert/strict').equal(fs.readFileSync(out,'utf8'),html);
else fs.writeFileSync(out,html);
