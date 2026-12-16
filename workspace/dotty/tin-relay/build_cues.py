"""Draw which part of the original tin hit each GPT Studio clip reads."""
import argparse
from array import array
from base64 import b64decode
import json
from pathlib import Path
import sys
import wave
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
TONES=("#f5cd79","#9cd3a5","#a0c9eb","#eab1d9")
PAGE="""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tin Relay: Cue Strip</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#1d272b;color:#f2ecda;font:1.05rem/1.5 system-ui,sans-serif}
main{max-width:44rem;margin:auto;padding:clamp(.65rem,4vw,2rem)}
small{letter-spacing:.13em;color:#bdd0bd}h1{font:normal clamp(2.5rem,8vw,4.2rem)/1.05 Georgia,serif;color:#ffda8d;margin:.22em 0}
h2{font-size:1.2rem;margin:1rem 0 .35rem}p{margin:.5rem 0}
.controls{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2.5fr);gap:.6rem;margin:1rem 0}
label{min-width:0}select,button{min-height:48px;font:inherit;color:inherit;background:#304346;border:1px solid #9ab2a4;border-radius:.3rem;padding:.45rem}
select{display:block;width:100%}.buttons{display:flex;gap:.55rem;flex-wrap:wrap}
button{cursor:pointer}button[aria-disabled="true"]{background:#222f32;color:#b0bcba;cursor:default}
:focus-visible{outline:3px solid #f5cd79;outline-offset:3px}
.grid{background:#263538;padding:.65rem;border:1px solid #728982;border-radius:.4rem}
svg{display:block;width:100%;height:auto}.graph{display:grid;grid-template-columns:3.5rem minmax(0,1fr);align-items:start}
.names{display:grid;grid-template-rows:repeat(4,1fr);padding-top:.15rem;height:100%;font-size:.9rem}
.names span{align-self:center}.ruler{display:flex;justify-content:space-between;font-size:.78rem;color:#bed0c8}
#reading{min-height:4.5rem;color:#f0dfb5}svg text{font:12px system-ui,sans-serif}
</style></head>
<body><main>
<header><small>ONE STRIKE · 75 EDITS</small><h1>Tin Relay</h1>
<p>Pick a clip in the score. The second strip highlights how much of the original tin strike it reads, and which way it reads it.</p></header>
<noscript>The cue strip needs JavaScript to highlight a clip.</noscript>
<div id="app" hidden>
<div class="controls">
<label>Bar<select id="bar"></select></label>
<label>Clip in this bar<select id="cue"></select></label>
</div>
<div class="buttons"><button type="button" id="prev">Previous clip</button><button type="button" id="next">Next clip</button></div>
<h2>Four tracks</h2>
<div class="grid" aria-hidden="true">
<div class="graph"><div class="names">__NAMES__</div><svg id="roll" viewBox="0 0 320 116"></svg></div>
<div class="graph"><div></div><div class="ruler"><span>Beat 1</span><span>Beat 2</span><span>Beat 3</span><span>Beat 4</span><span>End</span></div></div>
</div>
<h2>Original strike</h2>
<div class="grid" aria-hidden="true">
<svg viewBox="0 0 400 72">
<rect id="slice" x="0" y="0" width="0" height="72" fill="#49675b"/>
<path d="__WAVE__" stroke="#e9d5a4" fill="none"/>
<path id="direction" d="" stroke="#fff0b9" stroke-width="2" fill="none"/>
</svg>
<div class="ruler"><span>0 ms</span><span>100</span><span>200</span><span>300</span><span>400 ms</span></div>
</div>
<p id="reading" role="status" aria-atomic="true"></p>
</div>
</main>
<script id="data" type="application/json">__DATA__</script>
<script>
"use strict";
const get=id=>document.getElementById(id);
const {tracks,clips,colors}=JSON.parse(get("data").textContent);
const bar=get("bar"), cue=get("cue");
const bars=Array.from({length:8},(_,n)=>clips.filter(c=>Math.floor(c.at/4)===n));
const options=(items)=>items.map(([i,name])=>'<option value="'+i+'">'+name+'</option>').join("");
bar.innerHTML=options(bars.map((_,i)=>[i,"Bar "+(i+1)]));
let index=0, measure=-1;
const beat=c=>1+c.at%4;
const ms=n=>String(Number(n.toFixed(2)));
function choose(next){
 if(!Number.isInteger(next)||next<0||next>=clips.length)return;
 index=next;
 const c=clips[index], current=Math.floor(c.at/4);
 if(current!==measure){
  measure=current;
  bar.value=String(current);
  cue.innerHTML=options(bars[current].map(d=>[d.i,tracks[d.track]+" · Beat "+beat(d)]));
 }
 cue.value=String(index);
 const boxes=bars[current].map(d=>{
  const sel=d.i===index, x=80*(d.at%4), y=29*d.track+7, w=d.duration/500*80;
  return '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="15" rx="3" fill="'+colors[d.track]
     +'" opacity="'+(sel?1:.46)+'"'+(sel?' stroke="#fff5e3" stroke-width="2"':'')+'/>';
 }).join("");
 get("roll").innerHTML='<path d="M0 29H320 M0 58H320 M0 87H320 M0 0V116 M80 0V116 M160 0V116 M240 0V116 M320 0V116" stroke="#698079" fill="none"/>'+boxes;
 get("slice").setAttribute("x",String(c.start));
 get("slice").setAttribute("width",String(c.end-c.start));
 const lo=c.start+4, hi=c.end-4, tip=c.reverse?lo:hi, notch=tip+(c.reverse?6:-6);
 get("direction").setAttribute("d","M"+lo+" 62H"+hi+" M"+notch+" 58L"+tip+" 62L"+notch+" 66");
 const pitch=c.pitch===0?"Original pitch":(c.pitch>0?"+":"−")+Math.abs(c.pitch)+" semitones";
 get("reading").textContent=tracks[c.track]+", bar "+(current+1)+", beat "+beat(c)+
   ". At "+ms(c.at*500)+" ms in the piece. Reads "+ms(c.start)+"–"+ms(c.end)+" ms "+
   (c.reverse?"backward":"forward")+". "+pitch+". Lasts "+ms(c.duration)+" ms.";
 get("prev").setAttribute("aria-disabled",String(index===0));
 get("next").setAttribute("aria-disabled",String(index===clips.length-1));
}
bar.addEventListener("change",()=>{const group=bars[Number(bar.value)];if(group?.length)choose(group[0].i)});
cue.addEventListener("change",()=>choose(Number(cue.value)));
get("prev").addEventListener("click",()=>choose(index-1));
get("next").addEventListener("click",()=>choose(index+1));
choose(0);
get("app").hidden=false;
</script>
</body></html>
"""


