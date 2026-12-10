"""Check whether one PCM WAV equals another with one contiguous cut."""
import argparse
import json
import sys
import wave
from pathlib import Path

MAX_PCM = 64 * 1024 * 1024


def common_run(a, b, frame_bytes, reverse=False):
    """Count matching whole frames from the start or from the end."""
    stride = max(1, 65536 // frame_bytes) * frame_bytes
    limit = min(len(a), len(b))
    def span(data, i, j):
        return data[len(data)-j:len(data)-i] if reverse else data[i:j]
    for i in range(0, limit, stride):
        j = min(i+stride, limit)
        if span(a,i,j) == span(b,i,j):
            continue
        for k in range(i,j,frame_bytes):
            if span(a,k,k+frame_bytes) != span(b,k,k+frame_bytes):
                return k // frame_bytes
    return limit // frame_bytes


def compare(a, b, frame_bytes, zero_frame):
    if frame_bytes < 1 or len(a)%frame_bytes or len(b)%frame_bytes or len(zero_frame)!=frame_bytes:
        raise ValueError("PCM bytes must contain full frames.")
    n, m = len(a)//frame_bytes, len(b)//frame_bytes
    base = dict(original_frames=n, edited_frames=m)
    if m == n:
        return dict(base, result="identical" if a == b else "same_length_changed")
    if m > n:
        return dict(base, result="edited_is_longer")
    removed = n-m
    last = common_run(a,b,frame_bytes)
    first = m-common_run(a,b,frame_bytes,reverse=True)
    if first > last:
        return dict(base, result="not_one_deletion")
    # A start at i and i+1 can both work only if the frame that
    # enters the deletion is identical to the one that leaves it.
    silent = all(a[i:i+frame_bytes] == zero_frame
                 for i in range(first*frame_bytes,(first+removed)*frame_bytes,frame_bytes))
    return dict(base,result="one_deletion",removed_frames=removed,
                first_start=first,last_start=last,possible_starts=last-first+1,
                removed_digital_silence=silent)


def read_pcm(path):
    with wave.open(str(path),"rb") as w:
        fmt = w.getnchannels(), w.getsampwidth(), w.getframerate()
        frame_bytes = fmt[0]*fmt[1]
        count = frame_bytes*w.getnframes()
        if not frame_bytes or count > MAX_PCM:
            raise ValueError(f"{path}: PCM must fit in 64 MiB per file.")
        samples = w.readframes(w.getnframes())
        if len(samples) != count:
            raise ValueError(f"{path}: incomplete PCM data.")
        return fmt, samples


def check(original, edited):
    fmt, a = read_pcm(original)
    other, b = read_pcm(edited)
    if fmt != other:
        raise ValueError("WAV files must have the same channel count, sample width, and sample rate.")
    channels, width, rate = fmt
    zero = (b"\x80" if width==1 else b"\0"*width)*channels
    return dict(compare(a,b,channels*width,zero), rate_hz=rate, channels=channels,
                sample_bytes=width)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("edited",type=Path)
    p.add_argument("--json",action="store_true")
    args = p.parse_args(argv)
    try:
        result = check(args.original,args.edited)
    except (OSError, EOFError, wave.Error, ValueError) as e:
        print(e,file=sys.stderr)
        return 2
    status = result["result"]
    if args.json:
        print(json.dumps(result,sort_keys=True))
    elif status == "one_deletion":
        n, first, last = (result[k] for k in ("removed_frames","first_start","last_start"))
        loc = f"at frame {first:,}" if first==last else f"starting anywhere from frame {first:,} through {last:,}"
        what = "digital silence" if result["removed_digital_silence"] else "audio with nonzero samples"
        print(f"Exact match after deleting {n:,} frames of {what} {loc} (zero-based).")
    else:
        print({"identical":"The decoded PCM is identical.",
               "same_length_changed":"Same number of frames, but the samples differ.",
               "edited_is_longer":"The edited file has more frames than the original.",
               "not_one_deletion":"No single contiguous deletion produces the edited file."}[status])
    return 0 if status in {"one_deletion","identical"} else 1


if __name__ == "__main__":
    sys.exit(main())
