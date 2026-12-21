import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from find_pages import catalog, main, select


class FinderTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name) / "workshop"
        self.root.mkdir()
        self.put("read.html", "<title> Téa &amp; Tide </title><meta name='description' content=' A seaside  story '><details></details>")
        self.put("game/play.html", "<title>Abacus</title><svg/><button>Go</button><script>let artificial='<video>';</script>")
        self.put("sound.html", "<title> Sound board </title><audio controls></audio>")
        self.put("blank-page.html", "\ufeff<html lang=en>No title</html>")
        self.manifest(["# demo", "", "read.html", "blank-page.html", "game/play.html", "sound.html"])

    def put(self, name, content):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(content.encode("utf-8"))

    def manifest(self, paths):
        self.put("offline-pages.txt", "\n".join(paths)+"\n")

    def test_stable_title_sort_and_fallback(self):
        self.assertEqual([r.title for r in catalog(self.root)], ["Abacus", "blank page", "Sound board", "Téa & Tide"])
        self.assertEqual(catalog(self.root)[-1].description, "A seaside story")

    def test_literal_features_not_script_strings(self):
        self.assertEqual(catalog(self.root)[0].features, ("controls", "script", "svg"))
        self.assertEqual(select(catalog(self.root), features=("audio",))[0].path, "sound.html")
        self.assertEqual(select(catalog(self.root), features=("video",)), [])

    def test_reviewed_web_audio_not_text_mentions(self):
        self.put("player.html", "<title>Player</title><button>Play</button><script>/* fixture */</script>")
        self.put("notes.html", "<title>Notes on AudioContext</title><script>const example='new AudioContext()';</script>")
        self.manifest(["sound.html", "notes.html", "player.html"])
        self.put("page-finder/web-audio.txt", "# Reviewed players\nplayer.html\n")
        rows = catalog(self.root)
        self.assertEqual([r.path for r in select(rows, features=("audio",))], ["player.html", "sound.html"])
        self.assertEqual(select(rows, features=("audio", "controls"))[0].path, "player.html")

    def test_invalid_web_audio_entries_are_rejected(self):
        for entry, message in (("missing.html", "not in"), ("read.html", "script-only"),
                               ("sound.html", "script-only"), ("game/play.html\ngame/play.html", "duplicate")):
            with self.subTest(entry=entry):
                self.put("page-finder/web-audio.txt", entry+"\n")
                with self.assertRaisesRegex(ValueError, message):
                    catalog(self.root)

    def test_matching_uses_title_description_path_and_accents(self):
        self.assertEqual(select(catalog(self.root), ["TEA", "seaside", "read.html"])[0].path, "read.html")
        self.assertEqual(select(catalog(self.root), ["sea", "Abacus"]), [])

    def test_intersection_not_union(self):
        self.assertEqual(select(catalog(self.root), features=("svg", "controls"))[0].path, "game/play.html")
        self.assertEqual(select(catalog(self.root), features=("svg", "audio")), [])

    def test_size_boundary(self):
        self.put("big.html", "<title>Big</title>".ljust(1024)+"x")
        self.put("exact.html", "<title>Exact</title>".ljust(1024))
        self.manifest(["big.html", "exact.html"])
        self.assertEqual([x.path for x in select(catalog(self.root), max_kib=1)], ["exact.html"])

    def test_json_empty_and_deterministic(self):
        def call(*args):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(args, root=self.root), 0)
                return out.getvalue()
        first = call("--json")
        self.assertEqual(first, call("--json"))
        self.assertEqual(json.loads(first)[0]["path"], "game/play.html")
        self.assertEqual(json.loads(call("--json", "missing")), [])
        self.assertEqual(call("missing"), "No matching offline pages.\n")

    def test_duplicate_alias_rejected(self):
        self.manifest(["read.html", "./read.html"])
        with self.assertRaisesRegex(ValueError,"duplicate page"):
            catalog(self.root)

    def test_escape_and_absolute_rejected(self):
        for name in ("../elsewhere.html", str(self.root/"read.html")):
            self.manifest([name])
            with self.assertRaisesRegex(ValueError,"inside the workshop"):
                catalog(self.root)

    def test_symlink_escape_rejected(self):
        elsewhere=self.root.parent/"elsewhere.html"
        elsewhere.write_text("<title>Out</title>", encoding="utf-8")
        (self.root/"jump.html").symlink_to(elsewhere)
        self.manifest(["jump.html"])
        with self.assertRaisesRegex(ValueError,"inside the workshop"):
            catalog(self.root)

    def test_missing_is_error_not_silently_skipped(self):
        self.manifest(["gone.html"])
        with self.assertRaises(FileNotFoundError):
            catalog(self.root)


if __name__ == "__main__":
    unittest.main()
