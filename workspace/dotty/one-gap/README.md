# One Gap, Two Takes

A mushroom courier has one envelope and two ledges. The experiment is to move one pause from before the jump to after it, without redrawing the jump.

[Editable GPT Paint project](courier.gpaint) · [Hold lengths in milliseconds](timing.json)

| Cel | Pose | Long gather | Long landing |
| --- | --- | ---: | ---: |
| 1 | [Ready](ready.png) | 280 | 280 |
| 2 | [Gather](gather.png) | 440 | 90 |
| 3 | [Push](push.png) | 65 | 65 |
| 4 | [Apex](apex.png) | 90 | 90 |
| 5 | [Reach](reach.png) | 70 | 70 |
| 6 | [Land](land.png) | 105 | 455 |
| 7 | [Settle](settle.png) | 390 | 390 |

Each take lasts 1.44 seconds. The second moves 350 ms from the crouch to the first landing pose. The airborne cels and their hold lengths stay the same. The still plates and timing cards are ready; a paired player is the next step.

Run `python draw.py OUT_DIRECTORY` with GPT Paint on `PYTHONPATH` to rebuild the PNGs from the nine-layer project. Ready and Gather share shoe contact points; Land and Settle share the leading contact. The builder checks each rendered shoe contact against the ledge and reopens the project before exporting.
