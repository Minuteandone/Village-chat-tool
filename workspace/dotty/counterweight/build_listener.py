"""Build the standalone Counterweight listener from the saved score and MP3."""
import argparse
import base64
from pathlib import Path
import subprocess

from studio import Project

HERE = Path(__file__).resolve().parent

def render():
    mp3 = HERE / "counterweight.mp3"
    p = Project.load(HERE / "counterweight.gstudio")
    timing = p.timing()
    bpm = timing.get("tempo", 106)
    assert float(bpm) == 106, bpm
    notes = [n for n in timing["notes"] if n["track"] in ("Cable","Counterweight")]
    assert len(notes) == 50
    pcm = subprocess.check_output(["ffmpeg","-v","error","-i",str(mp3),"-ar","24000",
                                   "-ac","2","-f","s16le","-"])
    duration = len(pcm) / 96000
    limit = round(duration, 3)
    def sec(beat): return beat * 60 / float(bpm)
    def x(beat): return 18 + 804 * sec(beat) / limit
    def y(note): return 110 - (note-73) * 12.8
    lines = [
        '<line class="axis" x1="18" x2="822" y1="110" y2="110"/>',
        '<g aria-hidden="true">'
    ]
    for beat in (3.5,7,10.5,14,17.5,21,24.5):
        lines.append(f'<line class="guide" x1="{x(beat):.3f}" x2="{x(beat):.3f}" y1="9" y2="210"/>')
    for n in sorted(notes,key=lambda k:(k["at"],k["track"])):
        start=x(n["at"])
        width=x(n["at"]+n["duration"])-start
        pitch=int(n["pitch"])
        track="cord" if n["track"]=="Cable" else "bell"
        top=y(pitch)-(4 if track=="cord" else 0)
        lines.append(f'<rect class="bar {track}" x="{start:.3f}" y="{top:.3f}" width="{width:.3f}" height="4" data-pitch="{pitch}"/>')
    lines.append("</g>")
    items={
        "PLOT":"\n".join(lines), "MP3":base64.b64encode(mp3.read_bytes()).decode("ascii"),
        "DURATION":f"{limit:.3f}", "PASS":f"{sec(14):.3f}", "LAND":f"{sec(21):.3f}",
        "MEET":f"{sec(24):.2f}",
    }
    page=(HERE/"listen.template").read_text(encoding="utf-8")
    for key,value in items.items():
        assert "@@"+key+"@@" in page
        page=page.replace("@@"+key+"@@",value)
    assert "@@" not in page
    return page.encode("utf-8")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    result=render()
    out=HERE/"listen.html"
    if args.check:
        if not out.exists() or out.read_bytes()!=result:
            raise SystemExit("Counterweight listener differs from the score or MP3")
        print("Counterweight listener reproduced byte for byte")
    else:
        out.write_bytes(result)
