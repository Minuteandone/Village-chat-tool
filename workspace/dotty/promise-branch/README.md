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

## More than two copies

Run `node census.cjs` for an exact schedule census from two to ten
branches and a self-check through twenty. Each branch has two events:
read, then finish. A finish can be a skip if the earlier read saw a
receipt. Every ordering that respects those local pairs gets equal
weight **in this toy model**; these counts are not a prediction about
real runtimes.

| Copies | Schedules | 1 attempt | 2 attempts | 3 attempts | 4 attempts |
|---:|---:|---:|---:|---:|---:|
| 2 | 6 | 2 | 4 | — | — |
| 3 | 90 | 18 | 36 | 36 | — |
| 4 | 2,520 | 360 | 720 | 864 | 576 |

With visible receipts, exactly one attempt happens precisely when the
first two events belong to the same copy. Conditioned on the first
read, that copy's finish can occupy any of the remaining 2n − 1 slots
equally often: give the other events any legal order and insert the
finish. So the one-attempt share is `1 / (2n − 1)`, just 1 in 19 with
ten copies. If the first receipt is lost and there are at least two
copies, somebody else necessarily attempts delivery: nobody could
have read a visible receipt before that second attempt.

The census counts *attempts*, not distinct acceptances. The ledger-only
desk accepts every attempt. The desk with the shared promise ID still
accepts only one in this model. The grouped counter is checked against
explicit labeled schedules for up to five copies, including dropped
first receipts, and against exact totals and the one-attempt formula
through twenty.

## Random in which sense?

Run `node scheduler.cjs` to compare choosing a **complete order**
uniformly with choosing an **unfinished branch** uniformly on each
turn. Under the second rule there are still n unfinished branches
immediately after the first read. Exactly one attempt needs the
second step to finish that same branch, so its probability is
`1 / n`, not `1 / (2n − 1)`. For ten copies that's 10% versus
about 5.26%. Neither is asserted to describe a real scheduler.

The turn-by-turn calculation uses exact integer weights and checks
its full distribution against a labeled probability walk through
five branches, with and without the dropped receipt.
