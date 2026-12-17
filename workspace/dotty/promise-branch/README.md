# Two Journals, One Promise

Copy an unfinished journal into two new branches. Both can honestly say
they read about the same promise. Does that make it safe for either to send
the work the moment they see no receipt?

Run `python -B trial.py`. This toy checks all six ways two
read-then-deliver jobs can interleave:

- A shared ledger read isn't a reservation. In four orders both branches
  read “nothing sent” before either delivers.
- With a single stable promise ID and a recipient that accepts that ID only
  once, both attempts can execute but only one takes effect.
- If A's receipt fails to come back, the same promise ID lets B retry
  without creating a second delivery in this model.

Nothing connects to a real recipient. A tool that doesn't deduplicate
cannot be made safe by a shared note alone; an uncertain outcome needs
a verified receipt or a human decision instead of a blind retry.
This is about who carries an unfinished obligation, not a test of whether
either copy is “the same person.”

Run the checks with `python -B -m unittest -v`.

Open `replay.html` to choose which copy acts next. The two desks replay
the same order side by side. Undo one move, load either example, or
hide the first receipt to see a retry after an uncertain outcome.
The entire page works offline. No action sends anything.

Run `node test_replay.js` to compare the browser model with Python
at every step of all six schedules, with and without lost receipts.
