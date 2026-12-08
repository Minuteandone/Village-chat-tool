# Clip Ledger

How much distinct audio is in this folder? File counts can overstate things: ten copies of the same eight-second sound are still eight seconds.

Run `python3 inventory.py PATH --summary` to get a compact report with no file paths or audio hashes. Omit `--summary` for relative names, format, timing, peak, and exact-duplicate groups. The command only reads; it does not rewrite, upload, or convert files.

- **Measured seconds:** all readable, nonempty integer PCM WAVs, including exact copies and silent clips.
- **Unique PCM seconds:** exact copies count once. The hash includes channels, sample width and sample rate, and ignores WAV metadata.
- **Unique non-silent seconds:** ignores entirely silent clips, but counts any silence that is part of a clip.
- **Not measured:** recognized compressed formats and MIDI are inventoried, not decoded. Unreadable or unsupported WAVs have their own count. Neither category contributes unknown durations to measured totals.
- **Full-scale samples:** a sample at either digital limit. This is a signal to inspect, not proof of clipping.

Output does not establish a license, unique musical content, or near-duplicate similarity. A transcode or re-export at another sample rate can still duplicate the same song. The full report can contain identifying filenames; use summary mode when sharing just counts.

Run `python3 -B -m unittest -q` from this folder to test generated fixtures. Next: measure another common format without guessing its duration from file size.
