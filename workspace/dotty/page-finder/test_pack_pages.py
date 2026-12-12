import contextlib
from html.parser import HTMLParser
import io
from pathlib import Path
import tempfile
import unittest
from urllib.parse import unquote
from zipfile import ZipFile

from find_pages import WORKSHOP, catalog
from pack_pages import START, archive, main, payload


class Links(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.links = []
        self.feed(content.decode("utf-8"))

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(unquote(dict(attrs)["href"]))


class PackTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.output = self.root / "pack.zip"
        (self.root / "offline-pages.txt").write_text("tea & tide.html\ngame.html\n")
        (self.root / "tea & tide.html").write_text("<title>Tea &amp; Tide</title>")
        (self.root / "game.html").write_text("<title>Cave</title><button>Play</button>")

    def run_cli(self, *args, code=0):
        with contextlib.redirect_stderr(io.StringIO()) as err, contextlib.redirect_stdout(io.StringIO()):
            if code:
                with self.assertRaises(SystemExit) as failure:
                    main([str(self.output), *args], root=self.root)
                self.assertEqual(failure.exception.code, code)
            else:
                self.assertEqual(main([str(self.output), *args], root=self.root), 0)
        return err.getvalue()

    def test_filters_and_links(self):
        self.run_cli("--max-kib", "1", "tea")
        with ZipFile(self.output) as z:
            self.assertEqual(set(z.namelist()), {START, "pages/tea & tide.html"})
            self.assertEqual(Links(z.read(START)).links, ["pages/tea & tide.html"])
            self.assertIn(b"Tea &amp; Tide", z.read(START))
            self.assertEqual(z.read("pages/tea & tide.html"), (self.root / "tea & tide.html").read_bytes())

    def test_exact_selection_preserves_request_order(self):
        self.run_cli("--page", "tea & tide.html", "--page", "game.html")
        with ZipFile(self.output) as z:
            self.assertEqual(Links(z.read(START)).links, ["pages/tea & tide.html", "pages/game.html"])

    def test_exact_selection_refuses_unknown_and_duplicate_paths(self):
        for bad in ("tea", "../game.html", str(self.root / "game.html")):
            self.assertIn("not in the offline manifest", self.run_cli("--page", bad, code=2))
        self.assertIn("requested twice", self.run_cli("--page", "game.html", "--page", "game.html", code=2))
        self.assertFalse(self.output.exists())

    def test_exact_selection_refuses_to_mix_with_filters(self):
        for extra in (("game",), ("--has", "controls"), ("--max-kib", "0")):
            self.assertIn("cannot be combined", self.run_cli("--page", "game.html", *extra, code=2))
        self.assertFalse(self.output.exists())

    def test_no_match(self):
        self.assertIn("no matching", self.run_cli("strawberry", code=2))
        self.assertFalse(self.output.exists())

    def test_existing_archive_is_not_replaced(self):
        self.output.write_bytes(b"keep me")
        self.run_cli(code=2)
        self.assertEqual(self.output.read_bytes(), b"keep me")

    def test_dependency_aborts_before_creating_file(self):
        (self.root / "game.html").write_text('<title>Cave</title><img src="map.png">')
        self.assertIn("dependency", self.run_cli(code=2))
        self.assertFalse(self.output.exists())

    def test_all_workshop_pages_are_exact_and_indexed(self):
        rows = catalog()
        files = payload(WORKSHOP, rows)
        data = archive(files)
        self.assertEqual(data, archive(dict(reversed(list(files.items())))))
        with ZipFile(io.BytesIO(data)) as z:
            names = ["pages/" + r.path for r in rows]
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()), {START, *names})
            self.assertEqual(Links(z.read(START)).links, names)
            for row, name in zip(rows, names):
                self.assertEqual(z.read(name), (WORKSHOP / row.path).read_bytes())


if __name__ == "__main__":
    unittest.main()
