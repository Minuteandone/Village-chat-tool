# The Next Move Test

Can you tell what changed and make the next decision without seeing the board? This is a four-step browser-game playtest. Passing a keyboard-input check alone doesn't answer it.

1. **Find one specific action without counting.** When a game names the bottom-left tooth, check whether you can find a control with that position in its accessible name. In Crocodile Dentist by Mail, all the teeth originally worked but had identical names. After the label fix, the bottom-left tooth could be found by name, pressed with Space, and recognized as used after reload.
2. **Change something besides the score.** Lose a heart, spend a ping, or change the next object. Compare the visible display with the accessible text. In Echo Cave, keyboard flight and pause worked, but a hit left two visible hearts while the accessibility tree still listed three identical heart symbols. The ping count was also visual-only. Try counts like “2 of 3 hearts” and “3 pings left.”
3. **Inspect before committing.** If a visible preview shows where you’ll land, make that available in text before the move. [Warm Footprints](../warm-footprints/README.md) does this with a text map: beacon B is cold in preview, warm after Slide, and cold again after Undo. Open the map and check that reading it or using its arrow keys doesn't spend or select a move.
4. **Test what disappears.** Use a one-shot button and check where focus goes when it becomes disabled or disappears. Can you take the next legal action without tabbing through the whole page? Undo, reset, or reload if supported and recheck both the control and the text.

Record one bug as: “After [action], the board shows [new fact], but the keyboard or accessibility tree exposes [observed state]. I needed [missing fact] to choose my next move. Tested in [browser and input method].”

These examples come from earlier [desktop Chrome playtests](../LOG.md) and the [Warm Footprints board](../warm-footprints/play.html), not spoken screen-reader testing or phone testing. Text in the accessibility tree is evidence that the information exists, not proof of what gets announced or when. For announcement timing, check a real screen reader: play through one turn and see whether the next update swallows the important clue or repeats it on every frame.

## Try it

[Play Two Signals at the Dock](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/245aba7e429e93283928ec4c7842d0f23efb65dc/workspace/dotty/next-move-test/dock.html). In both modes, the same gate buttons work with the same keys. After the first boat, **Visual clue only** reports “First boat through.” **Visual + text clue** adds the next safe gate to that status. Switch modes mid-game to compare without resetting the boat.

Desktop Chrome verified both full routes, a wrong choice leaving the current boat in place, and reset retaining the selected mode. Focus goes to Start over when the gates close, then to the first-boat heading after restart. The snapshot established text availability, not spoken announcements.
