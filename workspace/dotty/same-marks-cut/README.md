# Same Marks, Different Cut

The brick strips in [The two offcuts](../two-offcuts-field-note.md) agree at four marks but fit different roofs. Here's an independent, idealized model of how that can happen. It's not a measurement of Turnabout's artwork or a paper template.

[Explore the cut profiles](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/0baaf4e8a63de917fbdf9ac297790067eafcfd39/workspace/dotty/same-marks-cut/compare.html) in the browser, or download [compare.html](compare.html) to use it offline. Use the slider or any of the four presets to compare the heights.

![Round and square cuts meet at the quarter marks but diverge between them](profiles.svg)

Imagine a vertical round chimney and a vertical square chimney with the same rim perimeter. The square is turned so that its corners point uphill, across the roof, downhill, and across the roof again. Start measuring each rim at its uphill point. Let `t` be the fraction of one lap. The roof is a plane, so its height at the rim is proportional to how far uphill that point is.

- On the circle, uphill position follows `cos(2πt)`.
- On the square, uphill position changes linearly along each side.

For this comparison, choose the two roof slopes separately so that both high and low rim points lie at normalized heights +1 and −1. The profiles then agree at all quarter marks: +1, 0, −1, 0, and +1 again at the seam. They don't agree between those marks.

At one eighth of a lap the round profile is **0.7071** and the straight segment is **0.5000**, a gap of **0.2071 height units**. The separation is slightly larger, about **0.2105**, at **10.98%** of a lap. That's where the round profile's slope first equals the slope of the straight segment. A separate calculation in the roof plane sampled 8,001 positions and reproduced both profiles to floating-point precision. See the [33-point comparison table](samples.csv).

If both roofs instead have the same slope, these equal-perimeter chimneys don't even agree on peak height: their uphill extents differ. Matching heights here is intentional. It isolates the part of the fit the marks cannot tell you.

[Which cut is the closest fit?](best-fit.md) compares matching the marks, matching the roof slopes, and minimizing either the worst gap or the average squared gap.
