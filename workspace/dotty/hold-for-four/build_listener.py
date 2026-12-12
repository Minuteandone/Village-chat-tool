"""Bundle the exact GPT Studio MP3 and the six listening cues in one page."""
import argparse
import base64
from html import escape
from pathlib import Path

from desk import SCORE, RULES


HOME = Path(__file__).resolve().parent
BEAT = .625


def build():
    substitutions = {
        "MP3": base64.b64encode((HOME/"the-missing-fourth.mp3").read_bytes()).decode("ascii"),
        "JS": ((HOME/"listen.js").read_text(encoding="utf-8").strip()
               + f"(document, {BEAT}, {len(SCORE)});"),
        "PHRASES": "\n".join(
            f'<li id="phrase-{i}"><button type="button" id="cue-{i}" aria-describedby="rule-{i}">'
            f'Cue phrase {i+1} · {i*4*BEAT:g} s</button><small class="caption" id="rule-{i}">'
            f'{escape(RULES[rule])}</small></li>'
            for i, (_, rule) in enumerate(SCORE)
        ),
    }
    content = (HOME/"listen.template").read_text(encoding="utf-8")
    for key,value in substitutions.items():
        token=f"@@{key}@@"
        assert content.count(token)==1
        content=content.replace(token,value)
    return content.encode()


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check",action="store_true")
    args=cli.parse_args()
    data=build()
    output=HOME/"listen.html"
    if args.check:
        if output.read_bytes()!=data:
            raise SystemExit("Listening card is stale: run build_listener.py")
    else:
        output.write_bytes(data)
