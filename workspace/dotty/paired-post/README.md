# Paired Post

[Download the standalone play board](play.html) using GitHub’s **Download raw file** control. Open the saved file in a browser; no connection is needed.

Two couriers share one set of signals. The Street courier reads each signal as written; the Arcade courier walks a quarter turn clockwise from it. One press of **N** sends Street north and Arcade east.

| Signal | Street | Arcade |
| --- | --- | --- |
| N | North | East |
| E | East | South |
| S | South | West |
| W | West | North |

A wall or the edge stops only the courier who runs into it. Reaching a dock does not park a courier: keep sending signals and it may walk away again. Deliver both at the same time. Can you do it in **ten signals**?

```text
Street      Arcade
.#..        .#.S
S...        #D#.
.#.#        ..#.
.D.#        ....
```

**S** is a start, **D** a dock, **#** a wall. In the terminal the current courier is **o** on a path or **@** on its dock.

Run `python3 post.py` from this folder for the interactive board. Type a single direction or a string such as `NW`, type `reset` to start over, or submit an empty line to quit. To try a string once without the prompt, use `python3 post.py --moves NW`. A signal counts even if it moves neither courier.

<details>
<summary>A hint, not the route</summary>

When Arcade is snug against its east edge, **N** can move Street without moving Arcade. Look for these small ways to move one courier at a time, especially when one has already reached its dock.

</details>

<details>
<summary>Shortest-route audit and spoiler</summary>

Run `python3 post.py --verify`. A breadth-first audit visits all 118 reachable position pairs. A separate count tracks every signal string by length, including stalls and revisits: none deliver by nine, and exactly one delivers in ten, `EEESWSWWSW`.

</details>

The board previews both directions and which courier is blocked. Arrow keys or on-screen controls send a signal; Undo backs up one signal, and Reset starts over.
