"""Report a small set of static entry-point checks for offline HTML pages."""
import argparse
from collections import Counter
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
import json
from pathlib import Path
import re

HOME=Path(__file__).resolve().parent.parent
VOID=set("area base br col embed hr img input link meta param source track wbr".split())
INVISIBLE=set("script style template".split())


@dataclass(frozen=True,order=True)
class Note:
    line:int
    check:str
    detail:str


class Review(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.notes=[]
        self.stack=[]
        self.lang=False
        self.viewport=False
        self.titles=[]
        self.headings=[]
        self.buttons=[]
        self.ids=set()

    def handle_starttag(self, tag, attrs):
        attrs={k:(v or "") for k,v in attrs}
        line=self.getpos()[0]
        inert=any(t in INVISIBLE for t,_,_ in self.stack)
        hidden=inert or any(h for _,h,_ in self.stack) or (
            "hidden" in attrs or attrs.get("aria-hidden","").lower()=="true")
        entry=None
        if not inert:
            if "id" in attrs:
                self.ids.add(attrs["id"])
            if tag=="html":
                self.lang=bool(attrs.get("lang","").strip())
            if tag=="meta" and attrs.get("name","").lower()=="viewport":
                self.viewport=any(re.fullmatch(r"\s*width\s*=\s*device-width\s*",part,re.I)
                                  for part in attrs.get("content","").split(","))
            if not hidden and tag in ("title","h1","button"):
                entry=(line,attrs,[])
                {"title":self.titles,"h1":self.headings,"button":self.buttons}[tag].append(entry)
            if not hidden and tag=="img":
                if "alt" not in attrs:
                    self.notes.append(Note(line,"image-alt","Visible img has no alt attribute; use alt=\"\" only if decorative."))
                elif attrs["alt"].strip():
                    self.handle_data(attrs["alt"])
        if tag not in VOID:
            self.stack.append((tag,hidden,entry))

    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_data(self,data):
        if any(t in INVISIBLE or hidden for t,hidden,_ in self.stack):
            return
        for _,_,entry in self.stack:
            if entry is not None:
                entry[2].append(data)

    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==tag:
                del self.stack[i:]
                break

    def results(self):
        if not self.lang:
            self.notes.append(Note(1,"language","No nonempty lang on the html element."))
        if not self.viewport:
            self.notes.append(Note(1,"viewport","No width=device-width viewport declaration."))
        if not any("".join(text).strip() for _,_,text in self.titles):
            self.notes.append(Note(1,"title","No nonempty title in the source."))
        if not any("".join(text).strip() for _,_,text in self.headings):
            self.notes.append(Note(1,"heading","No nonempty h1 in the source; inspect the page outline."))
        for line,attrs,text in self.buttons:
            label="Button" + (" #"+attrs["id"] if attrs.get("id") else "")
            targets=attrs.get("aria-labelledby","").split()
            missing=[value for value in targets if value not in self.ids]
            if missing:
                self.notes.append(Note(line,"button-reference",label+" label ID not found in source: "+", ".join(missing)))
            if not ((targets and not missing) or "".join(text).strip() or
                    attrs.get("aria-label","").strip() or attrs.get("title","").strip()):
                self.notes.append(Note(line,"button-label",label+" has no name candidate in source; inspect its runtime name."))
        return sorted(set(self.notes))


def inspect(text):
    review=Review()
    review.feed(text)
    review.close()
    return review.results()


def manifest(home):
    files=[Path(p) for line in (home/"offline-pages.txt").read_text(encoding="utf-8").splitlines()
           if (p:=line.strip()) and not p.startswith("#")]
    files.append(Path("page-finder/catalog.html"))
    if len(set(files))!=len(files):
        raise ValueError("Duplicate entry in offline page list")
    for path in files:
        if path.is_absolute() or ".." in path.parts or path.suffix!=".html":
            raise ValueError(f"Not a relative workshop HTML path: {path}")
        (home/path).resolve().relative_to(home.resolve())
    return files


def audit(home):
    return {path.as_posix():inspect((home/path).read_text(encoding="utf-8"))
            for path in manifest(home)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json",action="store_true")
    args=parser.parse_args()
    try:
        pages=audit(HOME)
    except (ValueError,OSError) as error:
        parser.exit(2,f"Cannot read workshop pages: {error}\n")
    counts=Counter(n.check for notes in pages.values() for n in notes)
    if args.json:
        print(json.dumps(dict(pages=len(pages),counts=dict(sorted(counts.items())),
                              notes=[dict(path=path,**asdict(note))
                                     for path,notes in pages.items() for note in notes]),indent=2))
    else:
        for path,notes in pages.items():
            for note in notes:
                print(f"{path}:{note.line} [{note.check}] {note.detail}")
        print(f"Scanned {len(pages)} pages; {sum(counts.values())} notes, "
              f"{sum(bool(n) for n in pages.values())} pages flagged for review.")
        print("Source review only. It does not check the rendered accessibility tree.")


if __name__=="__main__":
    main()
