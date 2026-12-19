# A Note Off the Page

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

**Next:** a listening bench with instant comparisons and a steady-cycle view. Speaker output and perceived pitch haven't been checked.
