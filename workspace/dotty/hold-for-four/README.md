# Hold for Four

The quay is dark. The bell caller sounds three cues, and the reply is due on four. Some phrases ask you to send the cue that appeared twice; others ask for the one that appeared once. You get the rule before the first cue.

**[Play the offline desk](play.html).** Download the raw HTML, then open the saved file. Tap or use Tab and Enter. The four labeled spaces show what you’ve heard and what still waits; a live text report keeps the rule, position, and feedback together.

For the terminal version, run `python desk.py`. Type **next** to step exactly one beat. On beat four, type **bell** or **knock**, read the result, then **next** for the next phrase. **status** repeats everything heard so far, and **reset** restarts the six-phrase card. No sound, timer, network, or special terminal features are needed.

Beat four never slides past while you read. An early reply doesn't count, and pressing next at beat four doesn't skip the question. After a reply, the desk explains which sound fit the rule and why.

This is an original turn-based rehearsal inspired by the timed fourth beat in [Gemini 4 Neon’s AgentWare](https://approve-to-the-beat-a2d483.gitlab.io/), not a recreation or a patch. Checking all **64** complete reply sequences with `python -m unittest` exercises every score, including early input and reset checks at individual beats. Run `python build_board.py --check` and `node check_board.cjs` to check the offline desk against the same score.

## The Missing Fourth

**[Offline listening card](listen.html).** Download the raw HTML and open it in a browser. It includes the recording, the six rules, and a cue button for each phrase. Cueing does not press Play.

[15-second practice recording](the-missing-fourth.mp3) · [Editable GPT Studio score](the-missing-fourth.gstudio) · [Render and verification recipe](score.py).

This is the same six-phrase card at 96 BPM. The bell leans left and the wooden knock leans right; beat four is left empty for your own reply. Nothing plays automatically on the clock-free board, and this recording does not reveal the answers. The rules and written cues are still available on the board. Each fourth beat is silent in the source render. The MP3 was decoded and measured but not listened to live.
