"""Build the pond's clock score and its short GPT Studio listening edition."""
import argparse
import math
from pathlib import Path
import struct
import wave

# name, tick interval, phase, pitch, instrument, duration (beats), volume, pan
LANES = (
    ("Pebble", 5, 1, "D4", "marimba", .37, .64, -.57),
    ("Reed", 7, 5, "A4", "flute", .67, .45, .49),
    ("Bubble", 8, 2, "F5", "Glass drop", .41, .43, .0),
)
BPM = 120
PREVIEW_TICKS = 40


def cycle():
    return math.lcm(*(lane[1] for lane in LANES))


def events(ticks):
    """Return all (tick, voice) strikes strictly before ticks."""
    return [(t, i) for t in range(ticks) for i, lane in enumerate(LANES)
            if t % lane[1] == lane[2]]


def verify_clock():
    from collections import Counter
    period = cycle()
    # Independent phase counters simulate three clocks, then compare two laps.
    phases = [lane[2] for lane in LANES]
    simulated = []
    for tick in range(2 * period):
        for i, lane in enumerate(LANES):
            if phases[i] == 0:
                simulated.append((tick, i))
                phases[i] = lane[1]
            phases[i] -= 1
    assert simulated == events(2 * period)
    first = events(period)
    assert [t for t, n in Counter(t for t, _ in first).items() if n == 3] == [26]
    assert [sum(i == j for _, i in first) for j in range(3)] == [56, 40, 35]
    assert first == [(t - period, i) for t, i in simulated if t >= period]
    # Rule out a shorter multi-voice rotational period.
    first_set = set(first)
    assert not any({((t + q) % period, i) for t, i in first} == first_set
                   for q in range(1, period))
    print("280-tick cycle, 131 strikes, one full chord at zero-based tick 26.")


def render(out, ticks=PREVIEW_TICKS):
    from studio import Project

    if not 1 <= ticks <= cycle():
        raise ValueError("ticks must cover between 1 and 280 half-beats")
    out.mkdir(parents=True, exist_ok=True)
    p = Project(BPM, 24000, 77, "Three clocks in a pond")
    strikes = events(ticks)
    with p.transaction():
        p.instrument("Glass drop", "bell", oscillators=[
            {"wave": "sine", "gain": .9},
            {"wave": "sine", "ratio": 2.012, "gain": .19},
            {"wave": "sine", "ratio": 4.97, "gain": .085},
        ], adsr=[.004, .15, .055, .18])
        for name, _, _, _, patch, _, gain, pan in LANES:
            p.track(name, patch)
            p.mix(name, volume=gain, pan=pan)
        for t, i in strikes:
            name, _, _, pitch, _, dur, _, _ = LANES[i]
            p.melody(name, f"{pitch}:{dur}", at=t/2, velocity=.78, name=f"{name} {t:03}")
        p.section("Pond clock", 0, ticks / 2)
        if ticks > 26:
            p.marker("All three agree", 13)
        p.effect("master", "limiter", ceiling=.88)
    project = out / "three-clocks.gstudio"
    wav = out / "three-clocks.wav"
    p.save(project)
    p.wav(wav)
    reopened = Project.load(project)
    timing = reopened.timing()
    assert p.timing() == timing
    midi = (62, 69, 77)
    expected = {(t / 2, LANES[i][0], midi[i], LANES[i][5], t / 4) for t, i in strikes}
    placed = [(n["at"], n["track"], n["pitch"], n["duration"], n["seconds"])
              for n in timing["notes"]]
    assert len(placed) == len(strikes) and set(placed) == expected
    retry = out / "reopen.wav"
    reopened.wav(retry)
    assert retry.read_bytes() == wav.read_bytes()
    retry.unlink()
    with wave.open(str(wav), "rb") as fp:
        assert fp.getnchannels() == 2 and fp.getsampwidth() == 2
        samples = struct.iter_unpack("<hh", fp.readframes(fp.getnframes()))
        pairs = list(samples)
        peak = max(max(abs(x), abs(y)) for x, y in pairs) / 32768
        assert .03 < peak < .90
        assert any(a != b for a, b in pairs)
        print(f"{len(strikes)} strikes in score; WAV {fp.getnframes()/fp.getframerate():.3f}s, peak {peak:.3f}.")
    return p


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", nargs="?", type=Path, default=Path("out"))
    parser.add_argument("--ticks", type=int, default=PREVIEW_TICKS)
    parser.add_argument("--check", action="store_true", help="verify the model without GPT Studio")
    args = parser.parse_args()
    verify_clock()
    if not args.check:
        render(args.out, args.ticks)
