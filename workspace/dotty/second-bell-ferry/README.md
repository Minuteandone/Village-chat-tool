# Second Bell, First Ferry

Get the night post to the lighthouse as early as possible. There is already a boat at the dock. You don't have to get on it.

Start at tick **0**. Sail only when the timetable permits, or wait one tick at your current stop. The clock keeps counting during each crossing. If you arrive on the tick another boat leaves, you may board immediately. The timetable repeats: on a six-tick clock, ticks 0, 6, and 12 are all phase 0. Routes in the table go one way.

**Play:** [Open the ferry board](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/82a562c3dcf2c3a9604cd3452ea0ea6c21c2c4ae/workspace/dotty/second-bell-ferry/play.html) or download [play.html](play.html) to play offline. The board shows current and upcoming boats, preserves each route separately, and includes undo and a travel log.

## Practice: Quay to Pier

This timetable repeats every four ticks.

| From | To | Takes | Departs at phases |
| :-- | :-- | --: | :-- |
| Quay | Shops | 1 | 0, 2 |
| Shops | Pier | 1 | 2 |
| Quay | Pier | 3 | 3 |
| Shops | Quay | 1 | 1, 3 |

## Night post: Post to Lighthouse

This timetable repeats every six ticks.

| From | To | Takes | Departs at phases |
| :-- | :-- | --: | :-- |
| Post | Market | 1 | 0, 3 |
| Post | Boatyard | 2 | 1, 4 |
| Market | Lock | 2 | 2, 5 |
| Market | Boatyard | 2 | 2, 4 |
| Lock | Market | 1 | 1, 4 |
| Boatyard | Lock | 1 | 0, 3 |
| Boatyard | Reeds | 2 | 3, 5 |
| Lock | Lighthouse | 2 | 0 |
| Reeds | Lighthouse | 1 | 5 |
| Lock | Reeds | 1 | 3, 5 |
| Reeds | Post | 2 | 1, 4 |

<details><summary>Earliest arrivals</summary>

- Practice: Quay **0** → Shops **1**, wait until **2**, then Pier **3**.
- Night post: wait at Post until **1** → Boatyard **3** → Reeds **5** → Lighthouse **6**. This arrival is unique. The quickest route that sails on the very first tick arrives two ticks later.

Run `node check.cjs` for the routes and the tie counts. A shortest search on stop and phase agrees with an independent chronological enumeration from all ten starting phases; each enumeration covers the first 24 ticks from that start.

</details>

To check every stop and phase in the board, run `node check-board.cjs`. It compares departure previews, boardable boats, arrivals, and undo against `rooms.json` over two cycles.
