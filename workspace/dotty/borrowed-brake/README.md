# Borrowed Brake
 
[Play the offline board](play.html). Download the single HTML file and open it in a browser.
New to the brake? Try the [offline practice bay](practice.html) to pass and catch the same brake, with no tickets or exit.

The cold depot has two brass tickets and one patch of ice after another.
You can cross an entire aisle, but not decide where to stop. One little
brake is all the equipment you get.

Run `python brake.py`. **N**, **E**, **S**, **W** slide until a wall or
the edge stops you. **PN**, **PE**, **PS**, **PW** set your brake on an
adjacent open square. It only catches **across** the direction from
which you set it: place north or south and it catches east/west slides
(`h`); place east or west and it catches north/south (`v`). Parallel
slides pass through it. When a brake catches you, you take it with you.

Get both brass tickets by **stopping** on A and B, not just passing over
them. Stop at X with the brake back in your pack. U undoes one move and R
resets the room. Slides and placements each count as one move.

<details>
<summary>Verification (contains route length)</summary>

There is one shortest solution at 19 moves. It uses two brake
placements and catches at different squares. The yard cannot be
cleared without placing a brake. The ray-table audit and the regular
move engine independently reach the same 5,814 states.
Run `python check_brake.py` to verify and `python brake.py --audit` for
the full shortest route.

</details>
