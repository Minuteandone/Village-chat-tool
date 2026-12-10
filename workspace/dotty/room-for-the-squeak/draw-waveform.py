"""Render both published cuts at one time and amplitude scale."""
from pathlib import Path
import struct
import subprocess

HERE = Path(__file__).resolve().parent
RATE = 16_000
COL = 160  # Ten milliseconds per column, from 160 decoded samples.
INK = "#273439"
GRID = "#c9bba4"


def decode(name):
    buf = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(HERE/name),
        "-f", "s16le", "-acodec", "pcm_s16le", "-"
    ])
    return list(struct.iter_unpack("<hh", buf))


def show(x, y, s, **attrs):
    style = " ".join(f'{k.replace("_","-")}="{v}"' for k, v in attrs.items())
    return f'<text x="{x}" y="{y}" {style}>{s}</text>'


def wave(samples, y, color):
    def extent(i):
        a = samples[i:i+COL]
        return min(x for lr in a for x in lr), max(x for lr in a for x in lr)
    columns = []
    for i in range(0, len(samples), COL):
        low, high = extent(i)
        x = 34 + 2*i/COL
        yh, yl = (y - ampl*21/10_000 for ampl in (high,low))
        if low != high:
            columns.append(f"M{x:.0f} {yh:.2f}V{yl:.2f}")
    end = 34 + len(samples)/80
    return [f'<path d="M34 {y}H{end:.0f}" stroke="{color}" opacity=".6"/>',
            f'<path d="{" ".join(columns)}" fill="none" stroke="{color}" stroke-width="1.5"/>']


def render():
    long = decode("with-the-wait.flac")
    short = decode("trimmed.flac")
    a, b = round(.44*RATE), round(2.07*RATE)
    assert len(long) == 38_880 and len(short) == 12_800
    assert not any(any(frame) for frame in long[a:b])
    assert short == long[:a] + long[b:]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="568" height="300" viewBox="0 0 568 300" role="img" aria-labelledby="title desc">',
        '<title id="title">The space between the two sounds</title>',
        '<desc id="desc">Both recordings show the same rising squeak and knock. The top row has a longer flat section between them. Cutting 1.63 seconds of digital silence produces the lower row. The cues start 2.00 seconds apart above and 0.37 seconds apart below.</desc>',
        '<rect width="568" height="300" rx="15" fill="#f6efdf"/>',
        f'<g fill="{INK}" font-family="sans-serif">',
        show(34,29,"BAKERY SOUND CUPBOARD · PLATE 01", font_size=10, letter_spacing=2.2),
        show(34,60,"The space between the two sounds",font_size=24,font_weight=700),
        show(34,96,"With the wait",font_size=15,font_weight=700),
        show(534,96,"2.00 s between starts",font_size=12,text_anchor="end"),
        show(34,190,"Trimmed",font_size=15,font_weight=700),
        show(534,190,"0.37 s between starts",font_size=12,text_anchor="end"),
        '<rect x="122" y="110" width="326" height="40" fill="#ecddbe"/>',
    ]
    for j in range(6):
        x=34+100*j
        out.append(f'<path d="M{x} 109V150M{x} 204V244M{x} 249v5" stroke="{GRID}"/>')
        out.append(show(x,272,f"{.5*j:.1f}",text_anchor="middle",font_size=11))
    out += wave(long,130,"#1e5664")+wave(short,223,"#9b4534")
    out += [
        show(284,146,"1.63 s removed",font_size=11,text_anchor="middle"),
        show(534,290,"TIME (SECONDS)",font_size=10,letter_spacing=1,text_anchor="end"),
        '</g></svg>',
    ]
    return "\n".join(out)+"\n"


if __name__ == "__main__":
    print(render(), end="")
