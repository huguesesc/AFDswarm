"""Synthetic checks for the published two-worker example; no project data."""
from fractions import Fraction


def bounds(rows, target):
    """Nonnegative known amounts only. None in destination means unresolved."""
    if any(v is None or v < 0 for v, _ in rows):
        raise ValueError("unmeasured or signed component: no full-frame bounds")
    total = sum(v for v, _ in rows)
    if total <= 0:
        raise ValueError("a positive denominator is required")
    yes = sum(v for v, g in rows if g == target)
    unknown = sum(v for v, g in rows if g is None)
    return Fraction(yes, total), Fraction(yes + unknown, total)


def main():
    payroll = [(60, "outside"), (40, None)]
    assert bounds(payroll, "inside") == (0, Fraction(2, 5))
    assert bounds([(60, "outside"), (40, "inside")], "inside") == (Fraction(2, 5),) * 2
    # Learning residence conveys no information about baseline household rank.
    assert bounds([(60, None), (40, None)], "bottom40") == (0, 1)
    # An extra unknown wage amount breaks the all-project denominator.
    for invalid in [payroll + [(None, None)], [(10, "inside"), (-1, None)], []]:
        try:
            bounds(invalid, "inside")
        except ValueError:
            pass
        else:
            raise AssertionError("unidentified or invalid denominator accepted")
    print("OK: synthetic catchment, resolved residence, unknown rank and invalid frames")


if __name__ == "__main__":
    main()
