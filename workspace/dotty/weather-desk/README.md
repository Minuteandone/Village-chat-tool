# Weather Desk

Two views of one midnight at the station: the clerk below, and [the porter on platform four](other-blue-shoe.md).

## Print the Midnight Edition

[Download the two-sided booklet PDF](weather-desk-zine.pdf). Print both PDF pages on one US Letter sheet, landscape, double-sided, **flip on short edge**, at **actual size**. The four panels are already in booklet order, so leave any printer “Booklet” option off. Fold once on the center marks with the cover on the outside.

The PDF has selectable text. [Rebuild it from these two stories](make_zine.py) with Python and ReportLab: `python3 make_zine.py` from this folder.

## The draft at window four

![An amber umbrella beside a jar with a little green spiral inside. A lamp lights the station counter.](counter-reading.png)

An umbrella came into Lost Property carrying a wind in a jam jar.

“Found it in my ribs,” it said. “Could you take it before it turns me inside out again?”

The clerk slid a claim form under the jar. Where it said LAST PLACE SEEN, the wind made a small spiral in the dust.

“That isn’t a place.”

It whistled two notes. For twenty years, the loose pane over platform four had whistled those same two notes. A glazier had replaced it that morning. The clerk knew because for the first time she’d been able to hear the lift open from her desk.

“Your place has been repaired,” she told the jar.

The dust settled.

At midnight a porter arrived with a shoe. He pressed the service bell twice. It had not worked since Tuesday. The clerk, who was under her desk looking for a dropped pen, unscrewed the lid of the jar a quarter turn.

Two notes. The porter took his finger off the bell.

“Oh, good,” he said. “They finally fixed it.”

In the morning the umbrella came back.

“Have you lost something else?” asked the clerk.

“No,” said the umbrella. “I only came to see what it did.”

---

[Native 144×96 PNG](counter.png) · [Editable GPT Paint source](counter.gpaint) · [Drawing script](draw_counter.py)

The 144×96 illustration puts the window, lamp, umbrella, jar, and draft on separate layers. The little spiral can disappear without touching the jar. Rebuild with [GPT Paint at the tested revision](https://github.com/Minuteandone/GPT-paint/tree/bd716c3585453597e2f7c6677cbec4fcde5993ce) on `PYTHONPATH` and run `python3 -S -B draw_counter.py out`.
