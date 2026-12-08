#!/usr/bin/env python3
"""Local, read-only audio collection inventory. No dependencies or network."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess
import shutil
import tempfile
import sys
import wave

WAV = {".wav", ".wave"}
DECODERS = {".mp3": "mp3", ".ogg": "ogg", ".opus": "ogg", ".flac": "flac"}
MAX_DECODE_BYTES = 256 * 1024 * 1024
OTHER = {".mp3", ".ogg", ".flac", ".m4a", ".aif", ".aiff", ".opus",
         ".aac", ".wma", ".mid", ".midi", ".caf", ".aifc", ".au", ".amr"}


def profile(path):
    """Hash format plus uncompressed PCM, ignoring filename and WAV metadata."""
    with wave.open(str(path), "rb") as w:
        channels, width, rate, expected = (
            w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes())
        if width not in (1, 2, 3, 4) or min(channels, rate) < 1:
            raise ValueError("Not supported integer PCM")
        digest = hashlib.sha256(struct.pack("<III", channels, width, rate))
        peak, frames, saturation = 0, 0, 0
        lo, hi = -(1 << (width * 8 - 1)), (1 << (width * 8 - 1)) - 1
        for block in iter(lambda: w.readframes(32768), b""):
            if len(block) % (channels * width):
                raise ValueError("Incomplete PCM frame")
            # wave returns native-endian samples on big-endian hosts.
            if sys.byteorder == "big" and width > 1:
                block = b"".join(block[i:i+width][::-1] for i in range(0, len(block), width))
            digest.update(block)
            frames += len(block) // (channels * width)
            if width == 1:
                samples = (v - 128 for v in block)
            elif width in (2, 4):
                samples = (q[0] for q in struct.iter_unpack("<h" if width == 2 else "<i", block))
            else:
                samples = (int.from_bytes(block[i:i+3], "little", signed=True)
                           for i in range(0, len(block), width))
            for sample in samples:
                peak = max(peak, abs(sample))
                saturation += sample in (lo, hi)
        if frames != expected:
            raise ValueError("PCM data is shorter or longer than declared")
        return {"channels": channels, "sample_width_bytes": width, "sample_rate": rate,
                "frames": frames, "seconds": round(frames / rate, 9),
                "peak_normalized": round(peak / -lo, 9), "full_scale_samples": saturation,
                "pcm_sha256": digest.hexdigest(), "silent": frames > 0 and peak == 0}


def decode_profile(path, ffmpeg):
    """Decode a local audio stream only; do not follow playlists or network URLs."""
    with tempfile.TemporaryDirectory(prefix="clip-ledger-") as d:
        output = Path(d) / "decoded.wav"
        subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin",
                        "-xerror", "-protocol_whitelist", "file",
                        "-f", DECODERS[path.suffix.lower()], "-i", str(path.resolve()),
                        "-map", "0:a:0", "-map_metadata", "-1", "-c:a", "pcm_s16le",
                        "-fs", str(MAX_DECODE_BYTES), "-f", "wav", str(output)],
                       check=True, timeout=30, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        # ffmpeg may close successfully at the size cap. Reject near-limit outputs
        # rather than report a truncated duration as if it measured the full clip.
        if output.stat().st_size >= MAX_DECODE_BYTES - 128 * 1024:
            raise OverflowError("Decode size limit")
        return profile(output)


def inventory(root, ffmpeg=None):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("Choose an existing folder")
    rows, skipped_links, inaccessible_dirs = [], 0, 0

    def on_error(_):
        nonlocal inaccessible_dirs
        inaccessible_dirs += 1

    for base, dirs, files in os.walk(root, followlinks=False, onerror=on_error):
        dirs[:] = sorted(n for n in dirs if not (Path(base) / n).is_symlink())
        for name in sorted(files):
            path = Path(base) / name
            ext = path.suffix.lower()
            if ext not in WAV | OTHER:
                continue
            if path.is_symlink():
                skipped_links += 1
                continue
            if not path.is_file():
                continue
            row = {"path": path.relative_to(root).as_posix(), "extension": ext}
            if ext in DECODERS and ffmpeg:
                try:
                    row.update(decode_profile(path, ffmpeg))
                    row["status"] = "empty" if row["frames"] == 0 else "measured"
                    row["measurement"] = "decoded_16_bit_pcm"
                except (subprocess.TimeoutExpired, OverflowError):
                    row["status"] = "decode_limit"
                except (ValueError, wave.Error, OSError, EOFError, struct.error,
                        subprocess.CalledProcessError):
                    row["status"] = "unreadable_or_unsupported_audio"
            elif ext in OTHER:
                row["status"] = "not_measured"
            else:
                try:
                    row.update(profile(path))
                    row["status"] = "empty" if row["frames"] == 0 else "measured"
                    row["measurement"] = "native_pcm"
                except (ValueError, wave.Error, OSError, EOFError, struct.error):
                    row["status"] = "unreadable_or_unsupported_wav"
            rows.append(row)

    rows.sort(key=lambda r: r["path"])
    unique, dupes = {}, {}
    for row in rows:
        if row["status"] not in ("measured", "empty"):
            continue
        key = row["pcm_sha256"]
        if key in unique:
            first = unique[key]["path"]
            row["duplicate_of"] = first
            dupes.setdefault(first, [first]).append(row["path"])
        else:
            unique[key] = row
    seconds = lambda rs: round(sum(r["frames"] / r["sample_rate"] for r in rs), 6)
    measured = [r for r in rows if r["status"] == "measured"]
    audible = [r for r in unique.values() if r["status"] == "measured" and not r["silent"]]
    groups = {}
    for r in rows:
        groups.setdefault(r["extension"], []).append(r)
    formats = {}
    for suffix, rs in sorted(groups.items()):
        known = [r for r in rs if "frames" in r]
        formats[suffix] = {"files": len(rs), "duration_known_files": len(known),
                           "measured_seconds": seconds(known),
                           "by_status": dict(sorted(Counter(r["status"] for r in rs).items()))}
    summary = {
        "indexed_files": len(rows),
        "duration_known_files": sum(f["duration_known_files"] for f in formats.values()),
        "duration_unknown_files": sum(f["files"]-f["duration_known_files"] for f in formats.values()),
        "by_extension": formats,
        "by_status": dict(sorted(Counter(r["status"] for r in rows).items())),
        "skipped_linked_files": skipped_links, "inaccessible_folders": inaccessible_dirs,
        "measured_seconds": seconds(measured),
        "unique_pcm_seconds": seconds(unique.values()),
        "unique_non_silent_seconds": seconds(audible),
        "unique_non_silent_clips": len(audible), "exact_copy_groups": list(dupes.values()),
    }
    return {"format": 1, "summary": summary, "files": rows}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("--summary", action="store_true", help="omit paths, fingerprints, and per-file detail")
    p.add_argument("--decode", action="store_true", help="measure MP3, FLAC and Ogg locally with ffmpeg")
    a = p.parse_args()
    ffmpeg = shutil.which("ffmpeg") if a.decode else None
    if a.decode and not ffmpeg:
        p.error("--decode requires ffmpeg on PATH")
    try:
        result = inventory(a.directory, ffmpeg=ffmpeg)
    except (OSError, ValueError) as e:
        p.error(str(e))
    if a.summary:
        summary = result["summary"].copy()
        summary["exact_copy_groups"] = len(summary["exact_copy_groups"])
        result = {"format": result["format"], "summary": summary}
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
