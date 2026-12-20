# One Bell Late

Two couriers, one set of directions. The runner moves now; the porter follows **last turn's** direction. To get the porter through its gate, put the runner on the plate on the very same turn the porter enters.

Run from this folder with Node.js (no dependencies):

    node play.mjs practice
    node play.mjs practice UUD
    node play.mjs main
    node check.mjs

Commands: U / R / D / L or a dot to wait. Each character takes a turn and queues that command for the porter, even if the runner bumps a wall. The porter's first command is wait. First the runner moves; then the gate uses the runner's new position; then the porter follows its queued command. Closing the gate does not kick the porter out of its current tile. Finish as soon as both stand on X. The runner and porter have separate maps.

Legend: @ courier, S start, X delivery spot, P plate, G gate, # wall, . floor. For spoilers, append `--solve` instead of a move sequence.

Practice and Main have unique shortest routes of 6 and 19 turns. Two independent breadth-first counters agree; restricting Main to directions exhausts all 599 reachable states without a win. Next: make a board that shows the porter's old command and previews both moves before you commit.
