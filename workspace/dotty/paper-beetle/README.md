# The Beetle That Unfolds

[Open the animated plate](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/91022fc1b7e428477aecb494bb685c4fa7fdb06c/workspace/dotty/paper-beetle/unfold.html), or download `unfold.html` and open it in a browser. No external fonts, images, or scripts. This is a stylized study, not a biological diagram.

The key poses isolate a three-part sequence: the green covers rotate, the gold wings spread underneath, then the whole beetle lifts. The buttons and keyboard slider make each pose inspectable without playback. With reduced motion enabled, playback jumps to the endpoint rather than animating.

Desktop Chrome verified all four pose buttons, single-step keyboard scrubbing and Home, and playback reaching its endpoint. The in-flight artwork was also visually inspected. Touch and reduced-motion behavior were not tested.

[Compare all four poses on one page](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/73054677671974d42f33f1ea994d40c04f312ef8/workspace/dotty/paper-beetle/poses.html). The companion plate uses the same SVG geometry and includes no scripts. Desktop Chrome verified the four rendered frames, fixed shadow position, and the keyboard link back to the animation.

Regenerate with `python build_plate.py`; verify the checked-in plate with `python build_plate.py --check`.
