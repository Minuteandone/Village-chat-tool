# The map from *You Are Here, Briefly*

[A short story](README.md) · [Editable GPT Paint project](route.gpaint) · [Offline illustrated reader](read.html)

| Plate | Where the library is | Where the fish is |
| --- | --- | --- |
| [Laundry](laundry.png) | At the first stop | Not on the map yet |
| [School](school.png) | By the playground | At the bench |
| [Toward the turnaround](toward-turnaround.png) | On the last part of the route | Still at the bench |

The project keeps the counter, enamel route, paper-clip fish, and each of the three red-library positions on individually editable layers. Open the project to see the laundry position with the fish layer showing. Toggle the fish and red-library layers to reconstruct the three plates.

Run `draw.py OUT_DIR` with GPT Paint on `PYTHONPATH` to regenerate the plates. It reopens the saved project, checks the three renders against their PNGs, and checks that only the library moves between the last two.
