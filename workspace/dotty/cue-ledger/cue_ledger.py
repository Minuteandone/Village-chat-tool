#!/usr/bin/env python3
"""Cue Ledger — read-only GPT Paint / GPT Studio synchronization audit.

Requires Python 3.10+ and a local GPT Studio checkout (tested at
91a9cca1f0d01e997ab0ac6a0f7b44aa8a83a728). No package installation needed.
Paint v2 project timing is read from project.json, not the image payloads.

Usage:
  python cue_ledger.py animation.gpaint score.gstudio --studio-dir GPT-studio \
    --cycles 4 --cue '1/7=1: Plink' --cue '2/7=2: Plink'
  python cue_ledger.py animation.gpaint score.gstudio --studio-dir GPT-studio \
    --cycles 4 --map cues-map.json --wav score.wav --json
  python cue_ledger.py --self-test

A cue identifies a ONE-based animation cycle/frame and an exact Studio marker.
Map file is an array of {"cycle":1,"frame":7,"marker":"1: Plink"} objects;
optional "track" checks the nearest *scheduled* note onset on that track.
Non-zero score loop starts are accounted for. Predicted WAV length uses the
renderer's separate rounding of absolute start and end; visual samples are
rounded from the cumulative exact millisecond clock, never per-frame.
Rainwinder fixture: download .gpaint, .gstudio and cues from
https://rawcdn.githack.com/Minuteandone/Village-chat-tool/d92396fe3746fbf161de0df7f1e81e4412268806/workspace/dotty/rainwinder/watch.html
The four Plink cues are cycle 1–4, frame 7, marker "N: Plink".
At 24 kHz, the loop has 124800 samples; those marker/note positions are
16320, 47520, 78720, 109920. All 40 mapped frame markers agreed on the
original native projects. Moving marker "3: Plink" by 1 ms alone caused
a +24-sample marker error while the scheduled Cup note remained aligned.

No marker name guessing, no media modifications, no inference of audibility.
A mismatch exits 1; invalid input exits 2. Output reports signed sample offsets
(score minus picture). Zero samples is exact at the selected sample rate.
"""
import argparse
import bisect
from fractions import Fraction
import json
from pathlib import Path
import sys
import wave
import zipfile


def paint_durations(path):
    with zipfile.ZipFile(path) as z:
        entries = [i for i in z.infolist() if i.filename == "project.json"]
        if len(entries) != 1 or entries[0].file_size > 96_000_000:
            raise ValueError("Expected one bounded Paint project.json")
        data = json.loads(z.read(entries[0]))
    if not isinstance(data, dict) or data.get("version") != 2:
        raise ValueError("Expected GPT Paint version 2")
    frames = data.get("frames")
    if not isinstance(frames, list) or not 1 <= len(frames) <= 4096:
        raise ValueError("Paint must have 1–4096 frames")
    return validate_durations([f.get("duration") if isinstance(f, dict)
                               else None for f in frames])


def validate_durations(durations):
    if not durations or any(type(d) is not int or not 1 <= d <= 65535
                            for d in durations):
        raise ValueError("Frame durations must be integer milliseconds, 1–65535")
    return durations


def visual_sample(ms, rate):
    return round(Fraction(ms * rate, 1000))


def cue_map_arg(s):
    pos, marker = s.split("=", 1)
    cycle, frame = map(int, pos.split("/"))
    return {"cycle": cycle, "frame": frame, "marker": marker}


