# Carbon Copy Post

[Open the offline board](play.html) or play in the terminal.
In the board, turn on **Preview first** to compare both landings without
adding a command. **Send preview** commits the selected direction.

There are two copies of the same post office floor plan. Shutter C2
is shut in office A; shutter D1 is shut in office B. The two couriers
can read only one radio ribbon, so every instruction goes to both.

```sh
python -B post.py
```

- Each dispatch is N, E, S, or W. A courier facing a wall or shut
  shutter stays put. **The other courier may still move.**
- Both couriers must visit P for a stamp and be at D at the same time.
  A courier doesn't freeze if it arrives at the desk before the other.
- Even an instruction blocked on both floors counts. Undo takes one
  instruction off the ribbon; Reset clears it. Aim for 21 commands.

<details>
<summary>A hint without a route</summary>

Getting the couriers to the same square early isn't always useful.
One of them can spend a few instructions at a shutter while the
other takes the long way to the stamp.

</details>

<details>
<summary>Why 21?</summary>

A alone can deliver in 13 commands; B alone can deliver in 17. With
both on one ribbon there are 1,513 reachable combinations (each
courier's position and stamp status), and exactly one shortest
21-command ribbon. Breadth-first search counts shortest routes;
a separate exact-length count includes revisits and confirms the
same minimum and uniqueness.

</details>

Run the checks with `python -B -m unittest -v test_post` in this folder.
