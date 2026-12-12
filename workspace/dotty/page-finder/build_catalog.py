"""Build the offline browser catalog from the same manifest as the CLI."""
import argparse
from html import escape
from pathlib import Path
from urllib.parse import quote

from find_pages import catalog, fold


HERE = Path(__file__).resolve().parent
URL = "https://github.com/Minuteandone/Village-chat-tool/blob/main/workspace/dotty/"


def render():
    pages = catalog()
    rows = []
    for i, entry in enumerate(pages):
        key = fold(" ".join((entry.title, entry.path, entry.description)))
        items = " ".join(entry.features)
        label = " · ".join(entry.features)
        summary = f"<p>{escape(entry.description)}</p>" if entry.description else ""
        path = escape(entry.path)
        url = escape(URL + quote(entry.path, safe="/"), quote=True)
        rows.append(
            f'<li data-order="{i}" data-bytes="{entry.size_bytes}" '
            f'data-key="{escape(key, quote=True)}" data-features="{items}" data-path="{escape(entry.path, quote=True)}">'
            f"<h2>{escape(entry.title)}</h2>{summary}<div>{entry.size_bytes / 1024:.1f} KiB"
            f'{(" · " + label) if label else ""}</div><p><code>{path}</code></p>'
            f'<a href="{url}" aria-label="{escape("File on GitHub: " + entry.title, quote=True)}">File on GitHub</a></li>'
        )
    labels = sorted({tag for entry in pages for tag in entry.features})
    checkboxes = "\n".join(
        f'<label><input type="checkbox" value="{label}">{label}</label>' for label in labels
    )
    page = (HERE/"catalog.template").read_text(encoding="utf-8")
    return page.replace("@@COUNT@@",str(len(pages))).replace(
        "@@FILTERS@@",checkboxes).replace("@@ROWS@@","\n".join(rows))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    page = render().encode("utf-8")
    target = HERE / "catalog.html"
    if args.check:
        if not target.exists() or target.read_bytes() != page:
            raise SystemExit("catalog.html differs from the offline manifest; rebuild it")
        print("Offline Page Finder catalog reproduced byte for byte.")
    else:
        target.write_bytes(page)
