"""Build/check the dependency-free Relay desk from the measured score."""
import argparse
import base64
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def render():
    result=json.loads((HERE/"measurement.json").read_text())
    events=result["events"]
    assert result["slot_seconds"]==0.3 and len(events)==32
    assert [e["at"] for e in events]==[round(.3*i,2) for i in range(32)]
    assert [e["slot"] for e in events]==list(range(1,33))
    assert [e["at"] for e in events[::8]]==result["cue_seconds"]
    assert {e["voice"] for e in events}=={"Wood","Reed"}
    cards=[]
    for j,group in enumerate(events[i:i+8] for i in range(0,32,8)):
        at=group[0]["at"]
        label=f"Phrase {j+1}, {at:.1f} seconds"
        marks="".join(
            f'<span class="slot {e["voice"].lower()}" data-voice="{e["voice"]}" '
            f'data-pitch="{escape(e["pitch"],quote=True)}"><i></i></span>'
            for e in group
        )
        cards.append(f'<button class="phrase" data-cue="{at}" aria-label="{label}" aria-disabled="true">'
                     f'<span>Phrase {j+1} <small>{at:.1f} s</small></span>'
                     f'<span class="slots" aria-hidden="true">{marks}</span></button>')
    page=(HERE/"listen.template.html").read_text().replace("@PHRASES@","\n".join(cards))
    handoffs=[]
    for i,(a,b) in enumerate(zip(events,events[1:])):
        if a["voice"]!=b["voice"]:
            label=f'{a["at"]:.1f} s: {a["voice"]} {a["pitch"]} → {b["voice"]} {b["pitch"]}'
            handoffs.append(f'<option value="{i}">{escape(label)}</option>')
    page=page.replace("@HANDOFFS@","\n".join(handoffs))
    for track in ("relay","wood","reed"):
        data=(HERE/(track+".flac")).read_bytes()
        assert data[:4]==b"fLaC"
        page=page.replace("@"+track.upper()+"@",base64.b64encode(data).decode())
    return page


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    dest=HERE/"listen.html"
    page=render()
    if args.check:
        if dest.read_text()!=page:
            parser.exit(1,"The listening desk needs a rebuild.\n")
        print("Verified the exact three FLAC embeds, 32 note slots, and four phrase cues.")
    else:
        dest.write_text(page)
