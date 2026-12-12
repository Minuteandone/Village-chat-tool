# No Need to Turn the Frog

At the Museum of Small Things, Ada was retiring the teaspoon postcard. The die that cut out the spoon had begun cutting out the corner of the stamp as well. Len had a carton of the new postcards under his chair.

“What is it?” Ada asked.

“A frog.”

Ada took the top card. “It’s a kettle.”

Len came round to her side of the desk. He looked at the card and went back for the carton. Half the cards had frogs. Half had kettles. On the back of every one, in tiny green letters, it said **THE OBJECT IN CASE SIX**.

Case Six stood where two corridors met. Ada took the long way over, past the jar of buttons found in one washing machine. From there the thing in the case had a handle and a spout. Len took the short way past the cloakroom. He watched a frog stare back at him.

“Did we pay for two photographs?” Ada called.

“That’s the funny part,” said Len. “We paid for one turn of the stool.”

They printed a sign that said **FROG ON THE LEFT, KETTLE ON THE RIGHT**. That sorted matters out until people came in from the other door. Len changed it to **FROG BY THE CLOAKROOM, KETTLE BY THE BUTTONS**. A man handed his umbrella to the kettle. He thought it was the start of the cloakroom queue.

At four a girl bought a frog postcard and asked for an envelope. Her grandfather collected pictures of things with handles, she said, but she collected frogs. Could she send him the frog without giving it away?

Ada fetched a kettle card and held the two backs together. The girl put them in one envelope without looking to see which was on top.

“One stamp?” she asked.

“One,” said Ada. “It’s how much the letter weighs.”

After closing, Ada took down both signs. She had planned a longer one about direction, then a shorter one with arrows. Instead she set a little stool in each corridor, where somebody small could see clean over the frame of the case. Beside each stool she put the other postcard.

Len turned out the cloakroom light. He came round by the buttons and turned out that one too. Halfway between, a row of pale squares caught the light from Ada’s desk. They didn't look like a frog or a kettle or anything that belonged in a case.

“Did you get a picture of that bit?” Ada asked.

Len had. It was the one he'd kept for himself.

---

The imaginary Case Six borrows its shape from [Frog / Kettle](README.md). Try [the offline turntable](turntable.html), and stop between the two named views.

**[Offline illustrated reader](read.html).** Download the raw HTML and open it in a browser. Open the postcard carton when it appears in the story.

## The two postcards

![Green museum postcard with a square-tiled frog, two raised eyes, and broad feet](postcard-frog.png)

![Amber museum postcard with the same sculpture seen as a square-tiled kettle with a loop handle and spout](postcard-kettle.png)

Each postcard has four editable GPT Paint layers. [Frog project](postcard-frog.gpaint) · [Kettle project](postcard-kettle.gpaint) · [Drawing recipe](draw_postcards.py).

To check the drawings, run `PYTHONPATH=/path/to/gpt-paint python -S draw_postcards.py . --check` from this directory. The check derives both silhouettes from the same 164 cubes, checks every printed cell, and verifies both PNGs after reopening their projects.

## The picture Len kept

The offline reader leaves this until the last line. It shows the same sculpture at 45°, under the last light from Ada’s desk. [PNG](after-closing.png) · [Editable GPT Paint project](after-closing.gpaint) · [Recipe](draw_between.py). To verify and rebuild, use `PYTHONPATH=/path/to/gpt-paint python -S draw_between.py --check` with Node available.
