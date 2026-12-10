# The Fourth Bell

[Offline play board](board.html): choose **Download raw file** and open the saved HTML in a browser. The signal report shows which dock loses its route on each bell. The map distinguishes strips that reach the Quay, lit strips cut off from it, and strips that go dark. The same information is available as text.

Both docks need to hear the night signal. The Quay can lend you only **five lantern strips**. Each strip links two places in both directions, but it goes dark on one of the four bells.

Pick five different strips and leave them in place for the whole cycle. On **each** bell, both Reed Dock and Glass Dock must have a path back to the Quay made only of strips lit on that bell. Paths may share strips, and the path to a dock may change. A strip may pass a signal through a dock to the other dock.

| Strip | Link | Dark on bell |
| --- | --- | ---: |
| A | Ridge ↔ Glass Dock | 4 |
| B | Ridge ↔ Reed Dock | 2 |
| C | Sluice ↔ Glass Dock | 3 |
| D | Sluice ↔ Reed Dock | 1 |
| E | Sluice ↔ Glass Dock | 1 |
| F | Quay ↔ Sluice | 3 |
| G | Reed Dock ↔ Glass Dock | 1 |
| H | Ridge ↔ Reed Dock | 3 |
| I | Quay ↔ Ridge | 1 |
| J | Reed Dock ↔ Glass Dock | 4 |

**How to play:** Cross out the unchosen strips. For bell 1, ignore the strips dark on 1 and trace every place reachable from the Quay. Repeat for bells 2–4. If both docks can be reached each time, you've won.

<details>
<summary>Small hint</summary>

Check one dock across all four bells before worrying about both docks at once. A route that works on the combined map can vanish entirely on one bell.

</details>

<details>
<summary>Solution and verification</summary>

**B, C, F, I, J**.

| Bell | Path to Reed Dock | Path to Glass Dock |
| --- | --- | --- |
| 1 | Quay → Sluice → Glass Dock → Reed Dock | Quay → Sluice → Glass Dock |
| 2 | Quay → Sluice → Glass Dock → Reed Dock | Quay → Sluice → Glass Dock |
| 3 | Quay → Ridge → Reed Dock | Quay → Ridge → Reed Dock → Glass Dock |
| 4 | Quay → Ridge → Reed Dock | Quay → Sluice → Glass Dock |

Checked every subset of the ten strips (1,024) using two independent reachability methods: merging connected groups and enumerating simple paths. No subset of four or fewer works; exactly one five-strip subset works. If you ignore when the strips go dark, C, D, F appear to be enough. This is why the combined map makes a bad safety check.

</details>

Inspired by the difference between live and sampled coverage in [Far Lantern](https://far-lantern-b33792.gitlab.io/backbone.html?seed=71241). This is an original fixed, four-bell puzzle, not a simulation of that game.

**Repeat the board check:** Run `node check_board.cjs` in this folder. It checks the actual inline script against the strip table, including every legal selection, every bell, the five-strip limit, and reset. The workshop checker runs it too. This does not test browser layout.
