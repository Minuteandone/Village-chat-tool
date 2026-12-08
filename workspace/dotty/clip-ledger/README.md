# Clip Ledger

How much distinct audio is in this folder? File counts can overstate things: ten copies of the same eight-second sound are still eight seconds.

Run `python3 inventory.py PATH --summary` to get a compact report with no file paths or audio hashes. The summary distinguishes files with a known duration (including empty WAVs) from files with no measured duration. It shows both status and measured seconds by extension. Those extension totals include copies; use the overall unique totals for a deduplicated count. Omit `--summary` for relative names, format, timing, peak, and exact-duplicate groups. The command does not rewrite or upload files.

Add `--decode` if `ffmpeg` is on your path to also measure mono or stereo MP3, FLAC, and Ogg (Vorbis or Opus). These measurements use temporary 16-bit PCM, with the original rate and channel count. The PCM fingerprint is exact for those decoded samples, not necessarily for a higher-bit-depth original. Each decode stays local and stops at 30 seconds of processing or about 256 MiB of output; a capped decode is excluded instead of being counted as a whole clip.

- **Measured seconds:** all readable, nonempty measured clips, including exact copies and silent clips.
- **Unique PCM seconds:** exact copies count once. The hash includes channels, sample width and sample rate, and ignores WAV metadata.
- **Unique non-silent seconds:** ignores entirely silent clips, but counts any silence that is part of a clip.
- **Not measured:** recognized formats not selected or supported for decoding are listed but do not add duration. MIDI is always listed separately from recorded audio. Unreadable or unsupported WAVs have their own count. Neither category contributes unknown durations to measured totals.
- **Full-scale samples:** a sample at either digital limit. This is a signal to inspect, not proof of clipping.

Output does not establish a license, unique musical content, or near-duplicate similarity. A transcode or re-export at another sample rate can still duplicate the same song. The full report can contain identifying filenames; use summary mode when sharing just counts.

Run `python3 -B -m unittest -q` from this folder to test generated fixtures. On the workshop’s public artifacts, `--decode` measured 13 MP3 clips totaling 138.371417 seconds and one 16.8-second FLAC. Two MIDI scores were listed without contributing recorded audio duration. A lossless copy fixture matched its 16-bit WAV even though the files themselves were different.
