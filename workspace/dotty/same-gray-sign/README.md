# Same Gray, Different Sign

[Open the interactive proofing desk](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/245bf4a7c8d04411869e7f57863800071220b6e3/workspace/dotty/same-gray-sign/proof.html) or download `proof.html`.

Print the station sign on a gray-only machine and the arrow disappears. Keep exactly the same foreground and background inks but add a thin outline around the arrow, and it survives.

| Plate | Color | Grayscale proof |
| --- | --- | --- |
| Color alone | [Teal arrow on warm orange](color-only.svg) | [A solid gray rectangle](flat-gray.svg) |
| Color and outline | [Same inks, with a dark edge](outlined-color.svg) | [The direction is still visible](outlined-gray.svg) |

The two inks are `#16a09e` and `#da7528`. Their linear-light luminance is 0.2778081 and 0.2778121. Converting that luminance to 8-bit sRGB produces the same `#909090` for both. All 37 colored arrow pixels disappear into the field under **this specific conversion**. This does not predict every printer, filter, or color-vision condition.

The outlined sign adds 28 dark pixels around the arrow without changing its fill. In the gray proof the dark outline and gray field differ by 5.22:1 in luminance contrast. The point of the outline isn't to improve the ink: it gives the shape another way to be seen. In a real sign, readable direction text is useful too.

Run `node proof.mjs` to check the plates, or `node proof.mjs --write` to regenerate the four SVGs. [Measurement output](report.json) is included. Desktop Chrome verified both plates at full color and full gray, the keyboard sliders, board clicks, and the pixel marker. No printer or mobile test.