def project():
    with ZipFile(HERE/"tin-relay.gstudio") as archive:
        data=json.loads(archive.read("project.json"))
    assert data["tempos"]==[[0,120]] and data["meters"]==[[0,4,4]]
    assert len(data["assets"])==1 and len(data["order"])==4
    source,=data["assets"]
    assert b64decode(data["assets"][source]["wav"])==(HERE/"tin.wav").read_bytes()
    clips=[]
    for i,track in enumerate(data["order"]):
        for clip in data["tracks"][track]["clips"].values():
            assert clip["type"]=="audio" and clip["source"]==source and clip["repeat"]==1
            edit=clip["edits"]
            assert edit.get("loop",1)==1
            start=round(1000*edit.get("start",0),6)
            end=round(1000*edit["end"],6)
            assert 0<=start<end<=400
            duration=round((end-start)*clip["stretch"],6)
            assert clip["at"]%4*500+duration<=2000
            clips.append(dict(track=i,at=clip["at"],start=start,end=end,
                         pitch=edit["semitones"],reverse=edit["reverse"],duration=duration))
    clips.sort(key=lambda c:(c["at"],c["track"]))
    for i,c in enumerate(clips):
        c["i"]=i
    assert len(clips)==75 and set(c["at"]//4 for c in clips)==set(range(8))
    return dict(tracks=data["order"],clips=clips,colors=TONES)


def waveform():
    with wave.open(str(HERE/"tin.wav"),"rb") as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getnframes(),f.getframerate())==(1,2,9600,24000)
        samples=array("h",f.readframes(f.getnframes()))
    if sys.byteorder!="little":
        samples.byteswap()
    peak=max(map(abs,samples))
    return " ".join(f"M{i*4+2} {round(35-max(samples[i*96:(i+1)*96])*30/peak,2)}"
                    f"V{round(35-min(samples[i*96:(i+1)*96])*30/peak,2)}" for i in range(100))


def build():
    d=project()
    names="".join(f'<span style="color:{col}">{name}</span>' for name,col in zip(d["tracks"],TONES))
    return PAGE.replace("__NAMES__",names).replace("__WAVE__",waveform()).replace(
        "__DATA__",json.dumps(d,separators=(",",":")))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    out=HERE/"cues.html"
    data=build().encode()
    if args.check:
        if out.read_bytes()!=data:
            p.exit(1,"Stale Tin Relay cue strip. Run build_cues.py.\n")
    else:
        out.write_bytes(data)
