"""Build a single offline page from the canonical story and GPT Paint PNGs."""
from argparse import ArgumentParser
from base64 import b64encode
from html import escape
from pathlib import Path

HOME = Path(__file__).resolve().parent
SOURCE = HOME / "README.md"
TARGET = HOME / "read.html"
SLIPS = (
    ("Thursday", "one-shoe.png"),
    ("Friday", "one-shoe.png"),
    ("Monday", "no-shoe.png"),
)
TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@TITLE@@</title>
<style>
:root{color-scheme:light;--paper:#fff9e9;--ink:#23352f;--rail:#214d44;--tea:#f7e4b7}
*{box-sizing:border-box}
body{background:#d8dfcf;color:var(--ink);margin:0;font:1.15rem/1.57 Georgia,serif}
main{max-width:45rem;margin:auto;background:var(--paper);min-height:100vh;padding:clamp(1rem,5vw,3rem)}
header{border-top:.55rem solid var(--rail);border-bottom:2px solid var(--rail);padding:.85rem 0 1.2rem;margin-bottom:1.5rem}
.kicker{margin:0;color:#325849;font:bold .78rem/1.3 system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase}
h1{font-size:clamp(2.5rem,9vw,4.4rem);letter-spacing:-.045em;line-height:.98;margin:.3em 0 0;text-wrap:balance}
article>p{margin:1em 0}
.receipt{background:var(--tea);border:1px solid #ac9364;border-top:.22rem solid #766041;border-bottom:.16rem dashed #967f55;margin:1.25rem 0;padding:.85rem 1rem}
blockquote{margin:0 0 .7rem;font:bold .88rem/1.46 ui-monospace,monospace;letter-spacing:.025em}
summary{cursor:pointer;color:#225245;font:600 .9rem/1.35 system-ui,sans-serif;padding:.45rem 0;min-height:44px}
summary:focus-visible{outline:3px solid #225245;outline-offset:3px}
img{display:block;margin:.4rem 0 .1rem;border:1px solid #476255;width:min(100%,352px);height:auto}
footer{border-top:2px solid var(--rail);margin-top:2rem;padding-top:1rem;color:#325849;font:600 .8rem/1.4 system-ui,sans-serif}
</style>
</head>
<body>
<main>
<header><p class="kicker">Platform Two · a station story</p><h1>@@TITLE@@</h1></header>
<article aria-label="Story">
@@STORY@@
</article>
<footer>End of receipt.</footer>
</main>
</body>
</html>
"""


def render():
    source, rest = SOURCE.read_text(encoding="utf-8").split("\n---\n", 1)
    heading, body = source.strip().split("\n\n", 1)
    if not heading.startswith("# ") or not rest.strip():
        raise ValueError("expected a story heading and project notes")
    title = escape(heading[2:])
    bits = []
    slips = iter(SLIPS)
    for paragraph in body.split("\n\n"):
        if paragraph.startswith("> "):
            day, filename = next(slips)
            payload = b64encode((HOME/filename).read_bytes()).decode("ascii")
            ticket = escape(paragraph[2:])
            bits.append(
                f'<div class="receipt"><blockquote>{ticket}</blockquote>'
                f'<details><summary>See {day}’s receipt in the machine</summary>'
                f'<img src="data:image/png;base64,{payload}" width="352" height="224" '
                'alt="The printed slip protrudes from a green enamel vending machine.">'
                '</details></div>'
            )
        else:
            bits.append(f"<p>{escape(paragraph)}</p>")
    if next(slips, None) is not None:
        raise ValueError("missing a receipt in the story")
    return TEMPLATE.replace("@@TITLE@@", title).replace("@@STORY@@", "\n".join(bits)).encode("utf-8")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    fresh = render()
    if args.check:
        if fresh != TARGET.read_bytes():
            parser.exit(1, "read.html differs from the story and art; rebuild it\n")
    else:
        TARGET.write_bytes(fresh)


if __name__ == "__main__":
    main()
