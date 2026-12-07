"""After the Last Delivery, a short GPT Studio piece for three weathers."""
import argparse
from pathlib import Path
import struct
import wave

from studio import Project


def compose(out):
    out.mkdir(parents=True, exist_ok=True)
    p = Project(120, 24000, 603, "After the Last Delivery")
    cues = (
        ("Sun", "Clear light", 0, "D5:1 F#5:.5 A5:1 -:.5 B5:.5 A5:.5 F#5:1 D5:.5"),
        ("Rain", "The first drops", 6, "-:.5 B5:.25 -:.25 A5:.25 -:.75 F#5:.25 E5:.25 -:.5 D5:.25 -:.5 A4:.25 -:.75 E5:.25"),
        ("Fog", "The lane disappears", 12, "A4:2.25 F4:1.75 E4:.75 F4:1.25"),
        ("Sun", "Window reflection", 18, "D5:.75 F#5:.75 A5:1.25 -:.75 E5:.5 F#5:1"),
        ("Rain", "Water on the sill", 18.5, "B5:.25 -:1.25 A5:.25 -:.75 F#5:.25 -:1.25 D5:.25 -:.75 E5:.25"),
        ("Fog", "The horizon returns", 18, "A4:2 F4:1 E4:1 F#4:1.5"),
        ("Sun", "The latch opens", 24, "D5:1"),
        ("Rain", "The last drop", 24.5, "A5:.25"),
        ("Fog", "The gate at dusk", 23.5, "A4:1.6"),
    )
    with p.transaction():
        p.instrument("Eave drop", "bell", oscillators=[
            {"wave":"sine", "gain":.92},
            {"wave":"sine", "ratio":2.07, "gain":.20},
            {"wave":"sine", "ratio":4.12, "gain":.075},
        ], adsr=[.005,.12,.024,.19])
        for name, patch, gain, pan in [
            ("Sun","marimba",.62,-.44), ("Rain","Eave drop",.47,.48),
            ("Fog","flute",.56,.04), ("Eaves","pad",.235,0),
        ]:
            p.track(name,patch)
            p.mix(name,volume=gain,pan=pan)
        for track, name, beat, notes in cues:
            p.melody(track,notes,at=beat,name=name,velocity={"Sun":.82,"Rain":.74,"Fog":.69}[track])
        p.melody("Eaves", "D3+A3+E4:6 B2+F#3+A3:6 D3+A3+F4+E5:6 "
                         "D3+A3:3 D3+A3+E4:2.5 D3+A3+F#4+E5:1.75",
                 at=0, name="A porch under all three skies", velocity=.54)
        for name, start, end in [("Sun",0,6),("Rain",6,12),("Fog",12,18),("All three",18,24),("Coda",24,26.5)]:
            p.section(name,start,end)
            p.marker(name,start)
        p.automate("Fog","pan",[[0,.04],[12,.04],[17,-.23],[21,.24],[25,.08]])
        p.effect("master","limiter",ceiling=.88)
    native = out / "after-delivery.gstudio"
    audio = out / "after-delivery.wav"
    p.save(native)
    p.wav(audio)
    p2 = Project.load(native)
    timing = p2.timing()
    assert timing == p.timing()
    assert {n["track"] for n in timing["notes"] if n["at"] < 6} == {"Sun","Eaves"}
    assert {n["track"] for n in timing["notes"] if 6 <= n["at"] < 12} == {"Rain","Eaves"}
    assert {n["track"] for n in timing["notes"] if 12 <= n["at"] < 18} == {"Fog","Eaves"}
    assert {n["track"] for n in timing["notes"] if 18 <= n["at"] < 24} == {"Sun","Rain","Fog","Eaves"}
    retry = out / "reopened.wav"
    p2.wav(retry)
    assert retry.read_bytes() == audio.read_bytes()
    retry.unlink()
    with wave.open(str(audio),"rb") as handle:
        assert (handle.getnchannels(),handle.getsampwidth(),handle.getframerate()) == (2,2,24000)
        duration = handle.getnframes() / handle.getframerate()
        assert 12.5 < duration < 15
        pairs = list(struct.iter_unpack("<hh",handle.readframes(handle.getnframes())))
    peak = max(abs(v) for pair in pairs for v in pair) / 32768
    assert .1 < peak < .88
    assert any(l != r for l,r in pairs)
    print(f"{duration:.2f}s stereo, peak {peak:.3f}; sections and byte-identical reopened render verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, nargs="?", default=Path("out"))
    compose(parser.parse_args().out)
