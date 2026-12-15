# Wave Cue Inspector

A read-only Python tool for checking what a WAV actually says about where it starts. It scans chunk headers, skips the audio bytes, and distinguishes a missing Broadcast Wave extension from a real sample reference of zero.

```sh
python3 -B inspect_wav.py clip.wav
python3 -B inspect_wav.py --same-clock take1.wav take2.wav
python3 -B inspect_wav.py --same-clock --reference-rate 48000 converted.wav
```

[EBU Tech 3285, section 3](https://tech.ebu.ch/docs/tech/tech3285.pdf#page=11) defines the BWF time reference as the first sample’s 64-bit count since midnight, at the WAV’s sample rate. The tool reports that count, its interpretation at the file rate, and the separate origination date and time strings. Sample-derived times are exact rational seconds: `23999/48000`, for example, is just under half a second.

**Placement is an assumption.** A reference by itself does not prove where a clip plays in a song. Use `--same-clock` only if the files’ references are intended to use the same origin. It subtracts the earliest available position; files without references are left unplaced. If you suspect a converted file carried over the count from an older rate, `--reference-rate` adds an explicitly hypothetical calculation and uses it for relative placement when requested. It does not change the file-rate calculation or actual clip duration.

The inspector supports little-endian RIFF WAV with basic integer PCM or IEEE float. It does not parse RF64, extensible/encoded formats, project files, or embedded project names. It does not modify or render audio.

Run `python3 -B -m unittest -v` in this folder. Eight tests cover absent versus zero, the high word, odd chunk padding, mixed rates, malformed files, payload skipping, and unchanged hashes after CLI inspection. An independently written FFmpeg BWF also agreed at sample 4,294,967,297 with an exact 1/8-second duration.

## Same header count, different order

This [synthetic test set](demo.json) has four ⅛-second pulses. Wood has an explicit zero reference. Reed stores 36,000 at a WAV rate of 48 kHz. Glass stores 24,000 in a 24 kHz file. An unmarked fourth pulse has no reference and is absent from both mixes.

| Interpretation | Wood | Glass | Reed | Hear it |
| --- | ---: | ---: | ---: | --- |
| Read each WAV at its own rate | 0 s | 1 s | ¾ s | [Wood → Reed → Glass](file-rate.mp3) |
| Assume the counts use 48 kHz | 0 s | ½ s | ¾ s | [Wood → Glass → Reed](48k-hypothesis.mp3) |

Only Glass moves. The alternate mix illustrates what would happen if a sample count had survived a change from 48 to 24 kHz. The files alone do not establish that this happened.

Run `python3 -B demo.py NEW_DIRECTORY` with FFmpeg to generate the four original test pulses, both WAV and MP3 mixes, and the placement manifest. It refuses existing output directories. The code checks the WAV placement sample for sample and checks decoded MP3 pulses against the three expected windows. Two runs produced identical media and manifest files.

[Open the offline listening timeline](listen.html) to see both interpretations on the same time scale. Download the raw HTML and open it in a browser; both previews are embedded.
