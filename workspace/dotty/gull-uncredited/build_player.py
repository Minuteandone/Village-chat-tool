"""Build the self-contained Three Ferry Cues listener from the checked-in MP3."""
import argparse
from array import array
import base64
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
RATE = 24000
LENGTH = 7.35
CUES = [
    (1.20, 1.06, "First cry long; the second is clipped by the recording."),
    (4.35, 4.21, "A spoon strikes the desk. The second bounce is softer."),
    (5.68, 5.54, "Outside, on the right, the second gull cry finishes."),
]

def build():
    audio = (ROOT/"three-ferry-cues.mp3").read_bytes()
    raw = subprocess.check_output(["ffmpeg","-v","error","-i",str(ROOT/"three-ferry-cues.mp3"),
                                   "-ac","2","-ar",str(RATE),"-f","s16le","pipe:1"])
    pcm=array("h"); pcm.frombytes(raw)
    if sys.byteorder!="little":
        pcm.byteswap()
    count=round(RATE*LENGTH)
    assert len(pcm)==count*2
    wave=[]
    for i in range(240):
        a,b=[round(j*count/240)*2 for j in (i,i+1)]
        peak=max(abs(x) for x in pcm[a:b])
        # Square-root display scale keeps the quieter ferry motor visible.
        y=(peak/32768)**.5*57
        x=10+500*(i+.5)/240
        wave.append(f"M{x:.2f} {46-y:.2f}V{46+y:.2f}")
    markers=" ".join(f"M{10+500*time/LENGTH:.2f} 5v82" for time,_,_ in CUES)
    payload=json.dumps([dict(onset=t,jump=j,description=d) for t,j,d in CUES],
                       separators=(",",":"))
    page=(ROOT/"player.html.in").read_text()
    for key,value in [("WAVE"," ".join(wave)),("MARKS",markers),("CUES",payload),
                      ("AUDIO",base64.b64encode(audio).decode("ascii"))]:
        assert page.count("@"+key+"@")==1
        page=page.replace("@"+key+"@",value)
    return page.encode("utf-8")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.parse_args().output.write_bytes(build())
