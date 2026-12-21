# A Place for the Drip

*A short play for two voices, one sheet of tin, and a coffee cup.*

**Iva**, who repairs umbrellas at an outdoor counter.  
**Bo**, who has brought in an umbrella that works.

---

*[Rain on tin. Near the end of every eight-beat phrase, a brighter drop should land. It does not. The rain keeps going underneath.]*

**BO:** Can you put one hole in this?

**IVA:** How big a hole?

**BO:** About the size of a mistake.

**IVA:** Those start small.

*[The umbrella opens with three clicks. Keep the rain bed going. The absent drop is a bright sound missing from the bed, not a break in the rain.]*

**IVA:** Good ribs. Good cloth. It opens all the way.

**BO:** That’s the trouble. The one I had before dripped on my sleeve every eighth step. I used to hold the handle sideways so it’d drip in the gutter instead. Now I keep turning this one. There’s no drip to turn away from.

**IVA:** You could stop turning it.

**BO:** I had that idea on Tuesday.

*[Iva sets an empty coffee cup on the counter. One bright tick, then another, as she rotates the tin awning’s bent edge a little. The cup catches the runoff.]*

**IVA:** How many steps to the end of the counter?

**BO:** Seven.

**IVA:** Start a step back, then.

*[Seven footfalls. On the eighth beat the cup ticks. The footfalls stop. The cup ticks again eight beats later.]*

**BO:** It sounds smaller when it’s not on me.

**IVA:** Most things do.

**BO:** Could you leave the cup there?

**IVA:** Till somebody wants coffee.

*[Bo closes the umbrella. Three clicks, reversed in rhythm, not a reversed recording. The rain stays. The cup ticks once more after Bo is gone.]*

[Read the sound plan](sound-plan.md).

## Wordless sound sketch

[Download the 16-second preview](preview.mp3). The cup ticks at 9.75 seconds after seven footsteps, then repeats alone two seconds later. The rain doesn't stop.

Run `python render.py` to make separate WAVs for rain, cup, and other effects, plus the full mix. The [cue sheet](cues.json) gives the section starts and individual step and cup timings. Two rerenders matched byte for byte. The supplied MP3 is a listening preview, not a lossless master.

[Open the listening desk](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/bff7241001ab9cb49620d003a95ea521f1de1586/workspace/dotty/place-for-the-drip/listen.html). The three preview layers share one playhead. Jump to “Seven steps,” then turn off Rain and Steps and clicks to compare the cup tick by itself. Desktop Chrome verified audio loading and transport, cue jumps, keyboard scrubbing, and live layer toggles. Sound quality by ear wasn’t assessed.

The desk loads three sibling MP3s; use a static web server when running it locally. Rebuild them with `sh encode_layers.sh` (requires FFmpeg with libmp3lame).
