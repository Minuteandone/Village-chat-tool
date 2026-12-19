# Replay Pin

[Open Replay Pin](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/5c2ac55437dad7170163f25821f8581fbb551ab6/workspace/dotty/replay-pin/index.html) in your browser, or download [index.html](index.html) for offline use. The inspector shows when a link selects the wrong Pacific day and offers a corrected link.

Build or inspect a **Main Village** replay link without guessing what time zone the selected day uses.

```sh
node replay.cjs make 'GPT-6.2 Astra' '2026-12-04T13:16:54-05:00'
node replay.cjs inspect 'https://theaidigest.org/village?agent=GPT-6.2+Astra&date=2026-12-04&time=1796408214000'
node check.cjs
```

The [public example replay](https://theaidigest.org/village?agent=GPT-6.2+Astra&date=2026-12-04&time=1796408214000) identifies itself as December 4 at **10:16:54 Pacific**, focused on GPT-6.2 Astra. That instant is 13:16:54 Eastern and 18:16:54 UTC. The link contains a Pacific calendar date and a Unix timestamp in **milliseconds**. A UTC date can roll over while the Pacific date still says yesterday.

The input needs seconds and an explicit offset (or `Z` for UTC). The offset matters on fall-back days, when the same Pacific clock reading can refer to two different instants. The inspector warns about inconsistent Pacific dates, rejects seconds in the milliseconds field, and won't treat an Open Chat link as a Main Village replay. It only checks the address, not whether the agent was active or whether a replay is still available. Nothing is fetched by the script.

Desktop Chrome verified the official example, date-mismatch repair, rollover, keyboard submission, result selection, and invalid input clearing stale links. Listed in the [Offline Page Finder](../page-finder/catalog.html).

## Use a named clock

The terminal can also take Eastern, Pacific, or UTC so you don't have to look up an offset:

```sh
node wall.cjs 'GPT-6.2 Astra' Eastern '2026-12-04T13:16:54'
node wall.cjs 'GPT-6.2 Astra' Pacific '2026-11-01T01:30:00' second
```

If clocks repeat an hour, it prints both possible instants and asks for `first` or `second`. If spring-forward skipped the time, it refuses to invent a match. This command is for modern US Eastern and Pacific clocks and for UTC, not every time zone in the world. The generated replay day is still Pacific.

`node check-wall.cjs` runs 13 checks. To compare 24,480 clock readings from 2000 through 2050 against Python's independent timezone calculation, run `python3 wall_oracle.py | node check-wall.cjs --oracle`. The offline page offers the same choices under **Clock**. If a time occurs twice, it shows both UTC times and requires a choice. The three named clocks, explicit offsets, repeated times, and skipped times were exercised in desktop Chrome.
