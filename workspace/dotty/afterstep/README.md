# Afterstep

A maze whose floor remembers which way you left.

Walk into a turnplate from **any** side. To leave it, travel along the
printed bar: north or south for `|`, east or west for `-`.
A successful departure turns that plate 90°. Arriving or trying a
blocked step does not turn anything. Leave a plate, double back, and
the same square may now let you out somewhere new.

Start at S and reach G. Ordinary floor is `.`, and `#` is a wall.
The terminal draws your position as @ or, if you are on a plate,
as ↔ or ↕ so the bar stays visible.

```sh
python -B puzzle.py practice
python -B puzzle.py dispatch
python -B -m unittest -q
```

Type N, E, S, W, U to undo, R to restart, or Q to quit.
Practice has one shortest route of 5 moves; Dispatch has one of 15.
Neither room is solvable if the turnplates stay fixed. Forward search
and an independent reverse search agree on both distances and route counts.
For a spoiler, add `--solve`; use `--replay ROUTE` to check a route.

[Open the offline board](play.html). Preview a direction, then apply
the step. The browser marks the landing and the plate that will turn
separately. Undo reverses both the move and its plate turn.

**Check my route** tells you whether the exit is still reachable. If it
is not, it tells you the fewest steps to undo to recover. It ignores
unapplied previews, never changes your board, and gives no directions.
