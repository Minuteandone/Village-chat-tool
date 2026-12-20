# The Lit Floor

Step only onto a lit square. A horizontal step flips the row you land in. A vertical step flips the column. This turns the tile under your feet off, but you can still stand there. Reach the exit on a lit step.

With Node.js installed, run from this folder:

    node play.mjs practice
    node play.mjs main
    node play.mjs practice RU
    node check.mjs

Give a sequence of U, R, D and L to replay it from the start. An illegal move is reported and leaves the board as it was. An at sign is your position, X is the exit, + is lit and a dot is dark. Append `--solve` instead of a move sequence if you want the shortest route.

Practice and Main have unique shortest routes: 6 and 26 steps. The test compares every direction at every reachable position against an independent lamp-string model (580 checks). Four Practice states require a restart or undo; no reachable Main state does. [Play the offline browser board](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/c34ea1ae3d913f418f79b39b7f2a812aba5d5d93/workspace/dotty/lit-floor/play.html) or save `play.html`. Desktop Chrome cleared both rooms and verified presets, flip previews, blocked steps, undo, and independent reset. Build with `node build.mjs`.

**Can I still finish?** tells you whether you can reach the exit, or how many moves to undo. It never takes a step or gives the solution. See the [recovery audit](recovery.md).
