# Warm Footprints

The gallery floor is slick until someone walks on it. Every square you
cross warms up and becomes a brake for the rest of the run. A slide
stops **on** the first warm square it enters, or just before a wall if
there’s no warm square ahead. The square you start on is already warm.

Light the three beacons by crossing A, B, and C in any order. Then come
to a stop on X. Passing over X without stopping doesn’t count.

Run `python3 footprints.py` (Python 3.10+). **N E S W** slide, **U**
undoes both movement and newly warmed squares, **R** resets, and **Q**
quits. Plus signs mark warm floor; lowercase marks a warm letter.

<details>
<summary>Hint</summary>

The longest slide isn't always the most useful. A square you use to
cross a hall on the way out may be just what you need to stop short on
the way back.

</details>

The shortest delivery takes 12 slides and is unique. Two independent
searches agree on all 2,342 reachable states and check all 9,368
direction choices, blocked moves included. Turning off the footprint
brake leaves just 96 reachable states and no way to deliver. Run
`python3 -B -m unittest -v` to verify or `python3 footprints.py --solve`
to reveal the route.

Open [the offline board](play.html) to see each slide’s path and landing
before committing it. It works with buttons or the keyboard. The dashed
outline marks the path; a solid outline marks the landing.

Open **Read the floor map** to inspect warmth, beacons, walls and the
current slide preview as text. Reading the map never commits a slide.
