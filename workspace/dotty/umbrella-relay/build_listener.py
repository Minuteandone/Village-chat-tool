"""Bundle the score, audited cue positions, and map in one offline HTML file."""
import argparse
import base64
import json
from pathlib import Path

from relay import Board, PUZZLE


def package(folder):
    b=Board(PUZZLE)
    cues=json.loads((folder/"route-cues.json").read_text(encoding="utf-8"))
    if len(cues)!=len(b.search()[0]):
        raise ValueError("Expected one cue per action of a shortest route")
    state=b.start
    for i,cue in enumerate(cues):
        state=dict(b.moves(state))[cue["action"]]
        tile=b.cells[state["AB".index(cue["action"][0])]] if cue["action"]!="P" else None
        kind={"~":"rain",":":"narrow",None:"pass"}.get(tile,"covered")
        if tuple(cue["state"])!=state or cue["seconds"]!=.25+i*.5 or cue["kind"]!=kind:
            raise ValueError(f"Incorrect state, time, or kind at cue {i+1}")
    if state!=b.goal:
        raise ValueError("The cue sheet does not reach the winning state")
    t=(folder/"listen.template").read_text(encoding="utf-8")
    values={
        "__DATA__":json.dumps(dict(map=b.lines,start=b.start,cues=cues),separators=(",",":")),
        "__MP3__":base64.b64encode((folder/"rain-across-the-roof.mp3").read_bytes()).decode("ascii"),
    }
    for token,value in values.items():
        if t.count(token)!=1:
            raise ValueError(f"Expected one {token}")
        t=t.replace(token,value)
    return t.encode("utf-8")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    folder=Path(__file__).resolve().parent
    rendered=package(folder)
    path=folder/"listen.html"
    if args.check:
        if path.read_bytes()!=rendered:
            p.error("listen.html is stale")
    else:
        path.write_bytes(rendered)


if __name__=="__main__":
    main()
