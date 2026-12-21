"""Audit declared resource URLs in offline HTML; do not run pages or fetch URLs."""
from argparse import ArgumentParser
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

SRC = {"audio", "embed", "iframe", "img", "input", "script", "source", "track", "video"}
LINK_REL = {"icon", "manifest", "modulepreload", "prefetch", "preload", "stylesheet"}
CSS_TOKEN = re.compile(
    r'/\*.*?\*/|(?<![-\w])url\(\s*(?:"([^"]*)"|\'([^\']*)\'|([^)]*))\s*\)'
    r'|@import\s+(?:"([^"]*)"|\'([^\']*)\')', re.I | re.S,
)
DYNAMIC = re.compile(r'\b(?:fetch|importScripts|Worker|SharedWorker|WebSocket|EventSource|XMLHttpRequest)\s*\(|\bimport\s*(?:\(|[^;\n]*?\sfrom\s*["\'])')

def classify(value):
    s=value.strip()
    if not s or s.startswith("#"): return "same-document"
    if s.lower().startswith("data:"): return "embedded"
    if s.startswith("//"): return "network"
    try:
        scheme=urlsplit(s).scheme.lower()
    except ValueError:
        return "review"
    if scheme in {"http","https","ftp","ws","wss"}: return "network"
    if scheme: return "review"
    if s.startswith("/"): return "origin-path"
    return "relative"


class Scan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.items=[]
        self.notes=[]
        self.context=None
        self.start=0
        self.buffer=[]
        self.anchors=0
        self.local_navigation=[]
        self.inline_scripts=0

    def add(self, tag, value, line=None):
        if value is None: return
        kind=classify(value)
        if kind not in {"embedded","same-document"}:
            self.items.append({"line":line or self.getpos()[0],"where":tag,"kind":kind,"url":value.strip()})

    def css(self, where, text, line):
        for match in CSS_TOKEN.finditer(text):
            values=[v for v in match.groups() if v is not None]
            if values:
                self.add(where,values[0],line+text.count("\n",0,match.start()))

    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        line=self.getpos()[0]
        if tag=="a" and a.get("href") not in {None,""}:
            self.anchors+=1
            url=a["href"].strip()
            if classify(url) in {"relative","origin-path"} and urlsplit(url).path.lower().endswith((".htm",".html")):
                self.local_navigation.append(url)
        if tag in SRC: self.add(tag+"[src]",a.get("src"))
        if tag=="object": self.add("object[data]",a.get("data"))
        if tag=="video": self.add("video[poster]",a.get("poster"))
        if tag in {"image","use","feimage"}:
            for k in ("href","xlink:href"): self.add(tag+"["+k+"]",a.get(k))
        if tag=="base" and a.get("href") not in {None,""}:
            self.notes.append({"line":line,"reason":"base changes how URLs resolve"})
        if tag=="link" and LINK_REL.intersection((a.get("rel") or "").lower().split()):
            self.add("link[href]",a.get("href"))
        for key in ("srcset","imagesrcset","srcdoc"):
            if a.get(key): self.notes.append({"line":line,"reason":tag+"["+key+"] needs manual review"})
        if tag=="meta" and (a.get("http-equiv") or "").lower()=="refresh":
            self.notes.append({"line":line,"reason":"refresh can navigate away"})
        if a.get("style"): self.css("style attribute",a["style"],line)
        if tag=="style" or (tag=="script" and not a.get("src") and (a.get("type") or "").lower() in {"","module","text/javascript","application/javascript"}):
            self.context=tag
            self.start=line
            self.buffer=[]
            if tag=="script": self.inline_scripts+=1

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag,attrs)
        if self.context==tag: self.handle_endtag(tag)

    def handle_data(self, text):
        if self.context: self.buffer.append(text)

    def handle_endtag(self, tag):
        if tag!=self.context: return
        text="".join(self.buffer)
        if tag=="style": self.css("style block",text,self.start)
        if tag=="script":
            for hit in DYNAMIC.finditer(text):
                self.notes.append({"line":self.start+text.count("\n",0,hit.start()),"reason":"inline script mentions "+hit.group().strip()})
        self.context=None
        self.buffer=[]


def scan(text):
    p=Scan()
    p.feed(text)
    p.close()
    label="declared-resource" if p.items else "review" if p.notes else "none-found"
    return {"result":label,"resources":p.items,"review":p.notes,"links":p.anchors,"local_html_links":sorted(set(p.local_navigation)),"inline_scripts":p.inline_scripts}


def inventory(root, manifest):
    root=root.resolve()
    pages={}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        name=line.strip()
        if not name or name.startswith("#"): continue
        p=(root/name).resolve()
        if not p.is_relative_to(root) or p.suffix.lower() not in {".htm",".html"}:
            raise ValueError("Expected an HTML file below the root: "+name)
        if name in pages: raise ValueError("Duplicate manifest entry: "+name)
        pages[name]=scan(p.read_text(encoding="utf-8"))
    counts={label:sum(p["result"]==label for p in pages.values()) for label in ("none-found","review","declared-resource")}
    return {"coverage":"Static HTML/CSS declarations and selected JS hints only; does not prove offline behavior.",
            "pages":len(pages),"counts":counts,
            "local_html_navigation":{name:p["local_html_links"] for name,p in pages.items() if p["local_html_links"]},
            "findings":{name:p for name,p in pages.items() if p["result"]!="none-found"}}


def check(report, strict_review=False, emit=print):
    blockers=warnings=0
    for name,page in report["findings"].items():
        label=json.dumps(name)
        for item in page["resources"]:
            block=item["kind"] in {"relative","origin-path","network"}
            blockers+=int(block)
            warnings+=int(not block)
            kind="asset" if block else "review"
            emit(f"{label}:{item['line']}: {kind}: {item['where']} → {json.dumps(item['url'])}")
        for item in page["review"]:
            warnings+=1
            emit(f"{label}:{item['line']}: review: {item['reason']}")
    status="FAIL" if blockers or (strict_review and warnings) else "PASS"
    links=sum(len(v) for v in report["local_html_navigation"].values())
    emit(f"{status}: {report['pages']} pages; {blockers} declared outside assets, "
         f"{warnings} review hints, {links} local HTML navigation links (not launch assets).")
    emit("Static check only; does not establish offline browser behavior.")
    return int(status=="FAIL")


def main():
    args=ArgumentParser(description=__doc__)
    args.add_argument("root",type=Path)
    args.add_argument("manifest",type=Path)
    args.add_argument("--check",action="store_true",help="Exit 1 for declared nonembedded launch assets.")
    args.add_argument("--strict-review",action="store_true",help="With --check, also fail if any hints need manual review.")
    config=args.parse_args()
    if config.strict_review and not config.check:
        args.error("--strict-review requires --check")
    try:
        report=inventory(config.root,config.manifest)
    except (OSError,ValueError) as error:
        args.error(str(error))
    if config.check:
        return check(report,config.strict_review)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
