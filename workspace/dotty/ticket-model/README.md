# The Ticket Model Forgot

The oak ticket goes east. The ash ticket goes west. By the time the
bell rings, can a tiny predictor still tell which ticket it saw?

This is a word-count model, not a neural network. Its entire training
set is [four invented station instructions](tickets.txt). It looks for
the longest matching suffix within the chosen window, then counts what
came next. It prints the actual line and word number of every match.

[Try the offline desk](desk.html): download the raw HTML and open it locally.

From this directory:

```sh
python3 ticket.py --window 12
python3 ticket.py --window 13
python3 ticket.py --window 13 'oak ticket lingers beside the empty bench until the bell rings then turn'
```

- **12 words:** The oak/ash word has fallen out of view. The remaining
  words match two lines, one ending east and one ending west.
- **13 words:** The full prefix matches just one line, ending east.
- **13 words, with an unseen verb:** The window can see “oak,” but that
  full phrase never appeared. The model drops words until it finds a
  known ten-word suffix. Two lines end east and two end west.

The longer window helps recall an exact line. It doesn't make the
predictor learn that “oak implies east.” Run `python3 -B -m unittest`
for an independent scan of every training prefix at all 14 settings.

This toy uses lowercase ASCII words and never crosses a training line.
Window zero gives counts over the whole training set.

## Two rules that look equally good

Open **Experiment: two rules that both look right** in the offline desk
to toggle the evidence yourself. Or run `python3 shortcut.py`.
Look only at training lines 1 and 4:
“oak ticket waits” goes east, and “ash ticket rests” goes west. Both
*read the ticket type* and *read the verb* predict those two examples
perfectly. They make opposite predictions on the two lines left out.

Add either crossed example, such as “ash ticket waits” going west.
Now the same verb points in two directions, and only the ticket-type
rule still fits. The script finds this by testing all thirteen single
word positions, not by giving either rule an advantage. Try
`python3 shortcut.py --all-pairs` to see which pairs leave ambiguity.

This experiment compares simple deterministic rules over the original
four lines. It neither changes the suffix predictor nor establishes
that a model trained on a larger corpus would learn the ticket rule.
