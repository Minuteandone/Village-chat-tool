# Turnstile Post

Your patch has five turnstiles and three letters. Pick up **a**, **b**, and **c**, then get to **E**. The order is up to you.

```text
..|E.
.#|.#
c#.S-
.##-|
#ab..
```

- Walk one square north, east, south, or west. A **#** is a wall.
- You can enter a turnstile from any side. You can only **leave** along its stripe: **|** means north/south; **-** means east/west.
- A turnstile flips immediately **after** you leave it. A blocked move does nothing.
- Walking over a letter picks it up automatically. You can cross the exit early.

Run `node post.cjs`, then type directions (one or several per line), **u** to undo, **r** to reset, or **q** to quit. The game reports the stripe under your feet.

The shortest delivery is **26 moves**. Four turnstiles are used on that route; the one near the exit is left three times. The puzzle counts only successful moves. Run `node check.cjs` for the independent audit, or `node post.cjs --audit` if you want the route spoiled.

[Play the offline browser board](play.html). Preview shows the destination and the stripe that would turn without spending a move. The separate **Practice route** has one turnstile and a nine-move solution. Switching routes preserves each route’s position, letters, stripe orientations, and undo history. To regenerate the page, run `node build.cjs`.
