"""Build the standalone print-and-audio view, without a Studio installation."""
import argparse
import ast
from base64 import b64encode
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_masks():
    score = ast.parse((ROOT/"score.py").read_text())
    for statement in score.body:
        if isinstance(statement, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "INK" for t in statement.targets
        ):
            result = ast.literal_eval(statement.value)
            assert len(result)==6 and all(0 <= x <= 65535 for x in result)
            return result
    raise ValueError("missing INK in score")


def build():
    masks = read_masks()
    panels = []
    for i, ink in enumerate(masks):
        past = masks[i-1] if i else 0
        rows = []
        for y in range(4):
            pixels = []
            for x in range(4):
                bit = 1 << (y*4+x)
                kind = "pixel"
                if ink & bit:
                    kind += " ink" if past & bit else " ink fresh"
                pixels.append(f'<span class="{kind}"></span>')
            rows.append('<span class="row">'+"".join(pixels)+'</span>')
        panels.append(f'<button class="print" type="button" disabled>Impression {i+1}'
                      '<span class="stamp" aria-hidden="true">'+"".join(rows)+'</span></button>')
    audio = b64encode((ROOT/"ink-takes-the-light.mp3").read_bytes()).decode("ascii")
    template = (ROOT/"listen.template").read_text()
    for key, content in (("@AUDIO@",audio),("@PRINTS@","\n".join(panels)),("@MASKS@",str(list(masks)))):
        assert template.count(key)==1
        template = template.replace(key,content)
    return template.encode("utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    target=ROOT/"listen.html"
    result=build()
    if args.check:
        if target.read_bytes()!=result:
            raise SystemExit("listen.html is stale; run build_listener.py")
        print("Ink Takes the Light: exactly reproduced standalone listener.")
    else:
        target.write_bytes(result)