def audit(durations, score, cycles, cues, rate=None, wav=None):
    validate_durations(durations)
    if type(cycles) is not int or not 1 <= cycles <= 10000:
        raise ValueError("Choose 1–10000 cycles")
    sr = score.data["rate"] if rate is None else rate
    if type(sr) is not int or not 4000 <= sr <= 96000:
        raise ValueError("Invalid sample rate")
    if not score.data["loop"]:
        raise ValueError("Score must define an explicit loop region")
    loop_a, loop_b = score.data["loop"]
    a = round(score.time(loop_a) * sr)
    b = round(score.time(loop_b) * sr)
    if b <= a:
        raise ValueError("Score loop rounds to zero samples")
    starts = [0]
    for d in durations:
        starts.append(starts[-1] + d)
    period = starts[-1]
    target = visual_sample(period * cycles, sr)
    timing = score.timing()
    notes = {}
    for n in timing["notes"]:
        sample = round(n["seconds"] * sr) - a
        if 0 <= sample < b-a:
            notes.setdefault(n["track"], []).append(sample)
    for values in notes.values():
        values.sort()
    result = {"sampleRate": sr, "frameCount": len(durations),
              "cycleMs": period, "cycles": cycles,
              "visualSamples": target, "scoreSamples": b-a,
              "loopOffsetSamples": a, "lengthDeltaSamples": b-a-target,
              "cues": []}
    if wav is not None:
        with wave.open(str(wav), "rb") as w:
            result["wav"] = {"rate": w.getframerate(),
                             "samples": w.getnframes(),
                             "matchesLoop": w.getframerate() == sr
                                            and w.getnframes() == b-a}
    if not isinstance(cues, list) or len(cues) > 100000:
        raise ValueError("Cue map must be an array of at most 100000 objects")
    seen = set()
    for c in cues:
        if not isinstance(c, dict):
            raise ValueError("Cue must be an object")
        cycle, frame, marker = (c.get(k) for k in ("cycle", "frame", "marker"))
        if (type(cycle) is not int or not 1 <= cycle <= cycles or
            type(frame) is not int or not 1 <= frame <= len(durations) or
            not isinstance(marker, str) or not marker):
            raise ValueError(f"Invalid cue: {c!r}")
        track = c.get("track")
        if track is not None and (not isinstance(track, str) or track not in score.data["tracks"]):
            raise ValueError(f"Unknown track: {track!r}")
        key = (cycle, frame, marker, track)
        if key in seen:
            raise ValueError(f"Duplicate cue: {c!r}")
        seen.add(key)
        ms = (cycle-1)*period+starts[frame-1]
        picture = visual_sample(ms, sr)
        row = dict(cycle=cycle, frame=frame, marker=marker, visualMs=ms,
                   visualSample=picture, scoreSample=None, deltaSamples=None)
        stamp = timing["markers"].get(marker)
        if stamp is not None:
            sample = round(stamp["seconds"]*sr)-a
            row.update(scoreSample=sample, deltaSamples=sample-picture,
                       markerInLoop=0 <= sample < b-a)
        if track is not None:
            possible = notes.get(track, [])
            index = bisect.bisect_left(possible, picture)
            nearby = possible[max(0,index-1):index+1]
            nearest = min(nearby, key=lambda x: (abs(x-picture), x), default=None)
            row.update(track=track, nearestNoteSample=nearest,
                       noteDeltaSamples=None if nearest is None else nearest-picture)
        result["cues"].append(row)
    result["aligned"] = (result["lengthDeltaSamples"] == 0 and
                         result.get("wav", {}).get("matchesLoop", True) and
                         all(row.get("markerInLoop") and row["deltaSamples"] == 0
                             and ("track" not in row or row["noteDeltaSamples"] == 0)
                             for row in result["cues"]))
    result["scope"] = ("Loop length and supplied cue mappings only; no image, "
                       "sound, or unmapped cue validation.")
    return result


def plain(r):
    lines = [f'{r["frameCount"]} frames • {r["cycles"]} cycles × {r["cycleMs"]} ms',
             f'At {r["sampleRate"]} Hz: picture {r["visualSamples"]} samples, '
             f'score {r["scoreSamples"]}, length delta {r["lengthDeltaSamples"]:+}',
             f'Score loop starts at sample {r["loopOffsetSamples"]}.']
    if "wav" in r:
        lines.append(f'WAV: {r["wav"]["samples"]} samples at {r["wav"]["rate"]} Hz; '
                     + ("matches loop" if r["wav"]["matchesLoop"] else "MISMATCH"))
    for row in r["cues"]:
        delta = row["deltaSamples"]
        status = "missing marker" if delta is None else f"{delta:+} samples"
        if delta is not None and not row["markerInLoop"]:
            status += " (outside loop)"
        if "track" in row:
            note = row["noteDeltaSamples"]
            status += f'; {row["track"]} scheduled onset: ' + (
                "none" if note is None else f"{note:+}")
        lines.append(f'  {row["cycle"]}/{row["frame"]} {row["marker"]}: {status}')
    lines += ["ALIGNED" if r["aligned"] else "MISMATCH", r["scope"]]
    return "\n".join(lines)


