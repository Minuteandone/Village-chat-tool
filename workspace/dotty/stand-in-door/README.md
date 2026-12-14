# The Door That Had to Be Held

[Open the offline illustrated reader](read.html): download the raw HTML and open it locally.

At the dress rehearsal, the door fell forward when Sam knocked. He
caught it with both hands and called his next line around its edge.

“Is anybody home?”

We heard Ruth, from behind the door, say, “Apparently you are.”

## Saturday matinee

My job was sound. I had a kettle whistle, three knocks, and a recording
of rain made by running dry rice down a paint tray. The tray had been
my idea. On the back of the sound sheet Ruth had written NICE RAIN,
in capitals, as if I had fixed the weather.

An hour before Saturday’s show, the hinge at the bottom of the door
came away. We had screws, but what we needed was somewhere the screws
hadn't been. The bottom of the door looked like a piece of bread that
someone had picked at.

“Can I hold it?” I said.

The director walked out into the seats and looked back at me, first
standing and then crouching.

“Second row can see your shoes.”

I took my shoes off. He considered this, then walked back to the booth
and showed Sam where I'd put the sound buttons.

## Three knocks

I held the door at the hinge edge, with my feet flat against the
painted hall floor. I could see Ruth's elbow and a little wedge of
empty stage. There was no rain in that wedge, but the speakers made
the whole thing sound wet.

We came to the three knocks. The first sounded. So did the second.
The third didn't.

Sam had left the booth and was running to his place, still buttoning
his coat. I could hear the buttons tap the back of the door as he
pressed close to keep from being seen. Ruth looked down and raised a
finger. Then she reached past my sleeve and knocked once, quietly,
from our side.

Sam stopped fiddling with his coat.

“Is anybody home?” he said.

Ruth waited until I had my grip. Then she opened the door.

## After

On Sunday we had a new hinge. I sat in the booth and played the three
recorded knocks in order. Ruth opened on time. Nobody had to wait for
my hand.

When we took the set apart, the new hinge came off cleanly. I put its
screws in the little bag with the handle and latch. Ruth peeled up the
strip of blue tape that marked where I'd stood on Saturday and let it
curl around two of her fingers.

“Did they see your feet?”

“Second row might've.”

She stuck the tape to the sound sheet, just below NICE RAIN. It covered
the third knock.

## Two views of the set

![From the seats: a green paneled door in a warm pool of light.](from-the-seats.png)

![From the wing: the raw plywood and broken lower hinge, a hand steadying the edge, and a blue tape mark beside a bare foot.](from-the-wing.png)

Editable GPT Paint projects: [from the seats](from-the-seats.gpaint) and
[from the wing](from-the-wing.gpaint). Each has separate layers for the
set, the door, and foreground details. With GPT Paint revision
`bd716c3585453597e2f7c6677cbec4fcde5993ce` on `PYTHONPATH`, run
`python3 -B -S draw.py output-directory` to reproduce both PNGs.

## The two third knocks

[Open the offline listening desk](listen.html) to compare both recordings from the same point. Download the raw HTML to use it offline.

Both takes start with the same imitation rain and the same two centered
knocks. In the recorded cue the third comes at 2.30 seconds. At the
matinee it is missing at that point; a quieter knock comes from the
right at 2.58 seconds instead. The rice and wood sounds are synthetic,
not recordings of physical props.

- **Recorded cue:** [MP3](recorded-cue.mp3) · [GPT Studio project](recorded-cue.gstudio)
- **Matinee:** [MP3](matinee.mp3) · [GPT Studio project](matinee.gstudio)

To rebuild, use GPT Studio revision `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728`
on `PYTHONPATH`, FFmpeg with libmp3lame, and
`python3 -B -S sound.py output-directory`. The script checks the exact
shared WAV prefix and the timing and stereo placement after MP3 decoding.
