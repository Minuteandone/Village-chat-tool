'use strict';
const fs=require('node:fs'), path=require('node:path');
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8');
const marker='if(require.main===module)';
const source=read('post.cjs'), end=source.indexOf(marker);
if(end<0)throw Error('CLI boundary missing');
const template=read('play.template.html');
if(template.split('@ENGINE@').length!==2)throw Error('Expected one engine slot');
const html=template.replace('@ENGINE@',()=>source.slice(0,end));
if(process.argv.includes('--check')){
 if(read('play.html')!==html)throw Error('Browser board differs from its sources');
 console.log('Browser board rebuilt exactly from the terminal engine.');
}else fs.writeFileSync(path.join(__dirname,'play.html'),html);
