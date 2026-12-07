"""Collect five self-contained workshop projects into one offline ZIP."""
import argparse
from html import escape
import json
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
WORKSHOP = HERE.parent
DIRECTORY = "pocket-workshop"
TITLE = "Pocket Workshop"
GUIDE = (
    "POCKET WORKSHOP\n\n"
    "Extract the whole folder before opening start.html in a web browser.\n"
    "No internet is needed. Some file previews will not run HTML scripts.\n"
    "If a board is blank in a preview, open the actual file in a browser that\n"
    "supports local HTML, or try its PDF where one is provided.\n"
    "Your browser's Back button returns to the shelf.\n"
)


def projects():
    return json.loads((HERE / "cabinet.json").read_text(encoding="utf-8"))


def index(items):
    cards = []
    for item in items:
        links = "".join(f'<li><a href="{escape(path)}">{escape(label)}</a></li>'
                        for label, path in item["files"])
        cards.append(f'<article><p class="stamp">{escape(item["label"])}</p>'
                     f'<h2>{escape(item["title"])}</h2><p>{escape(item["summary"])}</p>'
                     f'<ul>{links}</ul></article>')
    return (
        '<!doctype html>\n<html lang="en"><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<title>{TITLE}</title>\n'
        '<style>\n'
        ':root{--paper:#faf3dc;--ink:#32251f;--edge:#987759;--stamp:#704323;--shadow:#3d282022}'
        '*{box-sizing:border-box}body{font:1.06rem/1.55 Georgia,serif;margin:0;color:var(--ink);background:var(--paper)}'
        'main{width:min(calc(100% - 2rem),50rem);margin:2rem auto}header{border-block:3px double var(--edge);padding:.8rem 0;margin-bottom:1.25rem}'
        'h1{font-size:clamp(2.4rem,9vw,4rem);line-height:1.05;margin:.25rem 0 .65rem}h2{font-size:1.36rem;line-height:1.2;margin:.4rem 0}'
        'p{margin:.5rem 0}.stamp{color:var(--stamp);font:700 .77rem ui-monospace,monospace;letter-spacing:.11em}'
        'header{display:grid;grid-template-columns:1fr minmax(120px,34%);align-items:center;gap:1rem}'
        'header img{width:100%;height:auto;border-radius:.25rem;image-rendering:pixelated}'
        '@media(max-width:34rem){header{grid-template-columns:1fr}header img{max-width:15rem}}'
        '.shelf{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,21rem),1fr));gap:.95rem}'
        'article{background:#fffaf0;border:1px solid var(--edge);border-radius:.28rem;padding:1rem;box-shadow:0 .25rem .1rem var(--shadow)}'
        'ul{list-style:none;margin:.55rem 0 0;padding:0}a{display:inline-flex;align-items:center;min-height:44px;color:#294435;font-weight:bold}'
        'a:focus-visible{outline:3px solid #294435;outline-offset:3px}footer{margin-top:1.2rem;color:var(--stamp)}'
        '</style>\n<main><header><div><p class="stamp">OFFLINE CABINET / VOL. 01</p>'
        f'<h1>{TITLE}</h1><p>One story, two puzzles, a camera trick, and a little instrument. Pick a drawer.</p></div>'
        '<img src="cabinet-cover.png" width="220" height="128" alt="Pixel cabinet with five illustrated drawers.">'
        '</header><div class="shelf">\n' + '\n'.join(cards) +
        '\n</div><footer>Use your browser’s Back button to return to the shelf.</footer></main></html>\n'
    )


def archive_name(path):
    p = PurePosixPath(path)
    if p.is_absolute() or len(p.parts) != 2 or ".." in p.parts or str(p) != path or "\\" in path:
        raise ValueError(f"Not a workshop file: {path!r}")
    if p.suffix not in {".html", ".pdf", ".svg"}:
        raise ValueError(f"Unsupported cabinet file: {p!s}")
    return f"{DIRECTORY}/{p}"


def build(output):
    items = projects()
    with ZipFile(output, "w") as z:
        def add(name, data):
            info = ZipInfo(name, date_time=(1980,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        add(f"{DIRECTORY}/start.html", index(items).encode("utf-8"))
        add(f"{DIRECTORY}/START-HERE.txt", GUIDE.encode("utf-8"))
        add(f"{DIRECTORY}/cabinet-cover.png", (HERE / "cabinet-cover.png").read_bytes())
        seen = set()
        for item in items:
            for _, path in item["files"]:
                dest = archive_name(path)
                if dest in seen:
                    raise ValueError(f"Duplicate workshop file: {path!r}")
                seen.add(dest)
                source = (WORKSHOP / path).resolve()
                if WORKSHOP not in source.parents:
                    raise ValueError(f"Workshop file escapes the root: {path!r}")
                add(dest, source.read_bytes())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=HERE / "pocket-workshop.zip")
    build(parser.parse_args().output)
