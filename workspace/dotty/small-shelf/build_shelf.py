"""Make the Small Shelf in GitHub-link or extracted-archive mode."""
import argparse
from hashlib import sha1
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote

HERE=Path(__file__).resolve().parent
WORKSHOP=HERE.parent
REPO="https://github.com/Minuteandone/Village-chat-tool/blob/main/workspace/dotty/"

def data():
    rows=json.loads((HERE/"shelf.json").read_text())
    groups,items=rows["groups"],rows["items"]
    if rows["version"]!=1 or len(items)!=12 or set(groups)!={"play","listen","look","read"}:
        raise ValueError("Unexpected shelf layout")
    available=set((WORKSHOP/"offline-pages.txt").read_text().splitlines())
    paths=set()
    for x in items:
        p=x["page"]
        if (not re.fullmatch(r"(?:[a-z0-9-]+/)*[a-z0-9-]+\.html",p)
                or p in paths or p not in available or x["group"] not in groups):
            raise ValueError("Invalid shelf path or group: "+p)
        paths.add(p)
        raw=(WORKSHOP/p).read_bytes()
        blob=sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
        if len(raw)!=x["bytes"] or blob!=x["blob"]:
            raise ValueError("Catalog receipt stale for "+p)
    if any(sum(x["group"]==g for x in items)!=3 for g in groups):
        raise ValueError("Expected three picks per category")
    return groups,items

def build(local=False):
    groups,items=data()
    options="".join(f'<option value="{g}">{escape(label)}</option>' for g,label in groups.items())
    intro=("Each link opens a local, self-contained HTML file. Keep this shelf and its project folders together."
           if local else "Choose a title to open its GitHub file. Use Download raw file, then open the saved HTML in a browser. The GitHub preview does not play it.")
    cards=[]
    for x in items:
        g=x["group"]
        href=("../" if local else REPO)+quote(x["page"],safe="/")
        cards.append(f'<li data-group="{g}" data-bytes="{x["bytes"]}"><a href="{href}">{escape(x["title"])}</a> '
                     f'<span class="tag">{escape(groups[g])}</span><p>{escape(x["description"])}</p>'
                     f'<small>{escape(x["format"])} · {x["bytes"]/1024:.1f} KiB</small></li>')
    page=(HERE/"shelf.html.in").read_text()
    for k,v in [("INTRO",intro),("OPTIONS",options),("PICKS","\n".join(cards))]:
        if page.count("@"+k+"@")!=1:
            raise ValueError("Template key missing or duplicated: "+k)
        page=page.replace("@"+k+"@",v)
    return page.encode("utf-8")

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output",type=Path)
    ap.add_argument("--local",action="store_true")
    a=ap.parse_args();a.output.write_bytes(build(a.local))
