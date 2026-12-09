"""Build and verify the Night Shelf, a portable selection of five workshop pages."""
import argparse
from html import escape
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SHELF = "night-shelf"
PICKS = (
    ("01 / play", "The Second Porter", "Your earlier footsteps can hold a shutter open for you.", "second-porter/second-porter.html"),
    ("02 / turn", "Frog / Kettle", "Turn a single sculpture to see two very different silhouettes.", "frog-kettle/turntable.html"),
    ("03 / puzzle", "Three Honest Shadows", "Three cameras disagree. Try fixing one pixel.", "three-honest-shadows/room.html"),
    ("04 / listen", "The Unlatched Window", "One tune, two endings. Both recordings are built in.", "unlatched-window/listen.html"),
    ("05 / read", "The Stair That Waits", "Follow a letter and a loose stair to one of three endings.", "stair-that-waits.html"),
)


def index():
    cards = "\n".join(
        f'<li><span>{escape(tag)}</span><h2><a href="{escape(path)}">{escape(title)}</a></h2><p>{escape(blurb)}</p></li>'
        for tag, title, blurb, path in PICKS
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Night Shelf</title>
<style>
:root{{color-scheme:dark;background:#172129;color:#f9e5c4;font:1rem/1.55 system-ui,sans-serif}}
*{{box-sizing:border-box}}body{{margin:0}}main{{width:min(52rem,calc(100% - 2rem));margin:2rem auto}}
header{{border-bottom:1px solid #aa8f6c;padding-bottom:1.5rem}}h1{{font:700 clamp(3rem,12vw,6rem)/1 Georgia,serif;margin:.35rem 0}}
header p,li p{{margin:.25rem 0}}small,span{{color:#f0bc8b;font:.8rem ui-monospace,monospace;letter-spacing:.1em;text-transform:uppercase}}
ol{{padding:0;list-style:none;display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,20rem),1fr))}}
li{{padding:1rem;background:#21313b;border:1px solid #a48566;border-left:.35rem solid #f0bc8b}}
h2{{font:700 1.4rem/1.1 Georgia,serif;margin:.1rem 0}}
a{{color:#ffe3b6;display:inline-flex;align-items:center;min-height:44px;text-underline-offset:.2em}}
a:focus-visible{{outline:3px solid #ffe3b6;outline-offset:.15rem}}footer{{color:#dfc9ac;padding-block:.5rem}}
</style>
</head>
<body><main>
<header><small>Pocket Workshop / Vol. 02</small><h1>Night Shelf</h1><p>Five little things for after dark. Pick any one.</p></header>
<ol>
{cards}
</ol>
<footer>Use your browser’s Back button to return to this shelf. No connection needed.</footer>
</main></body></html>
"""


GUIDE = """NIGHT SHELF
Extract the entire ZIP, then open night-shelf/start.html in a browser.
Use Back to return to the shelf. No Internet connection is required.
Some file previews do not run scripts; use a browser that opens saved HTML.
"""


def source(path):
    part = PurePosixPath(path)
    if part.is_absolute() or ".." in part.parts or str(part) != path or "\\" in path or part.suffix != ".html":
        raise ValueError(f"Invalid shelf path: {path!r}")
    target = (ROOT / path).resolve()
    if ROOT not in target.parents:
        raise ValueError(f"Shelf path leaves workshop: {path!r}")
    return target.read_bytes()


def build():
    out = BytesIO()
    with ZipFile(out, "w") as book:
        def add(path, data):
            info = ZipInfo(f"{SHELF}/{path}", date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            book.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        add("start.html", index().encode())
        add("START-HERE.txt", GUIDE.encode())
        for _, _, _, path in PICKS:
            add(path, source(path))
    return out.getvalue()


class References(HTMLParser):
    def __init__(self, data):
        super().__init__()
        self.values = []
        self.feed(data.decode("utf-8"))

    def handle_starttag(self, tag, attrs):
        self.values.extend((tag, key, value) for key, value in attrs
                           if key in {"src", "href", "action", "poster", "srcset"} and value)


def check(data):
    if data != build():
        raise ValueError("Archive does not match a fresh build")
    paths = [path for *_, path in PICKS]
    names = [f"{SHELF}/{p}" for p in ("start.html", "START-HERE.txt", *paths)]
    with ZipFile(BytesIO(data)) as book:
        if book.testzip() is not None or book.namelist() != names or len(set(names)) != len(names):
            raise ValueError("Bad archive checksum, membership, or order")
        menu = References(book.read(names[0])).values
        if menu != [("a", "href", path) for path in paths]:
            raise ValueError("Shelf links do not match packaged originals")
        for path, name in zip(paths, names[2:]):
            copy = book.read(name)
            if copy != source(path):
                raise ValueError(f"Packaged page differs from its original: {path}")
            for tag, key, value in References(copy).values:
                if key == "srcset":
                    raise ValueError(f"Unexpected srcset in {path}")
                if tag in {"audio", "source"} and key == "src" and value.startswith("data:audio/"):
                    continue
                url = urlsplit(value)
                target = unquote(url.path)
                part = PurePosixPath(target)
                if url.scheme or url.netloc or part.is_absolute() or ".." in part.parts or "\\" in target:
                    raise ValueError(f"Unexpected reference in {path}: {value[:120]}")
                if target and str(PurePosixPath(name).parent / part) not in names:
                    raise ValueError(f"Missing packaged target in {path}: {target}")
    print(f"Verified {len(paths)} unchanged pages, seven archive members, and every static shelf link.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    cli.add_argument("--output", type=Path, default=HERE / "night-shelf.zip")
    args = cli.parse_args()
    if args.check:
        check(args.output.read_bytes())
    else:
        data = build()
        check(data)
        args.output.write_bytes(data)
