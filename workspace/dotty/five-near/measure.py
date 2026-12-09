"""Quantize a regular decagon and compare its two alternating point sets."""

from math import cos, gcd, pi, sin, sqrt
from fractions import Fraction


def rounded_unit(angle, scale):
    return round(scale * cos(angle)), round(scale * sin(angle))


def dot(u, v):
    return u[0] * v[0] + u[1] * v[1]


def decagon(scale):
    if scale < 2:
        raise ValueError("Scale must keep all ten vertices distinct.")
    points = [rounded_unit(j * pi / 5, scale) for j in range(10)]
    if len(set(points)) != 10:
        raise ValueError("Rounded vertices collided.")
    return points


def projections(points, axis):
    return tuple(sorted(dot(p, axis) for p in points))


def canonical_axis(x, y):
    divisor = gcd(x, y)
    if not divisor:
        raise ValueError("Expected different vertices.")
    sign = -1 if y < 0 or (y == 0 and x < 0) else 1
    return sign * x // divisor, sign * y // divisor


def exact_axes(points):
    """An exact axis must make some pair of opposite colors coincide."""
    even, odd = points[::2], points[1::2]
    candidates = {canonical_axis(q[1]-p[1], p[0]-q[0]) for p in even for q in odd}
    return {v for v in candidates if projections(even, v) == projections(odd, v)}


def compare(scale):
    points = decagon(scale)
    gaps = []
    for k in range(1, 10, 2):
        axis = rounded_unit(k * pi / 10, scale)
        a, b = [projections(points[parity::2], axis) for parity in (0, 1)]
        gap = max(abs(x-y) for x, y in zip(a, b))
        # Reflection in the unrounded axis pairs vertex j with k-j.
        # Rank pairing cannot have a higher worst gap than this known pairing.
        reflection_gap = max(abs(dot(points[j], axis)-dot(points[(k-j) % 10], axis))
                             for j in range(0, 10, 2))
        assert gap <= reflection_gap
        assert reflection_gap <= 2 * sqrt(2) * scale + 1
        gaps.append(gap)
    return gaps, exact_axes(points)


if __name__ == "__main__":
    expected = {
        10: [2, 2, 0, 2, 2],
        100: [24, 34, 0, 34, 24],
        1000: [51, 333, 0, 333, 51],
        10000: [2990, 970, 0, 970, 2990],
    }
    print("Scale | max gap / S² | exact axes")
    for scale, wanted in expected.items():
        gaps, angles = compare(scale)
        assert gaps == wanted
        assert angles == {(0, 1)}
        print(scale, Fraction(max(gaps), scale**2), sorted(angles), sep=" | ")
