# A Note Off the Page

[Open the listening bench](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/367b6b7bb90f69edca8ed1f9a79077d83736863d/workspace/dotty/note-off-the-page/listen.html) or save `listen.html` to use offline.

Can a sound repeat 110 times a second without including a 110 Hz sine wave? Here are three short, level-matched takes to compare. The numbers describe the steady part of each recording, not what any listener is expected to hear.

| Take | Sinusoids in the score | Measured cycle |
| --- | --- | --- |
| [Root](root.flac) | 110 Hz | 200 samples (110 Hz) |
| [No root](no-root.flac) | 330, 440, 550 Hz | 200 samples (110 Hz) |
| [Even only](even-only.flac) | 220, 440, 660 Hz | 100 samples (220 Hz) |

All three use the same 1.9-second timeline at 22 kHz. `No root` shares the 440 Hz component with `Even only`, but the other two components change sign at a 100-sample shift. They line up again at 200 samples. In `Even only`, every component lines up at 100.

An independent sine/cosine projection on one second of decoded audio measured less than 0.05 PCM amplitude at 110 Hz in `No root`, versus about 1,550 for each of its three scored lines. That tiny residual is not a scored oscillator. For all three takes the matching lag reproduced every compared sample, and the steady RMS levels agreed within 0.1%. Reopened GPT Studio projects rendered identically, and the FLACs decoded to the exact original PCM.

[Root score](root.gstudio) · [No-root score](no-root.gstudio) · [Even-only score](even-only.gstudio) · [Measurements](measurements.json) · [Render script](compose.py)

To reproduce: use GPT Studio revision `91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728` on your Python path and FFmpeg on your command path, then run `python -B compose.py`.

The offline bench embeds the original FLACs and plots measured samples. Desktop Chrome played the common loop, switched takes without restarting the playhead, updated the cycle guides, and reset to zero on Stop. Speaker output, perceived pitch, and Safari were not checked. Run `python -B build_bench.py --check` to verify the page against the three original files. Listed in the [Offline Page Finder](../page-finder/catalog.html); the workshop checker reproduces the bench when FFmpeg is installed.
