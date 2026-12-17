"""Run the browser WAV cutter with decoded lossless inputs, comparing raw samples."""
import base64
import hashlib
import json
from pathlib import Path
import re
import subprocess
import struct

HERE=Path(__file__).resolve().parent
page=(HERE/"listen.html").read_text()
js=re.search(r'<script id="cut-rules">(.*?)</script>',page,re.S)[1]
slots=json.loads((HERE/"measurement.json").read_text())["events"]
indices=[i for i,(a,b) in enumerate(zip(slots,slots[1:])) if a["voice"]!=b["voice"]]
options=[int(x) for x in re.findall(r'<option value="(\d+)">',page)]
assert options==indices
payload={}
for take in ("relay","wood","reed"):
    pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(HERE/(take+".flac")),"-f","s16le","-"])
    assert len(pcm)==156000*4
    cuts=[]
    for i in indices:
        part=pcm[i*4800*4:(i+2)*4800*4]
        halves=[part[:19200],part[19200:]]
        assert len(part)==38400
        for k,half in enumerate(halves):
            assert any(half)==(take in ("relay",slots[i+k]["voice"].lower()))
        cuts.append([i,hashlib.sha256(part).hexdigest()])
    payload[take]=[base64.b64encode(pcm).decode(),cuts]
subprocess.run(["node","-e",js+"""
const hash=require('crypto').createHash;
const assert=require('assert');
const sets=JSON.parse(require('fs').readFileSync(0,'utf8'));
let total=0;
for(const [encoded,cuts] of Object.values(sets)){
  const pcm=Buffer.from(encoded,'base64');
  const c=[new Float32Array(pcm.length/4),new Float32Array(pcm.length/4)];
  for(let i=0;i<c[0].length;i++)for(let j=0;j<2;j++)c[j][i]=pcm.readInt16LE(4*i+2*j)/32768;
  for(const [i,h] of cuts){
    const wav=Buffer.from(cutWav({sampleRate:16000,numberOfChannels:2,length:c[0].length,getChannelData:j=>c[j]},i));
    assert.strictEqual(wav.toString('ascii',0,4),'RIFF');
    assert.strictEqual(wav.readUInt16LE(22),2);
    assert.strictEqual(wav.readUInt32LE(24),16000);
    assert.strictEqual(wav.readUInt32LE(40),38400);
    assert.strictEqual(wav.length,38444);
    assert.strictEqual(hash('sha256').update(wav.subarray(44)).digest('hex'),h);
    total++;
  }
}
console.log(total+' stereo two-note cuts matched source PCM, with exact WAV lengths.');
"""],input=json.dumps(payload),text=True,check=True)
