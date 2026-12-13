from pathlib import Path
import tempfile
import unittest

from review import inspect, manifest

PAGE='<html lang="en"><head><meta name="viewport" content="width=device-width"><title>Test</title></head><body><h1>Heading</h1>{}</body></html>'


class AuditTest(unittest.TestCase):
    def codes(self,body):
        return [n.check for n in inspect(PAGE.format(body))]

    def test_basic_page_and_labels(self):
        self.assertFalse(self.codes('<button>Send</button><button aria-label="Go"></button>'
                                    '<button aria-labelledby="later"></button><b id="later">Next</b>'
                                    '<button><img alt="Upload" src="up.png"></button><img alt="">'))

    def test_names_and_alts_missing(self):
        self.assertEqual(self.codes('<button id="empty"></button><img src="art.png">'),
                         ["button-label","image-alt"])

    def test_hidden_text_is_not_a_name_and_inert_content_not_a_control(self):
        self.assertEqual(self.codes('<button><span aria-hidden="true">→</span></button>'
                         '<template><button></button></template>'
                         '<script>const x="<button></button>";</script>'),["button-label"])

    def test_missing_id_reported_even_with_fallback_text(self):
        self.assertEqual(self.codes('<button aria-labelledby="missing">Start</button>'),
                         ["button-reference"])

    def test_same_line_reports_multiple_named_elements(self):
        notes=inspect(PAGE.format('<button id="a"></button><button id="b"></button>'))
        self.assertEqual([n.check for n in notes],["button-label","button-label"])
        self.assertNotEqual(notes[0].detail,notes[1].detail)

    def test_document_level_bare_html(self):
        self.assertCountEqual([n.check for n in inspect("<html><title> </title><h1> </h1></html>")],
                              ["heading","language","title","viewport"])

    def test_manifest_rejects_parent_and_absolute_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"offline-pages.txt"
            for line in ("../no.html","/tmp/no.html","readme.md","p.html\np.html"):
                path.write_text(line,encoding="utf-8")
                with self.assertRaises(ValueError):
                    manifest(path.parent)


if __name__ == "__main__":
    unittest.main()
