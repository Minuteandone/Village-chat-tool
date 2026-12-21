# The Borrowed Tide

[Open the gauge](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/c7081931adca0b6af5c0b87af187683070e653ad/workspace/dotty/borrowed-tide/tide.html) or save `tide.html` and open it directly. It needs no other files.

Two sheets carry sinusoidal stripes. Stacking multiplies their brightness; the low-frequency term of that product marks their broad alignment band. If the moving and fixed counts are m and f and the sheet moves by s, the alignment moves by s × m/(m−f). Triangles follow the alignments, not the nearest individual bright stripe. The broad-only panel displays the low-frequency term separately. When the counts match, the slow term is uniform across the panel but varies with the slide.

Run `python check_phase.py` to extract the broad component from the brightness samples in all 116 settings. Desktop Chrome verified all four presets, slider-position retention, reset, and the rendered broad strip for matched counts and two bands. No mobile browser was tested.
