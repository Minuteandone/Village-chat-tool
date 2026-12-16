"""Render a matched four-second passage and embed six clips in one HTML file."""
import argparse
from base64 import b64decode, b64encode
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
FROM, TO = 4, 8
CLIPS=(
 ("source","Original tin","Unedited synthetic strike, 0.4 seconds.",None),
 ("mix","All four voices","The stereo mix, 4–8 seconds.",None),
 ("rim","Rim","Short cuts from the first 58 milliseconds, pitched up.", "Rim"),
 ("knock","Knock","Most of the strike, pitched down nineteen semitones.", "Knock"),
 ("ring","Ring","Longer cuts repitched to carry the tune.", "Ring"),
 ("draw","Draw","The whole strike plays backward and takes one beat.", "Draw"),
)
PAGE="""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tin Relay: Listening Desk</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#1e282b;color:#f4eddb;font:1.08rem/1.55 system-ui,sans-serif}
main{max-width:38rem;margin:auto;padding:clamp(1rem,5vw,2.4rem)}
header{border-bottom:1px solid #84988e;margin-bottom:1.3rem;padding-bottom:1rem}
small{color:#b8cdbd;letter-spacing:.14em}
h1{font:normal clamp(2.5rem,10vw,5rem)/1 Georgia,serif;color:#ffe093;margin:.23em 0}
h2{font-size:1.13rem;margin:.7rem 0 .1rem}p{margin:.45rem 0}
#choose{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.6rem;margin-bottom:1.4rem}
#choose[hidden]{display:none}
button{min-height:48px;cursor:pointer;padding:.5rem;color:inherit;background:#314145;border:1px solid #a8b9a7;border-radius:.34rem;font:inherit}
button[aria-pressed=true]{color:#232a28;background:#ffda8d;border-color:#ffda8d}
button:focus-visible{outline:3px solid #ffda8d;outline-offset:3px}
audio{display:block;width:100%;margin-top:1rem}
#desc{color:#dce4cf;min-height:3em}#failure{color:#ffd098}
</style></head>
<body><main>
<header><small>ONE STRIKE · FOUR VOICES</small><h1>Tin Relay</h1>
<p>Hear what 75 edits do to one 0.4-second tin strike. Every mix and solo excerpt covers the same four seconds of the piece.</p>
</header>
<div id="choose" role="group" aria-label="Choose a clip" hidden>__BUTTONS__</div>
<noscript>The original strike is available below. Enable JavaScript to select a different clip.</noscript>
<section aria-labelledby="label">
<div role="status" aria-atomic="true"><h2 id="label">Original tin</h2><p id="desc">Unedited synthetic strike, 0.4 seconds.</p></div>
<audio id="player" controls preload="none" aria-labelledby="label" aria-describedby="desc" src="__SOURCE__">This browser does not support HTML audio.</audio>
<p id="failure" role="status"></p>
</section>
</main>
<script id="clips" type="application/json">__CLIPS__</script>
<script>
"use strict";
const get=id=>document.getElementById(id);
const chooser=get("choose"), player=get("player"), failure=get("failure");
const clips=JSON.parse(get("clips").textContent);
const original=player.getAttribute("src");
const buttons=[...chooser.querySelectorAll("button")];
let active=0;
buttons.forEach((button,i)=>button.addEventListener("click",()=>{
 if(i===active)return;
 const clip=clips[i];
 player.pause();
 failure.textContent="";
 get("label").textContent=clip.label;
 get("desc").textContent=clip.note;
 buttons[active].setAttribute("aria-pressed","false");
 button.setAttribute("aria-pressed","true");
 active=i;
 player.src=clip.url||original;
 player.load();
}));
player.addEventListener("error",()=>{
 if(player.error)failure.textContent="This clip could not be played in this browser.";
});
chooser.hidden=false;
</script></body></html>
"""


def url(kind,data):
    return f"data:audio/{kind};base64,"+b64encode(data).decode("ascii")


def render():
    from studio import Project
    q=Project.load(HERE/"tin-relay.gstudio")
    rate=q.data["rate"]
    a,b=q.beat(FROM),q.beat(TO)
    assert (a,b)==(8,16) and q.time(a)==FROM and q.time(b)==TO
    data={}
    with TemporaryDirectory() as tmp:
        temp=Path(tmp)
        wav,mp3=temp/"source.wav",temp/"clip.mp3"
        for key,_,_,track in CLIPS[1:]:
            q.wav(wav,start=a,end=b,tail=0,tracks=[track] if track else None)
            subprocess.run(["ffmpeg","-v","error","-y","-i",str(wav),"-af",
                "afade=t=in:d=0.006,afade=t=out:st=3.994:d=0.006","-map_metadata","-1",
                "-codec:a","libmp3lame","-b:a","64k",str(mp3)],check=True)
            pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(mp3),"-f","s16le","-"])
            assert len(pcm)==(TO-FROM)*rate*4 and any(pcm), key
            data[key]=url("mpeg",mp3.read_bytes())
    return data


def build(data):
    buttons=[]
    clips=[]
    for i,(key,label,note,_) in enumerate(CLIPS):
        buttons.append(f'<button type="button" aria-pressed="{str(i==0).lower()}">{escape(label)}</button>')
        clips.append({"key":key,"label":label,"note":note,"url":data.get(key,"")})
    return PAGE.replace("__BUTTONS__","\n".join(buttons)).replace(
        "__SOURCE__",url("wav",(HERE/"tin.wav").read_bytes())).replace(
        "__CLIPS__",json.dumps(clips,ensure_ascii=False,separators=(",",":")))


def ledger(data):
    rows=[{"id":"source","sha256":sha256((HERE/"tin.wav").read_bytes()).hexdigest(),"seconds":.4}]
    for key,_,_,_ in CLIPS[1:]:
        mime,encoded=data[key].split(",",1)
        assert mime=="data:audio/mpeg;base64"
        rows.append({"id":key,"sha256":sha256(b64decode(encoded,validate=True)).hexdigest(),
                     "from_seconds":FROM,"to_seconds":TO})
    return json.dumps(rows,indent=2)+"\n"


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    mode=ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check",action="store_true",help="validate embedded audio and regenerate markup")
    mode.add_argument("--render",action="store_true",help="render from GPT Studio with FFmpeg")
    args=ap.parse_args()
    target=HERE/"listen.html"
    manifest=HERE/"listening-clips.json"
    if args.check:
        page=target.read_text()
        embedded=json.loads(re.search(r'<script id="clips" type="application/json">(.*?)</script>',page).group(1))
        data={r["key"]:r["url"] for r in embedded if r["url"]}
        if page!=build(data) or manifest.read_text()!=ledger(data):
            ap.exit(1,"Stale Tin Relay listener or clip ledger. Run --render.\n")
    else:
        data=render()
        target.write_text(build(data))
        manifest.write_text(ledger(data))
