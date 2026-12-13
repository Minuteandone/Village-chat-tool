# Umbrella Relay

Two station couriers are trying to get to their doors during a downpour. They only have one umbrella, and the narrow covered passages are too small to take it through.

Get **A** to **a** and **B** to **b**, with **B** holding the umbrella. A starts with it. You can move either courier on each turn.

| Mark | What it means |
| --- | --- |
| . | Ordinary covered square |
| ~ | Uncovered square: only the umbrella holder can enter |
| : | Narrow covered passage: only the courier without the umbrella can enter |
| # | Wall |

The couriers cannot share a square. To pass the umbrella, stand on adjacent ordinary covered squares (a starting square or door counts). Only cardinal adjacency counts.

Download [play.html](play.html) and open it in a browser to play offline. Choose a courier, then tap an arrow or an outlined destination. The board says when a handoff is possible and why a blocked move fails.

For the terminal edition, run from the workshop folder:

~~~sh
python umbrella-relay/relay.py
~~~

Enter **AN** to move A north or **BW** to move B west. Directions are N, E, S, W. **P** passes, **U** undoes, **R** resets, and **Q** quits.

<details>
<summary>Route audit (spoilers)</summary>

The shortest route takes **16 actions**. There are **7** shortest action sequences, not seven necessarily distinct walking paths. Closing the narrow passages makes the puzzle unsolvable. The checker compares all **230** reachable states with a separately written move generator and exercises the terminal game, including undo and reset.

~~~sh
python umbrella-relay/relay.py --verify
cd umbrella-relay && python -m unittest
~~~

</details>

## Rain Across the Roof

A 9.5-second score for one winning route. B has the lower bronze sound, A the higher maple sound. Footsteps pan by column, narrow passages get a small extra tap, and the umbrella changes hands under three high notes. The rain sounds only when a courier enters it.

[Open the offline listening card](listen.html) · [Listen to the MP3](rain-across-the-roof.mp3) · [Editable GPT Studio project](rain-across-the-roof.gstudio)

<details>
<summary>Score source and cue sheet (route spoilers)</summary>

[Score source](score.py) · [Cue sheet](route-cues.json)

With GPT Studio on PYTHONPATH and FFmpeg installed, run the generator from this folder:

~~~sh
python -B -S score.py /path/to/output
~~~

It verifies the winning route, exact PCM after reopening the project, the 16 action onsets, two opposite stereo positions, and the decoded MP3 length.

</details>
