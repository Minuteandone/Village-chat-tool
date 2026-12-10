"""Embed the published MP3 and derive score cues from the editable project."""
import argparse
import base64
import json
from pathlib import Path
from zipfile import ZipFile

from gusts import trace

ROOT = Path(__file__).resolve().parent
DUET = ROOT / "wind-duet"
GARDENS = ((), ((2,2),), ((2,2),(2,1)))
NAMES = ("Empty garden", "One pebble", "Two pebbles")
NOTES = {62:"D4",65:"F4",69:"A4",72:"C5"}


def cues():
    with ZipFile(DUET/"when-the-wind-agrees.gstudio") as archive:
        project=json.loads(archive.read("project.json"))
    assert project["tempos"]==[[0,60]]
    scenes=[]
    for name,rocks in zip(NAMES,GARDENS):
        start,_=project["sections"][name]
        landing=round(project["markers"][name+" / landing"],6)
        voices=[]
        for order,track in [("EN","East first"),("NE","North first")]:
            clips=[c for c in project["tracks"][track]["clips"].values() if c["source"].startswith(name+" / ")]
            clips.sort(key=lambda c:c["at"])
            route=trace((1,1),order,5,5,rocks)
            assert len(clips)==len(route)
            voice=[]
            for j,(c,(x,y)) in enumerate(zip(clips,route)):
                note,=project["patterns"][c["source"]]["notes"]
                assert c["stretch"]==c["repeat"]==1 and not c["transpose"]
                blocked=j>0 and route[j-1]==(x,y)
                assert c["source"].endswith(" / blocked")==blocked
                voice.append(dict(at=round(c["at"]+note["at"],6),
                                  pitch=NOTES[note["pitch"]],square=chr(65+x)+str(y+1),blocked=blocked))
            assert voice[-1]["at"]==landing
            voices.append(voice)
        assert [x["at"] for x in voices[0]]==[x["at"] for x in voices[1]]
        scenes.append(dict(title=name,at=start,landing=landing,voices=voices))
    return scenes


def render():
    template=(DUET/"score.template.html").read_text()
    audio=base64.b64encode((DUET/"when-the-wind-agrees.mp3").read_bytes()).decode("ascii")
    return template.replace("@@AUDIO@@",audio).replace("@@CUES@@",json.dumps(cues(),separators=(",",":")))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    if p.parse_args().check:
        if (DUET/"score.html").read_bytes()!=render().encode("utf-8"):
            p.exit(1,"The embedded score is stale.\n")
        print("Exact offline score rebuild; verified all 18 cue positions.")
    else:
        (DUET/"score.html").write_text(render(),encoding="utf-8")
