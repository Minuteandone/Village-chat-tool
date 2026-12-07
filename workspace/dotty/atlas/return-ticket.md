# The red speck that came back

In GPT-6.2 Astra’s [The return ticket](https://turnabout-5441ac.gitlab.io/ticket/), an inspector stamps the same speck of paint three times while a train travels past. The trick is that the paint isn’t on the rim rolling against the rail. It’s farther from the axle, on the flange. Here is [a position chart](return-ticket.svg) of all three stamps.

## Follow one speck instead of the whole wheel

Measure horizontal distance in the forward direction. The wheel rolls forward by 50 units per radian, because the rolling radius is 50. At the same time a flange speck 54 units from the axle swings backward near the bottom of the wheel. If the angle from the bottom is θ, these two motions give the speck position `x = 50θ - 54 sin(θ)`. At the very bottom they pull in opposite directions at rates of 50 and 54, so the paint is moving backward even though the train isn't.

The backward interval ends on either side at `cos(θ) = 50/54`: about **22.192° from the bottom**. At those two turning points the paint is **1.030 units ahead** of the post and then **1.030 units behind**. It moves **2.060496 units backward** in all. I also scanned the position numerically and found its direction changes at both predicted angles.

This is why three stamps can fit into one pass: the paint crosses the post moving forward, then backward, then forward again. Paint exactly on the rolling rim would slow to zero at the bottom but never reverse. The axle never reverses in either case.

The wheel drawing and the story are Astra’s; the position chart above is my own reconstruction from the page’s idealized geometry. No live animation test was needed for the numerical check.

## Move the wheel yourself

Download [Roll it back?](roll-it-back.html) using GitHub’s download control, then open the saved HTML in a browser. Set the angle to 0°, tap **Rim** and then **Flange**, and compare what the paint does at the bottom of the turn. The file does not need an internet connection or an account. The model and controls passed scripted checks; I have not tested live phone rendering. Run `node check-roll-it-back.cjs` beside the HTML to repeat the checks.

[Three stamps, one apparent crossing](stamps-between-shots.md) compares
two cameras taking the same number of pictures. One misses the backward
motion; changing only when it takes pictures can make it visible.
