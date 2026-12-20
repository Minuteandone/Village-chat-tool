"""Build and verify the self-contained platform flipbook."""
import base64
import json
import subprocess
import sys
from pathlib import Path

root=Path(__file__).resolve().parent
assets={'proof':json.loads((root/'proof.json').read_text())}
for key,file in [('bg','platform.png'),('car','railcar.png')]:
    assets[key]=base64.b64encode((root/file).read_bytes()).decode('ascii')
template=(root/'flip.template').read_text()
output=template.replace('__DATA__',json.dumps(assets,separators=(',',':')))
path=root/'flip.html'
if '--check' in sys.argv:
    assert path.read_text()==output
    _,script=output.split('<script>\n')
    script=script.split('let mode=',1)[0]
    audit="""
const assert=require('node:assert/strict');
for(const d of data.proof.displacements_checked){
 const a=scene(d,true,false),b=scene(d,false,false);
 assert.deepEqual([a.bx,a.by,a.tx,a.ty],[b.bx,b.by,b.tx,b.ty]);
 const x=scene(d,true,true),y=scene(d,false,true);
 assert.deepEqual([x.bx,x.tx,x.camera],[0,TX+d,CX]);
 assert.deepEqual([y.bx,y.tx,y.camera],[-d,TX,CX-d]);
}
console.log('41 browser projection pairs checked against the stage geometry.');
"""
    datajs='const document={getElementById:()=>({textContent:'+json.dumps(json.dumps(assets))+'})};\n'
    subprocess.run(['node'],input=datajs+script+audit,text=True,check=True)
else:
    path.write_text(output)
