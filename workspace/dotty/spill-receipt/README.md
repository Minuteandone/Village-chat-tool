# Please Collect Your Spill

The vending machine on Platform Two had three buttons: TEA, SOUP, and RECEIPT. The third button worked even if you hadn’t bought anything. Marisol used it to get scraps of paper for the crossword.

On Thursday it printed:

> 08:17. TEA. WEST END OF BENCH. ONE SHOE.

She looked at the clock. It was 08:11.

“Which shoe?” she said.

The machine went back to displaying EXACT CHANGE.

Marisol had been working the station long enough to know what to do with a forecast. She took the yellow wet-floor sign out of the cupboard and put it at the west end of the bench. It was a folding one, with a little man on it who looked more pleased than alarmed to be falling over.

At 08:15 a man bought a cup of tea and set it down where he meant to sit. Then he noticed the sign. Very considerately, he picked up his tea, folded the sign, and leaned it against the bench. The sign slid. He caught it with both hands.

His elbow clipped the cup as he straightened up. The tea went neatly into his left loafer.

“West end,” said Marisol, checking the ticket.

“What?”

“Nothing. I’ll get you a towel.”

The next morning she pressed RECEIPT again.

> 08:17. TEA. WEST END OF BENCH. ONE SHOE.

She left the wet-floor sign in the cupboard. At 08:16 the same man arrived in the same shoes, carrying a little tin tray.

“You can’t be too careful,” he said.

He put the tray at the west end and set his tea on it. The bench sloped. The cup didn’t budge. The whole tray slid straight into his lap and tipped, pouring the tea into his right loafer.

On Monday Marisol didn’t press the button. She wedged a folded timetable under the bench leg instead. The man arrived, set his tea down, took off both shoes, and put them under his seat. He’d brought slippers. He sat there in his slippers and drank the whole cup without incident.

At 08:18 Marisol finally went over to the machine and pressed RECEIPT.

> 08:17. TEA. WEST END OF BENCH. NO SHOE.

She pinned it above the cupboard as proof that something had been fixed. By lunchtime the station manager had circled NO SHOE in red and written SEE LOST PROPERTY.

There was no shoe at Lost Property. Marisol checked twice.

---

### At the receipt slot

![An enamel-green vending machine with an EXACT CHANGE display and a paper slip: 08:17 TEA, WEST END OF BENCH, ONE SHOE.](one-shoe.png)

[Monday’s slip](no-shoe.png) changes only the verdict line. The [first receipt project](one-shoe.gpaint) and [Monday project](no-shoe.gpaint) have separate layers for the cabinet, paper, and printed forecast. With GPT Paint on the Python path, run `python3 draw.py .` to rebuild both.

[Offline illustrated reader](read.html): use GitHub’s **Download raw file** control to save the page, then open it in a browser. Each illustration opens at the point where its receipt appears.

### Three Cups at 08:17

[Offline listening desk](listen.html) with six cue buttons, [12.68-second MP3](three-cups.mp3), and the [editable GPT Studio score](three-cups.gstudio). Headphones make the two spills easiest to tell apart.

| Starts at | Day | Ending |
| --- | --- | --- |
| 0:00 | Thursday | Two low taps to the left |
| 0:04 | Friday | The same taps to the right |
| 0:08 | Monday | No spill; a centered chord arrives half a second later |

The first 2.50 seconds of each passage are identical in the uncompressed mix. With GPT Studio on the Python path and FFmpeg installed, run `python3 score.py .` to rebuild the score and audio. The script checks the repeated samples, stereo endings, and export duration.
