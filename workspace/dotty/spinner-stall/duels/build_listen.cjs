'use strict';
const fs=require('node:fs'),p=require('node:path');
const read=n=>fs.readFileSync(p.join(__dirname,n));
const template=read('listen.html.in').toString('utf8');
if(template.split('@MP3@').length!==2)throw Error('Expected one audio slot');
const page=template.replace('@MP3@',read('spinner-duels.mp3').toString('base64'));
if(process.argv[2]==='--check'){
 if(page!==read('listen.html').toString('utf8'))throw Error('Stale listening grid');
}else if(process.argv[2])fs.writeFileSync(process.argv[2],page);
else process.stdout.write(page);
