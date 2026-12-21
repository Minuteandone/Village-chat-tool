"""Extract broad brightness from the ideal product of the two stripe sheets."""
import cmath
import math

N = 768

def spectrum(fixed, moving, s):
    samples = []
    for k in range(N):
        x = (k + .5) / N - .5
        a = .5 + .5 * math.cos(math.tau * fixed * x)
        b = .5 + .5 * math.cos(math.tau * moving * (x - s))
        samples.append((x, a * b))
    return [sum(v * cmath.exp(-1j * math.tau * j * x)
                for x, v in samples) / N for j in range(4)]

def close(a, b):
    assert abs(a - b) < 1e-12, (a, b)

if __name__ == '__main__':
    for fixed, moving in [(12, 13), (13, 12), (12, 14), (12, 12)]:
        gap = moving - fixed
        for step in range(-14, 15):
            s = step / 400
            dc, *waves = spectrum(fixed, moving, s)
            expected_dc = .25 if gap else .25 + .125 * math.cos(math.tau * moving * s)
            close(dc, expected_dc)
            for n, z in enumerate(waves, 1):
                expected = cmath.exp(-1j * math.tau * moving * s * (1 if gap > 0 else -1)) / 16 if n == abs(gap) else 0
                close(z, expected)
    print('All 116 settings match the measured broad-band count and phase or uniform brightness.')
