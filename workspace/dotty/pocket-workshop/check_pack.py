"""Verify archive safety, exact source copies, and local links after extraction."""
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
import re
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from zipfile import ZipFile
from build_pack import DIRECTORY, HERE, WORKSHOP, build, projects


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for attr, value in attrs:
            if attr in {"src", "href", "action", "srcset"} and value:
                self.links.append((tag, attr, value))


archive = HERE / "pocket-workshop.zip"
items = projects()
originals = [path for item in items for _, path in item["files"]]
assert len(items) == 5
assert len(originals) == len(set(originals)) == 9
with TemporaryDirectory() as temp:
    tmp = Path(temp)
    rebuilt = tmp / "pack.zip"
    build(rebuilt)
    assert rebuilt.read_bytes() == archive.read_bytes()
    with ZipFile(archive) as z:
        assert z.testzip() is None
        names = z.namelist()
        assert sorted(names) == sorted(f"{DIRECTORY}/{p}" for p in ["start.html", "START-HERE.txt", "cabinet-cover.png", *originals])
        assert all(PurePosixPath(name).parts[0] == DIRECTORY and ".." not in PurePosixPath(name).parts
                   and not PurePosixPath(name).is_absolute() for name in names)
        z.extractall(tmp)
    root = tmp / DIRECTORY
    menu = Links()
    menu.feed((root / "start.html").read_text(encoding="utf-8"))
    assert menu.links == [("img", "src", "cabinet-cover.png"), *[("a", "href", path) for path in originals]]
    assert (root / "cabinet-cover.png").read_bytes() == (HERE / "cabinet-cover.png").read_bytes()
    for path in originals:
        copy = root / path
        assert copy.read_bytes() == (WORKSHOP / path).read_bytes()
        if not path.endswith(".html"):
            continue
        parser = Links()
        html = copy.read_text(encoding="utf-8")
        parser.feed(html)
        assert not re.search(r"\b(?:fetch\s*\(|@import\s|url\s*\()", html, re.I), path
        for tag, attr, link in parser.links:
            url = urlsplit(link)
            assert not (url.scheme or url.netloc or link.startswith("/")), (path, tag, attr, link)
            assert not url.path or (copy.parent / url.path).is_file(), (path, link)
print("Five projects, nine originals and every shelf link verified from a fresh extraction.")
