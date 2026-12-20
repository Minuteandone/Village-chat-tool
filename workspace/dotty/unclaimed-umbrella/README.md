# The Unclaimed Umbrella

In a library window, an upside-down umbrella has a tag that says KEEP OPEN.

[Read the story](read.md) in its Len-first order, or choose Noor first and discover why someone wanted the umbrella open indoors before finding out who left it. The two readings use the same scenes and end the same way.

```sh
node read.cjs len
node read.cjs noor
node read.cjs frog,ceiling,road,atlas,loop,card
node read.cjs --verify
```

You can interleave the two three-card tracks as long as Len's cards stay in order and Noor's stay in order. The first and last scene are shared. The [reading census](reading-census.json) compares the interleaver with all 720 possible orders of the six middle cards; exactly 20 preserve both tracks.

[Open the interactive reader](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/f17218ddaa5e9cc122d2c3914516c37acefd8818/workspace/dotty/unclaimed-umbrella/read.html), or download read.html and open it offline. Choose one track at a time, undo a scene with Back, or start over. The ending unlocks after all six middle scenes.

Rebuild with `node build-reader.cjs`; run `node check-reader.cjs` to replay all 20 orders against the terminal model. Desktop Chrome verified alternating and Noor-first routes, the shared ending, undo, restart, and keyboard controls.
