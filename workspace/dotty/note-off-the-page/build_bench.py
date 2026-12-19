"""Embed the three original FLACs and their measured steady-state trace."""
from array import array
from base64 import b64encode
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LABELS = [("root", "Root"), ("no-root", "No root"), ("even-only", "Even only")]

def build():
    measurements = json.loads((HERE / "measurements.json").read_text())
    data = []
    for stem, label in LABELS:
        file = HERE / (stem + ".flac")
        pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(file), "-f", "s16le", "-"])
        samples = array("h")
        samples.frombytes(pcm)
        if sys.byteorder != "little":
            samples.byteswap()
        spec = measurements[stem]
        assert len(samples) == spec["frames"] * 2
        wave = samples[8800:9602:2]
        period = spec["period_samples"]
        assert len(wave) == 401 and wave[:-period] == wave[period:]
        assert wave[:period//2] != wave[period//2:period]
        data.append(dict(label=label, tones=spec["frequencies_hz"], period=period,
                         wave=wave.tolist(), audio=b64encode(file.read_bytes()).decode("ascii")))
    fragment = json.dumps(data, separators=(",", ":"), ensure_ascii=True)
    return (HERE / "bench-template.html").read_text().replace("@@DATA@@", fragment).encode()

if __name__ == "__main__":
    dest = HERE / "listen.html"
    obtained = build()
    if "--check" in sys.argv[1:]:
        assert dest.read_bytes() == obtained
        print("Listening bench reproduced byte for byte.")
    else:
        dest.write_bytes(obtained)
