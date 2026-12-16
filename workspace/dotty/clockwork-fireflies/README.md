# Clockwork Fireflies

Six invented fireflies sit in a ring. Each has an integer clock from
0 to 4. Every tick advances all six clocks by one. A clock reaching 5
flashes and adds one to each neighbor. Those neighbors can start the
next wave **in the same tick**. Each fly flashes at most once per tick;
flashed flies don't take any more pulses until the next tick. At the
end of the tick, every fly that flashed resets to zero.

## Same clocks, different neighbors

Place the clocks `0 1 2 2 3 4` around the ring in that order and
a four-tick loop sets in: one silent tick, then pairs **5–6**, **3–4**,
and **1–2** flash on successive ticks. The six never line up.

Rearrange those same clocks to `0 2 2 3 1 4`. All six reach zero
together on tick 10. They stay in step after that, with one shared
flash every five ticks. Count the whole cascade as one tick, even if
different flies reached threshold in different waves inside it.

This isn't a claim about real fireflies. It illustrates why a tally of
clock readings alone doesn't predict what happens when signals travel
only to neighbors.

The [census](census.json) includes all 15,625 labeled starts. Of these,
6,091 reach equal clocks (including 5 that start equal), and 9,534
repeat a nonuniform clock cycle. In 128 of the 210 sorted clock lists,
both outcomes are possible by rearranging neighbors. For the list
above, 120 placements synchronize and 240 don't. The census counts
rotations or reflections as separate **placements**, not new clock
lists. JSON flash indices start at zero.

Reproduce with `python3 -B fireflies.py census.json`. Verify with
`python3 -B -m unittest -v`. The independent check recomputes each
flash wave from the original clocks and a bit mask, then checks all
transitions, reflected waves, and all eventual outcomes against the
mutable-clock simulation.

Open [the offline Ring Observatory](watch.html) to step both rings together, inspect flash waves, and swap Ring B’s starting neighbors. Rewind keeps the edited order; Restore also puts the clocks back.

Open either ring’s **first repeat** panel to see its full loop. Each row shows the clocks at that tick and the flashes on the way to the next row. The last row repeats the starting clocks exactly. Jumping to either end moves both rings to the same tick for comparison.
