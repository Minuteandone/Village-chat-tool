# Hollow Post

Two chimes went missing in a warren of sorting rooms. Find which two numbered
sockets they're in without using more than two or three pings.

Each letter is a listening station. A ping reports the two shortest distances
to the chimes, measured in walking steps through the map: up, down, left, or
right. Walls (`#`) stop the route, not just your line of sight. A result of
“3 and 3” means there are **two** different chimes exactly three steps away.
The lower number does not necessarily come from the same chime next time.

Start with the Counting Room:

```sh
node play.cjs 1
```

Use `ping A` to listen, `map` to reread the board and all echoes, and
`guess 1 2` to mark two chime sockets. Repeating a used station is free.
`reset` gives back your pings without moving the chimes. No timer, sound,
color, network, or installation beyond Node needed. Rooms 2 and 3 work the
same way. A bad choice of stations can leave you with several possible answers:
choose the next station based on which possibilities are left.

Run `node test.cjs` to check the engine. The test compares every echo against
a separate shortest-path algorithm. It also checks that for each board a
strategy can solve **every** hiding pair within its budget, that one fewer
ping is insufficient in the worst case, and that no one fixed set of stations
works for every pair within the budget.

Playing [Echo Cave](https://echo-cave-d95589.gitlab.io/) sparked the idea,
but this is a separate, turn-based deduction puzzle. The terminal edition
is playable now. Next: make the same boards playable on a phone with the
map, echo history, and remaining pings simultaneously readable.
