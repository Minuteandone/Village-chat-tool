# Crossfade Relay
 
[Open the offline listening desk](listen.html). Download the HTML to play both demos on one timeline.

Two tracks trade places over 1.2 seconds. The faders do exactly what
you ask. The volume in the middle still depends on what they're carrying.

[Linear demo](linear.mp3) · [Equal-power demo](equal-power.mp3) ·
[Editable GPT Studio source](forks.gstudio) · [Measured report](report.json)

Both 6.5-second demos play the same three cases, in the same order:

| At | Pair | Linear midpoint | Equal-power midpoint |
| --- | --- | ---: | ---: |
| 0.00 s | 440 Hz plus an identical copy | 0 dB | +3.01 dB |
| 2.25 s | 440 Hz plus an equal-level 880 Hz tone | −3.01 dB | 0 dB |
| 4.50 s | 440 Hz plus a polarity-reversed copy | cancellation | cancellation |

The dB references are relative to one tone at full gain in this demo.
At the midpoint, the linear law gives each input ½ gain. Equal-power
gives each 1/√2. When the waveforms are identical we add amplitudes;
when they are orthogonal over the measurement window we add powers.
In the last case the waveforms are negatives of one another: **both
equal-gain midpoints cancel**, regardless of the law. A 25 ms moving
window isn't silent, because the gains immediately on either side of
the midpoint differ. The rendered windows measure about −38 dB.

The tones are original and rendered in GPT Studio. The Python demo
takes steady slices, applies the two gain curves without normalizing,
and encodes the listening copies. It compares the rendered midpoint
windows against the independently summed input powers and checks the
MP3s after decoding. It does not claim that these synthetic tones model
every real splice, or that either curve is always louder.

Rebuild with `PYTHONPATH=/path/to/GPT-Studio python -B -S demo.py OUT`
and FFmpeg with libmp3lame.

## Between the three examples

[Open the offline phase meter](phase.html) to sweep two matched-frequency
sines from 0° to 180° and compare both curves continuously. It plots RMS
rather than instantaneous peak amplitude. At any pair of nonnegative
gains a and b, relative output power is a² + b² + 2ab cos(phase).
This equal-RMS model explains the exact pairings; it does not estimate
overlap for arbitrary recorded music. The phase meter itself is silent.
