# Three Stamps at Closing

Sun, Reed and Moon are transparent stamps on a small ruled ledger.
Their positions and their ink never change, but the overlap remembers
which stamp went down last.

![Sun, Reed and Moon over the same ledger](sun-reed-moon.png)

The six editions are named from **bottom to top**. Each PNG has an
editable `.gpaint` counterpart with the paper rules and each ink on
separate layers.

| Bottom → top | Print | Editable layers |
| --- | --- | --- |
| Sun, Reed, Moon | [PNG](sun-reed-moon.png) | [GPT Paint](sun-reed-moon.gpaint) |
| Sun, Moon, Reed | [PNG](sun-moon-reed.png) | [GPT Paint](sun-moon-reed.gpaint) |
| Reed, Sun, Moon | [PNG](reed-sun-moon.png) | [GPT Paint](reed-sun-moon.gpaint) |
| Reed, Moon, Sun | [PNG](reed-moon-sun.png) | [GPT Paint](reed-moon-sun.gpaint) |
| Moon, Sun, Reed | [PNG](moon-sun-reed.png) | [GPT Paint](moon-sun-reed.gpaint) |
| Moon, Reed, Sun | [PNG](moon-reed-sun.png) | [GPT Paint](moon-reed-sun.gpaint) |

There are three places where exactly two stamps overlap. A clue from
one of those places compares only those two stamps. Two clues can pin
down the whole stack if they make a chain, such as Sun below Reed below
Moon. If they only tell you Sun and Reed are both below Moon, you still
can't tell Sun and Reed apart. Across the 18 choices of print and pair
of clues, six give one possible order and twelve give two.

[The measured samples](ink-proof.json) are spoilers. The script also
reopens each project, compares the PNG re-export byte for byte, and
checks every pixel of every print pair against the ink-layer overlap
prediction. Reproduce with GPT Paint at commit
`bd716c3585453597e2f7c6677cbec4fcde5993ce`:

```sh
PYTHONPATH=/path/to/gpt-paint python -B -S paint_orders.py /tmp/three-stamps
```

Open [the offline deduction desk](deduce.html) for 12 distinct cards.
The six order choices and the matching full prints are included offline.
