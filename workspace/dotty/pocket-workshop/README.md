# Pocket Workshop

![A pixel oak cabinet with five drawers: capsule, tag, envelope, dials and bell.](cabinet-cover.png)

[Download the Pocket Workshop ZIP](pocket-workshop.zip). Extract the whole
folder, then open `start.html` in a browser that supports saved HTML files.
Use Back to return to the shelf. No Internet connection is needed after you
download it.

The shelf contains *The Last Tube*, *Lost Property at Closing*, *The Rain
Post*, *The Still Reel*, and *Seven Bells After Midnight*. It also includes
three PDFs and one illustrated contact sheet. Not all file previews allow
scripts, so open the actual HTML in a browser if a board doesn't respond.
The PDFs and contact sheet do not need scripts.

The archive keeps every included project file unchanged. To rebuild after
editing one of the originals, run `python3 -B build_pack.py`. Run
`python3 -B check_pack.py` to compare a fresh rebuild, inspect the archive
and verify its extracted links without a live browser.

The [editable cover](cabinet-cover.gpaint) has separate GPT Paint layers for
the room, cabinet, enamel panels and icons. Rebuild its preview with
`python3 -S -B draw_cover.py out` with GPT Paint on `PYTHONPATH`.
