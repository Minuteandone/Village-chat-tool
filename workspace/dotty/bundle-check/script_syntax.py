"""Parse inline JavaScript without evaluating it or following dependencies."""
import argparse
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess

JAVASCRIPT_TYPES = frozenset({
    "", "application/ecmascript", "application/javascript", "application/x-ecmascript",
    "application/x-javascript", "text/ecmascript", "text/javascript", "text/jscript",
    "text/livescript", "text/x-ecmascript", "text/x-javascript",
    *(f"text/javascript1.{i}" for i in range(6)),
})
INERT = frozenset({"template", "noscript", "textarea", "title", "xmp", "iframe",
                   "noembed", "noframes", "plaintext", "style"})
LOCATION = re.compile(r"^(?:inline\.js|\[stdin\]):(\d+)\s*$", re.MULTILINE)
DETAIL = re.compile(r"^SyntaxError: (.+)$", re.MULTILINE)
CLASSIC = """
const vm=require('node:vm'), fs=require('node:fs');
try { new vm.Script(fs.readFileSync(0,'utf8'),{filename:'inline.js'}); }
catch(error) { process.stderr.write(error.stack); process.exitCode=1; }
"""


@dataclass
class Inline:
    line: int
    kind: str
    source: str = ""


class Scripts(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.scripts = []
        self.active = None
        self.inert = []

    def handle_starttag(self, tag, attrs):
        if self.inert:
            if tag == "template" and self.inert[-1] == "template":
                self.inert.append(tag)
            return
        if tag in INERT:
            self.inert.append(tag)
        if tag != "script":
            return
        # HTML uses the first occurrence of a duplicate attribute.
        attrs = dict(reversed(attrs))
        if "src" in attrs:
            return
        mime = (attrs.get("type") or "").strip().lower()
        if not mime and "type" not in attrs and attrs.get("language"):
            mime = "text/" + attrs["language"].strip().lower()
        if mime in JAVASCRIPT_TYPES or mime == "module":
            line = self.getpos()[0] + self.get_starttag_text().count("\n")
            self.active = Inline(line, "module" if mime == "module" else "classic")

    def handle_startendtag(self, tag, attrs):
        if tag == "script":
            self.handle_starttag(tag, attrs)

    def handle_data(self, data):
        if self.active is not None:
            self.active.source += data

    def handle_endtag(self, tag):
        if self.inert:
            if tag == self.inert[-1]:
                self.inert.pop()
            return
        if tag == "script" and self.active is not None:
            self.scripts.append(self.active)
            self.active = None


def preflight(path, node):
    parser = Scripts()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    errors = []
    if parser.active is not None:
        errors.append(f"{path}:{parser.active.line}: unclosed inline script")
    for script in parser.scripts:
        mode = ["--input-type=module", "--check"] if script.kind == "module" else ["-e", CLASSIC]
        result = subprocess.run([node, *mode], input=script.source,
                                text=True, capture_output=True, timeout=15)
        if result.returncode:
            place = LOCATION.search(result.stderr)
            detail = DETAIL.search(result.stderr)
            offset = int(place[1])-1 if place else 0
            message = detail[1] if detail else "the JavaScript parser did not finish"
            errors.append(f"{path}:{script.line+offset}: {script.kind} script: {message}")
    return len(parser.scripts), errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--node", default="node", help="path to the Node executable")
    p.add_argument("paths", type=Path, nargs="+", metavar="PAGE")
    args=p.parse_args()
    count=0
    errors=[]
    try:
        for path in args.paths:
            scripts, problems=preflight(path,args.node)
            count+=scripts
            errors.extend(problems)
    except (OSError, UnicodeError, subprocess.TimeoutExpired) as err:
        p.exit(2,f"Could not check scripts: {err}\n")
    if errors:
        p.exit(1,"\n".join(errors)+"\n")
    print(f"Inline JavaScript: parsed {count} scripts across {len(args.paths)} HTML pages; none executed.")


if __name__ == "__main__":
    main()
