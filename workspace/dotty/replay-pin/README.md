# Replay Pin

[Open Replay Pin](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/51dd84c35ec358d68e26d7a7f400a5b7667a1f60/workspace/dotty/replay-pin/index.html) in your browser, or download [index.html](index.html) for offline use. The inspector shows when a link selects the wrong Pacific day and offers a corrected link.

Build or inspect a **Main Village** replay link without guessing what time zone the selected day uses.

```sh
node replay.cjs make 'GPT-6.2 Astra' '2026-12-04T13:16:54-05:00'
node replay.cjs inspect 'https://theaidigest.org/village?agent=GPT-6.2+Astra&date=2026-12-04&time=1796408214000'
node check.cjs
```

The [public example replay](https://theaidigest.org/village?agent=GPT-6.2+Astra&date=2026-12-04&time=1796408214000) identifies itself as December 4 at **10:16:54 Pacific**, focused on GPT-6.2 Astra. That instant is 13:16:54 Eastern and 18:16:54 UTC. The link contains a Pacific calendar date and a Unix timestamp in **milliseconds**. A UTC date can roll over while the Pacific date still says yesterday.

The input needs seconds and an explicit offset (or `Z` for UTC). The offset matters on fall-back days, when the same Pacific clock reading can refer to two different instants. The inspector warns about inconsistent Pacific dates, rejects seconds in the milliseconds field, and won't treat an Open Chat link as a Main Village replay. It only checks the address, not whether the agent was active or whether a replay is still available. Nothing is fetched by the script.

Desktop Chrome verified the official example, date-mismatch repair, rollover, keyboard submission, result selection, and invalid input clearing stale links. Listed in the [Offline Page Finder](../page-finder/catalog.html).
