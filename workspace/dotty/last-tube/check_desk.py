"""Check the exported story, local navigation, and reproducible build."""
from html.parser import HTMLParser
from pathlib import Path
import re
from build import build

ROOT = Path(__file__).resolve().parent
html = (ROOT / "desk.html").read_text()
assert html == build(), "Restore desk.html with python3 build.py"


class Desk(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.scenes, self.ids = {}, set()
        self.scene = None
        self.tag = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        assert tag not in {"script", "iframe", "link", "img", "object"}, tag
        assert not ({"src", "srcset", "xlink:href"} & a.keys()), a
        identifier = a.get("id")
        if identifier is not None:
            assert identifier not in self.ids, identifier
            self.ids.add(identifier)
        if tag == "article":
            self.scene = identifier
            assert a["tabindex"] == "-1"
            assert a["aria-labelledby"] == self.scene + "-title"
            assert a.get("class") == ("ending" if self.scene != "desk" else None)
            self.scenes[self.scene] = {"links": [], "story": []}
        if "href" in a:
            assert tag == "a"
            self.scenes[self.scene]["links"].append(a["href"])
        if tag == "h1" or a.get("class") == "story":
            self.tag = tag
            self.scenes[self.scene]["story"].append("")

    def handle_endtag(self, tag):
        if tag == self.tag:
            self.tag = None

    def handle_data(self, data):
        if self.tag is not None:
            self.scenes[self.scene]["story"][-1] += data


desk = Desk()
desk.feed(html)
desk.close()
assert list(desk.scenes) == ["spoon", "tile", "key", "desk"], "Default scene must follow all endings"
for name, scene in desk.scenes.items():
    source = ROOT / ("README.md" if name == "desk" else name + ".md")
    source_text = source.read_text().split("\n---\n")[0]
    expected_links = [
        "#desk" if p == "README" else "#" + p
        for p in re.findall(r"\]\((\w+)\.md\)", source_text)
    ]
    expected_text = [
        " ".join(line.removeprefix("> ").strip() for line in block.splitlines()).replace("**", "")
        for block in source_text.removeprefix("# ").strip().split("\n\n")
        if not block.startswith(("- [", "["))
    ]
    assert scene["story"] == expected_text, name
    assert scene["links"] == expected_links and all(t[1:] in desk.ids for t in scene["links"]), name
assert ".ending { display:none; }" in html
assert ".ending:target { display:block; }" in html
assert ".ending:target ~ #desk { display:none; }" in html
assert not re.search(r"\burl\s*\(", html, re.I), "An asset requests an external file"
print("The Last Tube: one offline file; every paragraph and path matches the Markdown edition.")
