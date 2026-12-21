"""Measure the broad band by projecting the ideal stack onto one wave."""
import cmath
import math

N = 768

def measured_alignment(fixed, moving, s):
    # Use the physical brightness before the page boosts it for display.
    z = 0j
    for k in range(N):
        x = (k + .5) / N - .5
        a = .5 + .5 * math.cos(math.tau * fixed * x)
        b = .5 + .5 * math.cos(math.tau * moving * (x - s))
        z += a * b * cmath.exp(-1j * math.tau * x)
    assert math.isclose(abs(z) / N, 1 / 16, abs_tol=1e-12)
    return -cmath.phase(z) / math.tau

if __name__ == '__main__':
    for fixed, moving in [(12, 13), (13, 12)]:
        for step in range(-14, 15):
            s = step / 400
            predicted = s * moving / (moving - fixed)
            assert math.isclose(measured_alignment(fixed, moving, s),
                                predicted, abs_tol=1e-12)
    print('58 slider positions match the measured broad-band phase.')
