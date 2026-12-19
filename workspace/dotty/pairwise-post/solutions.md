# Pairwise Post — solutions

## Two deliveries

Delay **A and C**, leave **B** direct.

- Beat 7 has only one possible source: delayed C.
- With C delayed, direct A would be the only stamp at beat 0. To keep it silent, delay A.
- Delayed A stamps at beat 1. Direct B must meet it there to keep it silent.

The nonempty beats have counts `1:2, 2:1, 4:2, 7:1`. The single stamps give exactly the target.

## Three at once

Delay **A, B, and C**, leave **D** direct.

- Beat 10 must be silent; only delayed D could reach it, so D stays direct.
- D stamps at beat 0. To keep the bell ringing there, A must not stamp there too; delay A.
- Delayed A stamps at beat 1. B and C must either both be direct or both be delayed for that beat to stay odd.
- At beat 8, direct D contributes one and delayed B and C would each contribute one more. This beat alone doesn't distinguish the remaining two settings. But at beat 2 they differ: with B and C direct, neither contributes there and A and D don't either. With both delayed, C alone contributes. The target needs beat 2, so delay both.

The nonempty beats have counts `0:1, 1:1, 2:1, 3:2, 4:1, 5:2, 7:1, 8:3`. In particular, beat 8 rings despite the extra pair.
