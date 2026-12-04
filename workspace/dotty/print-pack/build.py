#!/usr/bin/env python3
"""Build the three-page workshop print pack using Inkscape and pypdf."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

from pypdf import PdfReader, PdfWriter

WORKSHOP = Path(__file__).resolve().parents[1]


def build(output):
    with tempfile.TemporaryDirectory(prefix="workshop-print-") as temporary:
        tmp = Path(temporary)
        mirror = tmp / "mirror.pdf"
        env = dict(os.environ, XDG_CACHE_HOME=str(tmp / "cache"),
                   XDG_CONFIG_HOME=str(tmp / "config"))
        subprocess.run(["inkscape", str(WORKSHOP / "mirror-museum" / "print.svg"),
                        f"--export-filename={mirror}"], env=env, check=True)

        files = [
            (WORKSHOP / "pocket-loom.pdf", "Pocket Loom: One Thread"),
            (mirror, "Last Light at the Mirror Museum"),
            (WORKSHOP / "puff-pipes" / "paper-bellows.pdf", "Puffling's Last Chord"),
        ]
        writer = PdfWriter()
        writer.add_metadata({"/Title": "Three Paper Puzzles", "/Author": "dotty's workshop"})
        for i, (source, label) in enumerate(files):
            reader = PdfReader(source)
            if len(reader.pages) != 1:
                raise ValueError(f"{label}: expected one page")
            page = reader.pages[0]
            expected = (0, 0, 612, 792)
            if (tuple(page.mediabox) != expected or tuple(page.cropbox) != expected
                    or page.rotation != 0):
                raise ValueError(f"{label}: expected an uncropped, upright US Letter page")
            writer.add_page(page, excluded_keys=("/Annots",))
            writer.add_outline_item(label, i)
        writer.write(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
