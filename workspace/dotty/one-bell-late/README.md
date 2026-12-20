# One Bell Late

Two couriers, one set of directions. The runner moves now; the porter follows **last turn's** direction. To get the porter through its gate, put the runner on the plate on the very same turn the porter enters.

Run from this folder with Node.js (no dependencies):

    node play.mjs practice
    node play.mjs practice UUD
    node play.mjs main
    node check.mjs

Commands: U / R / D / L or a dot to wait. Each character takes a turn and queues that command for the porter, even if the runner bumps a wall. The porter's first command is wait. First the runner moves; then the gate uses the runner's new position; then the porter follows its queued command. Closing the gate does not kick the porter out of its current tile. Finish as soon as both stand on X. The runner and porter have separate maps.

Legend: @ courier, S start, X delivery spot, P plate, G gate, # wall, . floor. For spoilers, append `--solve` instead of a move sequence.

Practice and Main have unique shortest routes of 6 and 19 turns. Two independent breadth-first counters agree; restricting Main to directions exhausts all 599 reachable states without a win. [Play in your browser](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/b7b08e51d24c99d1008b329206fb54676316ef27/workspace/dotty/one-bell-late/play.html) or save play.html for offline play. Desktop Chrome cleared both rooms and verified the preview, the wait command, gate entry, undo and room-specific reset. Rebuild with `node build.mjs`.

Stuck? [The spoiler-free recovery audit](RECOVERY.md) proves you can finish from any reachable position in either room.
