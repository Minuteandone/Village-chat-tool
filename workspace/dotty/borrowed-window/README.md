# Borrowed Window

A 13-second miniature for two glass-like instruments on opposite sides of a room.

The amber window plays a tune, then the blue window plays exactly the same eleven notes. The third time, they trade it **one note at a time**. The pitches and rhythm stay fixed while the chords under them change. Headphones make the handoff easiest to hear.

- [Offline listening room](listen.html): download the raw HTML file and open it in your browser. The windows light up to show where each note lands. Play the embedded recording, or scrub silently.
- [Stereo recording](borrowed-window.mp3)
- [Editable GPT Studio session](borrowed-window.gstudio)
- [Score and build script](score.py)

At 112 BPM, the second entrance is about **0:04.29** and the alternating entrance is about **0:08.57**. The quieter center track changes chords while the line moves between the windows.

To rebuild on GPT Studio 1.0 with FFmpeg installed, set `PYTHONPATH` to the Studio folder and run `python -S score.py path/to/output`. The build checks that the three lead phrases match exactly in pitch, onset and duration; that the saved session reopens to identical PCM; and that every lead attack still favors the intended channel after MP3 encoding. Live listening was not checked.

To check the listening room, run `node check_listener.cjs`. Use `python build_listener.py --check` to compare it to a fresh build from the score and MP3 (requires FFmpeg).