def self_test():
    import unittest
    import tempfile
    class Score:
        def __init__(self, marks, start=0, stop=0.6, rate=44100, notes=()):
            self.data = {"rate":rate, "loop":[start,stop], "tracks":{"Bell":{}}}
            self.marks, self.notes = marks, notes
        def time(self, beat): return beat
        def timing(self):
            return {"notes":list(self.notes),
                    "markers":{k:{"seconds":v} for k,v in self.marks.items()}}
    class Tests(unittest.TestCase):
        def test_length_and_nonzero_start(self):
            r = audit([100,200], Score({"plink":1.4},1,1.6),2,
                      [{"cycle":2,"frame":2,"marker":"plink"}])
            self.assertTrue(r["aligned"])
            self.assertEqual(r["cues"][0]["visualSample"],17640)
        def test_missing_and_shifted(self):
            cues = [{"cycle":1,"frame":2,"marker":"p"},
                    {"cycle":2,"frame":1,"marker":"q"}]
            r = audit([100,200],Score({"p":.101}),2,cues)
            self.assertFalse(r["aligned"])
            self.assertEqual(r["cues"][0]["deltaSamples"],44)
            self.assertIsNone(r["cues"][1]["deltaSamples"])
        def test_rounding(self):
            self.assertEqual(visual_sample(5,44100),220)
            self.assertEqual(visual_sample(15,44100),662)
            r = audit([1,1,1,1,1,1,1,1,1,1],Score({},stop=.01),1,[])
            self.assertEqual(r["visualSamples"],441)
            self.assertNotEqual(r["visualSamples"],10*visual_sample(1,44100))
        def test_separate_absolute_rounding(self):
            r = audit([5],Score({},start=.001,stop=.006),1,[])
            self.assertEqual(r["scoreSamples"],221)
            self.assertEqual(r["lengthDeltaSamples"],1)
        def test_note_nearest_and_tie(self):
            s=Score({"p":.1},notes=[{"track":"Bell","seconds":.099},
                                     {"track":"Bell","seconds":.101}])
            r=audit([100,200],s,2,[{"cycle":1,"frame":2,"marker":"p","track":"Bell"}])
            self.assertEqual(r["cues"][0]["noteDeltaSamples"],-44)
            self.assertFalse(r["aligned"])
        def test_endpoint_outside_loop(self):
            r=audit([100],Score({"q":.6}),6,[{"cycle":6,"frame":1,"marker":"q"}])
            self.assertFalse(r["cues"][0]["markerInLoop"])
        def test_invalid(self):
            for d in [[],[0],[True],[1.5]]:
                with self.assertRaises(ValueError): audit(d,Score({}),1,[])
            for c in [{"cycle":0,"frame":1,"marker":"q"},
                      {"cycle":1,"frame":2,"marker":"q"},
                      {"cycle":1,"frame":1,"marker":"q","track":"Other"}]:
                with self.assertRaises(ValueError): audit([600],Score({}),1,[c])
        def test_wav_and_paint(self):
            with tempfile.TemporaryDirectory() as tmp:
                path=Path(tmp)/"paint.gpaint"
                with zipfile.ZipFile(path,"w") as z:
                    z.writestr("project.json",json.dumps({"version":2,
                                              "frames":[{"duration":100}]}))
                self.assertEqual(paint_durations(path),[100])
                path=Path(tmp)/"clip.wav"
                with wave.open(str(path),"wb") as w:
                    w.setparams((1,2,44100,0,"NONE","not compressed"))
                    w.writeframes(b"\0"*2*4410)
                self.assertTrue(audit([100],Score({},stop=.1),1,[],wav=path)["aligned"])
                self.assertFalse(audit([100],Score({},stop=.1),1,[],rate=24000,wav=path)["aligned"])
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(Tests))
    return not result.wasSuccessful()


def main():
    p=argparse.ArgumentParser(description=__doc__,
                              formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("paint",nargs="?");p.add_argument("score",nargs="?")
    p.add_argument("--studio-dir",type=Path);p.add_argument("--cycles",type=int,default=1)
    p.add_argument("--cue",action="append",default=[]);p.add_argument("--map",type=Path)
    p.add_argument("--wav",type=Path);p.add_argument("--rate",type=int)
    p.add_argument("--json",action="store_true");p.add_argument("--self-test",action="store_true")
    args=p.parse_args()
    if args.self_test: return int(self_test())
    if not (args.paint and args.score and args.studio_dir):
        p.error("paint, score and --studio-dir are required")
    try:
        if not (args.studio_dir/"studio.py").is_file():
            raise ValueError("--studio-dir must contain studio.py")
        sys.path.insert(0,str(args.studio_dir.resolve()))
        from studio import Project
        cues = json.loads(args.map.read_text()) if args.map else []
        if not isinstance(cues,list): raise ValueError("Cue map must be an array")
        cues += [cue_map_arg(s) for s in args.cue]
        result = audit(paint_durations(args.paint),Project.load(args.score),
                       args.cycles,cues,rate=args.rate,wav=args.wav)
        print(json.dumps(result,indent=2,allow_nan=False) if args.json else plain(result))
        return 0 if result["aligned"] else 1
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile, wave.Error) as exc:
        print(f"Cue Ledger: {exc}",file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
