"""List declarative resources an HTML file does not carry inside itself."""
import argparse
from collections import Counter
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit


TAGS = {
    "audio": ("src",), "embed": ("src",), "iframe": ("src",),
    "img": ("src",), "input": ("src",), "object": ("data",),
    "script": ("src",), "source": ("src",), "track": ("src",),
    "video": ("src", "poster"), "image": ("href", "xlink:href"),
    "use": ("href", "xlink:href"), "feimage": ("href", "xlink:href"),
}
LINKS = {"stylesheet","icon","apple-touch-icon","manifest","preload",
         "prefetch","modulepreload","dns-prefetch","preconnect","prerender"}
SVG_PRESENTATION = (
    "fill", "stroke", "filter", "clip-path", "mask",
    "marker", "marker-start", "marker-mid", "marker-end", "cursor",
)
CSS_TOKEN = re.compile(
    r'''/\*[\s\S]*?\*/'''
    r'''|(?<![\w-])url\(\s*(?:"(?P<dq>[^"]*)"|'(?P<sq>[^']*)'|(?P<raw>[^)]*))\s*\)'''
    r'''|@import(?:\s|/\*[\s\S]*?\*/)+(?:"(?P<idq>[^"]*)"|'(?P<isq>[^']*)')'''
    r'''|(?<![\w-])(?P<compound>(?:-webkit-)?image-set)\('''
    r'''|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*' ''',
    re.IGNORECASE | re.VERBOSE,
)


@dataclass(frozen=True)
class Finding:
    line: int
    slot: str
    kind: str
    value: str = ""


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.findings = []
        self.embedded = 0
        self.fragments = 0
        self.scripts = 0
        self.style = False
        self.svg_depth = 0

    def flag(self, line, slot, kind, value=""):
        self.findings.append(Finding(line,slot,kind,value))

    def url(self, line, slot, value):
        v=value.strip()
        if not v:
            return
        if v.startswith("#"):
            self.fragments += 1
            return
        if v.lower().startswith("data:"):
            self.embedded += 1
            return
        # Backslashes and pasted control characters can resolve differently in browsers.
        if "\\" in v or any(ord(ch)<32 for ch in v):
            self.flag(line,slot,"manual review",v)
            return
        try:
            u = urlsplit(v)
        except ValueError:
            self.flag(line,slot,"manual review",v)
            return
        kind = ("network" if u.netloc or v.startswith("//") or u.scheme in {"http","https"}
                else "other scheme" if u.scheme
                else "root path" if v.startswith("/")
                else "same folder or relative path")
        self.flag(line,slot,kind,v)

    def css(self, line, value, slot="CSS"):
        first_line = line
        cursor = 0
        for token in CSS_TOKEN.finditer(value):
            line += value.count("\n",cursor,token.start())
            cursor = token.start()
            if token.group("compound") is not None:
                self.flag(line,slot,"manual review","image-set() candidates")
                continue
            v = next((i for i in token.groups() if i is not None),None)
            if v is not None:
                self.url(line,slot,v)
        escape = value.find("\\")
        if escape >= 0:
            self.flag(first_line + value.count("\n",0,escape),slot,"manual review","CSS contains escapes")

    def handle_starttag(self, tag, attrs):
        values=dict((k,v or "") for k,v in attrs)
        line,_=self.getpos()
        if tag == "svg":
            self.svg_depth += 1
        for key in TAGS.get(tag,()):
            if key in values:
                self.url(line,f"{tag}[{key}]",values[key])
        if tag == "link" and LINKS.intersection(values.get("rel","").lower().split()):
            self.url(line,"link[href]",values.get("href",""))
        if tag == "meta" and values.get("http-equiv","").strip().lower()=="refresh":
            self.flag(line,"meta refresh","manual review","automatic navigation")
        if tag == "base" and "href" in values:
            self.flag(line,"base[href]","manual review","changes relative addressing")
        for key in ("srcset","imagesrcset","srcdoc"):
            if values.get(key):
                self.flag(line,f"{tag}[{key}]","manual review","compound or nested source")
        if tag == "script" and not values.get("src"):
            self.scripts += 1
        if "style" in values:
            self.css(line,values["style"])
        if self.svg_depth:
            for key in SVG_PRESENTATION:
                if key in values:
                    self.css(line,values[key],f"{tag}[{key}]")
        if tag == "style":
            self.style=True

    def handle_endtag(self, tag):
        if tag == "svg" and self.svg_depth:
            self.svg_depth -= 1
        if tag == "style":
            self.style=False

    def handle_data(self, data):
        if self.style:
            self.css(self.getpos()[0],data)


def scan(text):
    page=Page()
    page.feed(text)
    page.close()
    return page


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("page",type=Path,nargs="+")
    p.add_argument("--summary",action="store_true",help="omit reference values")
    p.add_argument("--strict",action="store_true",help="exit 1 for a dependency or review flag")
    a=p.parse_args()
    dirty=False
    for file in a.page:
        try:
            with file.open("rb") as f:
                data=f.read(16*1024*1024+1)
            if len(data)>16*1024*1024:
                raise ValueError("input exceeds 16 MiB")
            page=scan(data.decode("utf-8-sig"))
        except (OSError,ValueError,UnicodeError) as exc:
            p.exit(2,f"Bundle Check: {exc}\n")
        counts=Counter(x.kind for x in page.findings)
        totals=", ".join(f"{n} {kind}" for kind,n in sorted(counts.items()))
        print(f"{str(file)!r}: {totals or 'no listed dependencies'}; {page.embedded} data URL(s), "
              f"{page.fragments} fragment(s), {page.scripts} inline script block(s) not executed.")
        for x in page.findings:
            if not a.summary:
                # repr prevents newlines and control codes in the listed values taking effect.
                print(f"  {x.line}: {x.slot}: {x.kind}: {x.value[:160]!r}")
        dirty=dirty or bool(counts)
    return int(dirty and a.strict)


if __name__ == "__main__":
    raise SystemExit(main())
