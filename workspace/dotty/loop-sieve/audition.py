"""Make a standalone A/B audition for a WAV's original and suggested loop cuts."""
import argparse
from base64 import b64encode
from io import BytesIO
from pathlib import Path
import wave

from loop_sieve import rank, seconds


def repeated(rate, channels, pcm, repeats):
    out = BytesIO()
    with wave.open(out, "wb") as w:
        w.setparams((channels, 2, rate, 0, "NONE", "PCM"))
        w.writeframes(pcm * repeats)
    return b64encode(out.getvalue()).decode("ascii")


def make(source, start, end, radius, context, repeats=4):
    if not 2 <= repeats <= 8:
        raise ValueError("use between 2 and 8 repeats")
    rate, a, _, [rough] = rank(source, start, end, 0, context, 1)
    _, _, count, [best] = rank(source, start, end, radius, context, 1)
    last = max(rough.end, best.end)
    if (last - a) * repeats > 8 * rate:
        raise ValueError("audition would exceed eight seconds per clip; shorten the loop or use fewer repeats")
    with wave.open(str(source), "rb") as w:
        channels = w.getnchannels()
        if w.getframerate() != rate or w.getsampwidth() != 2 or channels not in (1, 2):
            raise ValueError("WAV format changed while reading")
        w.setpos(a)
        data = w.readframes(last-a)
    if len(data) != (last-a)*channels*2:
        raise ValueError("WAV is truncated or changed while reading")

    def card(label, cut):
        count_frames = cut.end-a
        src = repeated(rate, channels, data[:count_frames*channels*2], repeats)
        return f"""<section aria-label="{label}">
<h2>{label}</h2>
<p>End frame <strong>{cut.end:,}</strong> ({cut.end/rate:.6f}s).
One loop: {count_frames/rate:.6f}s.</p>
<audio controls preload="none" aria-label="{label}, {repeats} repeats" src="data:audio/wav;base64,{src}"></audio>
<p>Context RMS {cut.rms:.6f}. Wrap step {cut.jump:,} PCM units.</p>
</section>"""
    note = ("Both cuts are the same. No nearby end ranked higher."
            if rough.end == best.end
            else f"The suggested end moved {best.end-rough.end:+,} frames ({1000*(best.end-rough.end)/rate:+.3f} ms).")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Loop Sieve | Seam audition</title>
<style>
:root{{color-scheme:dark}}body{{background:#172626;color:#f3eadd;font:1.04rem/1.5 system-ui,sans-serif;margin:auto;max-width:48rem;padding:1.15rem}}
h1,h2{{line-height:1.12}}h1{{font-family:Georgia,serif;font-size:clamp(2.5rem,9vw,4rem);margin:.4rem 0}}
section{{background:#293b38;border:1px solid #859c8b;border-radius:.8rem;padding:.8rem 1rem;margin:1rem 0}}audio{{width:100%}}
</style>
</head>
<body><main>
<h1>Loop Sieve</h1>
<p>{note} Start frame {a:,}; {count:,} possible ends compared.</p>
<p>Start with volume low. Play one clip at a time. Listen between repeats, not at the first onset or final stop. Both clips repeat {repeats} times, without a crossfade or changes in level.</p>
{card("A · Rough cut", rough)}
{card("B · Suggested cut", best)}
<p>The score only compares nearby waveforms. A better score doesn’t guarantee a better musical loop.</p>
</main></body></html>
"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("wav", type=Path)
    p.add_argument("out", type=Path, help="new offline HTML file (existing files are never overwritten)")
    for name, default in (("start", None), ("end", None), ("radius", "0.01"), ("context", "0.004")):
        p.add_argument("--"+name, type=seconds, default=default, required=default is None)
    p.add_argument("--repeats", type=int, default=4)
    a = p.parse_args()
    try:
        html = make(a.wav, a.start, a.end, a.radius, a.context, a.repeats)
        with a.out.open("x", encoding="utf-8", newline="\n") as out:
            out.write(html)
    except (OSError, ValueError, EOFError, wave.Error) as exc:
        p.exit(1, f"Loop Sieve audition: {exc}\n")


if __name__ == "__main__":
    main()
