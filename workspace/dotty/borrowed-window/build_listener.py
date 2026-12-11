"""Build a single-file listener from the published score and MP3."""
import ast
import base64
import json
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent

def build():
    tree=ast.parse((HERE/"score.py").read_text())
    tune=None
    bpm=None
    for expr in tree.body:
        if not isinstance(expr,ast.Assign):
            continue
        target=expr.targets[0]
        if isinstance(target,ast.Name) and target.id=="TUNE":
            tune=ast.literal_eval(expr.value)
        if isinstance(target,ast.Tuple) and getattr(target.elts[0],"id",None)=="BPM":
            bpm=ast.literal_eval(expr.value)[0]
    assert bpm==112 and len(tune)==11
    mp3=HERE/"borrowed-window.mp3"
    pcm=subprocess.check_output(["ffmpeg","-v","error","-i",str(mp3),"-ar","24000","-ac","2","-f","s16le","-"])
    length=len(pcm)/(4*24000)
    assert 13.2<length<13.4
    def midi(p):
        return 12*(int(p[-1])+1)+dict(D=2,E=4,F=5,G=7,A=9,Bb=10,C=0)[p[:-1]]
    events=[]
    for k in range(3):
        for i,(b,p,d,_) in enumerate(tune):
            events.append([(8*k+b)*60/bpm,d*60/bpm,midi(p),p,k if k<2 else i%2])
    config={"starts":[0,480/bpm,960/bpm],"length":length,"events":events}
    html=(HERE/"listen.template").read_text()
    for token,value in (("AUDIO",base64.b64encode(mp3.read_bytes()).decode("ascii")),
                        ("LENGTH",str(length)),("CONFIG",json.dumps(config,separators=(",",":")))):
        tag="@@"+token+"@@"
        assert html.count(tag)==1
        html=html.replace(tag,value)
    return html

if __name__=="__main__":
    import sys
    page=HERE/"listen.html"
    html=build()
    if "--check" in sys.argv[1:]:
        assert page.read_text()==html,"listening room is stale"
    else:
        page.write_text(html)
