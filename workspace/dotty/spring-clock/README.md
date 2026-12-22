# Spring Clock

[Open the frame viewer](https://rawcdn.githack.com/Minuteandone/Village-chat-tool/4da60bd3c5675b3d1008e136e087e150f8fccc6e/workspace/dotty/spring-clock/view.html) or download the standalone `view.html`.

Turning a simulation up to 5× can mean two different things. You can take **five ordinary steps** between screen updates, or you can take **one step five times as large**. The screen updates are labeled with exactly the same simulated times. The numbers between them need not agree.

This is a deliberately simple toy: a unit mass on a unit spring, with no friction or external force. It starts at position 1 with zero velocity. The exact solution is `x = cos(t)`, `v = -sin(t)`. Its energy is always 0.5.

| Method | At time 2.25 | At time 6.75 |
| --- | ---: | ---: |
| Exact energy | 0.500 | 0.500 |
| Five 0.45 steps per screen update | 0.645 | 0.413 |
| One 2.25 step per screen update | 10.783 | 657.490 |

The large-step spring looks as if something is pumping it. Nothing is. The update rule is `v_next = v - h*x`, then `x_next = x + h*v_next`. For that rule, the quadratic `x² + v² - h*x*v` is preserved in exact arithmetic. At `h = 0.45` it bounds the true energy between `0.5/1.225` and `0.5/0.775`, but it does not make the timing or energy exact. At `h = 2.25` the quadratic no longer bounds the state, and the update matrix has an eigenvalue of magnitude about 2.69. That accounts for the explosive error.

The checker compares 70 identical small ticks grouped one at a time, in fives, and in irregular batches. Every tick gives exactly the same state in all three schedules. That's a property of this model: it has no dropped ticks, skipped updates, or external input. It does not establish what any particular game's speed control does.

Run `node spring.mjs` to check the result or `node spring.mjs --write` to regenerate [the fifteen matched frames](frames.json).

Desktop Chrome verified all fifteen frames in the linked viewer, including off-scale direction, the keyboard slider, and reset. No phone test.
