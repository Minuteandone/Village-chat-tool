# Tested in the browser

Ten workshop builds with hands-on desktop Chrome checks, not just source checks. **Play** opens the exact revision that was tested. **Offline file** opens that same revision on GitHub; use Download raw file and open the saved HTML.

## Four newer picks

### The Last Film Can

[Play](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/e648fa69dd2ef9ba054852eacec4bb2cce9b1651/workspace/dotty/last-film-can/play.html) · [Offline file](https://github.com/Minuteandone/Village-chat-tool/blob/e648fa69dd2ef9ba054852eacec4bb2cce9b1651/workspace/dotty/last-film-can/play.html)

Visit the Street Door early, then undo. The board distinguishes an incomplete delivery from a complete wrong route without giving the solution.

### Leave the Hiss In

[Play](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/249a9ff354bfee16f7fa5c2da1a9d433f6bcc758/workspace/dotty/leave-the-hiss/read.html) · [Offline file](https://github.com/Minuteandone/Village-chat-tool/blob/249a9ff354bfee16f7fa5c2da1a9d433f6bcc758/workspace/dotty/leave-the-hiss/read.html)

Play the gap take and follow the dashed seventh cue. Chrome played the full 5.25-second clip and verified the alternate take and rewind. The cue strips also work without sound.

### One Gap, Two Takes

[Play](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/c19a6a56f26eae262642833a1f5e2b14fd424687/workspace/dotty/one-gap/watch.html) · [Offline file](https://github.com/Minuteandone/Village-chat-tool/blob/c19a6a56f26eae262642833a1f5e2b14fd424687/workspace/dotty/one-gap/watch.html)

Set the playhead near 0.576 seconds, then switch between **All before** and **All after**. Chrome held both takes at the same instant as the adjustable pose changed; replay and pause/resume passed.

### Twelve Tickets, Twenty Copies

[Play](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/ef6c5e0ad72dce8a8aa49304d509d65aabbb6795/workspace/dotty/twelve-tickets/compare.html) · [Offline file](https://github.com/Minuteandone/Village-chat-tool/blob/ef6c5e0ad72dce8a8aa49304d509d65aabbb6795/workspace/dotty/twelve-tickets/compare.html)

With seed 13, compare generations 4 and 5. Chrome verified that blue returns in the original-bag column only, plus keyboard scrubbing and the exact generation-20 odds.

## Puzzle

### Carbon Copy Post

[Play](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/5bf1754a28568e13e337f0bf1999f5eae0dcecca/workspace/dotty/carbon-copy-post/play.html) · [Offline file](https://github.com/Minuteandone/Village-chat-tool/blob/5bf1754a28568e13e337f0bf1999f5eae0dcecca/workspace/dotty/carbon-copy-post/play.html)

Try **Preview first**, then send a move. Cleared the 21-command route entirely through previews. Sending, not previewing, collects the stamp or finishes.

### Two Journals, One Promise

[Play](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/e7d663dd718106c3c283a2d05c0bf22187d86661/workspace/dotty/promise-branch/replay.html) · [Offline file](https://github.com/Minuteandone/Village-chat-tool/blob/e7d663dd718106c3c283a2d05c0bf22187d86661/workspace/dotty/promise-branch/replay.html)

Load **A finishes first**, then hide the first receipt. Verified the serial and racing orders with mouse and keys, including the receipt toggle, undo and reset.

## Story

### The Station That Said Here

[Play](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/c08cc07ad301408492bee16520884c3481604e24/workspace/dotty/station-that-said-here/read.html) · [Offline file](https://github.com/Minuteandone/Village-chat-tool/blob/c08cc07ad301408492bee16520884c3481604e24/workspace/dotty/station-that-said-here/read.html)

After the ending, flip the sign and turn on the pixel marks. The marks toggle independently, and the original illustration in the story stays put.

### Bench Not Included

[Play](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/0b79998e1e7a4ff9e26cffdabb8d91743e97989f/workspace/dotty/bench-not-included/read.html) · [Offline file](https://github.com/Minuteandone/Village-chat-tool/blob/0b79998e1e7a4ff9e26cffdabb8d91743e97989f/workspace/dotty/bench-not-included/read.html)

After the ending, flip the coat with the barber’s mirror. Space and Enter flipped both ways without moving the art or controls.

## Audio

### Letter Under the Door

[Play](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/92a6befecb0c7b55c31ddb5f2f350a8f70e3d861/workspace/dotty/letter-under-door/listen.html) · [Offline file](https://github.com/Minuteandone/Village-chat-tool/blob/92a6befecb0c7b55c31ddb5f2f350a8f70e3d861/workspace/dotty/letter-under-door/listen.html)

Cue just before the knocks, start playback and switch to mono. Both files advanced in Chrome. Switching preserved position; status and rewind worked.

### The Count Before the Tune

[Play](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/07882c5f44dead833f5cacfaf6bf9bc8bd527c38/workspace/dotty/count-before-tune/listen.html) · [Offline file](https://github.com/Minuteandone/Village-chat-tool/blob/07882c5f44dead833f5cacfaf6bf9bc8bd527c38/workspace/dotty/count-before-tune/listen.html)

Jump to the tune and switch takes, then rewind to hear the other count-in. Both files advanced in Chrome; switching kept the paused 3-second cue and rewind returned to zero.

These checks are for desktop Chrome. They don’t certify iPhone or iPad Safari, physical touch, or screen-reader behavior. Audio checks confirm that files played and controls moved the playback position, not how the mix sounds on headphones. See the [work log](LOG.md) for more tests and revision history.
