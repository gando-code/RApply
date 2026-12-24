"""Independent finite completion oracle and boundary checks for synthetic rates."""

import unittest
from fractions import Fraction
from itertools import product

from rapply.outcome_contrast import MAX_TOTAL, BinaryCohort, OutcomeContrast, outcome_contrast


class OutcomeContrastTests(unittest.TestCase):
    def test_exhaustive_binary_completion_oracle(self):
        # Enumerate actual missing-bit assignments rather than using rate_bounds.
        cases = [
            (n, o, s, [s + sum(bits) for bits in product((0, 1), repeat=n - o)])
            for n in range(1, 6)
            for o in range(n + 1)
            for s in range(o + 1)
        ]
        self.assertEqual(len(cases), 55)
        for n, o, s, completions in cases:
            for m, p, t, other_completions in cases:
                with self.subTest(first=(n, o, s), second=(m, p, t)):
                    numerators = [a * m - b * n for a, b in product(completions, other_completions)]
                    if all(x > 0 for x in numerators):
                        expected_direction = "strictly_higher"
                    elif all(x < 0 for x in numerators):
                        expected_direction = "strictly_lower"
                    elif all(x == 0 for x in numerators):
                        expected_direction = "equal"
                    else:
                        expected_direction = "indeterminate"
                    actual = outcome_contrast(BinaryCohort(n, o, s), BinaryCohort(m, p, t))
                    self.assertEqual(
                        actual,
                        OutcomeContrast(
                            Fraction(min(numerators), n * m),
                            Fraction(max(numerators), n * m),
                            expected_direction,
                        ),
                    )

    def test_complete_and_missing(self):
        self.assertEqual(
            outcome_contrast(BinaryCohort(3, 3, 2), BinaryCohort(3, 3, 1)),
            OutcomeContrast(Fraction(1, 3), Fraction(1, 3), "strictly_higher"),
        )
        self.assertEqual(
            outcome_contrast(BinaryCohort(3, 0, 0), BinaryCohort(5, 0, 0)),
            OutcomeContrast(Fraction(-1), Fraction(1), "indeterminate"),
        )
        self.assertEqual(
            outcome_contrast(BinaryCohort(2, 2, 1), BinaryCohort(4, 4, 2)),
            OutcomeContrast(Fraction(0), Fraction(0), "equal"),
        )

    def test_observed_rate_can_mislead(self):
        # 9/10 observed vs 40/100 observed; full-cohort contrast can reverse.
        a, b = BinaryCohort(100, 10, 9), BinaryCohort(100, 100, 40)
        self.assertEqual(
            outcome_contrast(a, b),
            OutcomeContrast(Fraction(-31, 100), Fraction(59, 100), "indeterminate"),
        )
        self.assertEqual(
            outcome_contrast(b, a),
            OutcomeContrast(Fraction(-59, 100), Fraction(31, 100), "indeterminate"),
        )

    def test_touching_zero_not_strict(self):
        a, b = BinaryCohort(2, 1, 1), BinaryCohort(2, 2, 1)
        self.assertEqual(
            outcome_contrast(a, b),
            OutcomeContrast(Fraction(0), Fraction(1, 2), "indeterminate"),
        )
        self.assertEqual(
            outcome_contrast(b, a),
            OutcomeContrast(Fraction(-1, 2), Fraction(0), "indeterminate"),
        )

    def test_invalid_counts(self):
        for values in [
            (0, 0, 0),
            (MAX_TOTAL + 1, 0, 0),
            (3, -1, 0),
            (3, 4, 0),
            (3, 1, 2),
            (3, 1, -1),
        ]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                BinaryCohort(*values)
        for values in [(True, 1, 1), (3, False, 0), (3, 1, True), (3.0, 1, 1), (3, "1", 0)]:
            with self.subTest(values=values), self.assertRaises(TypeError):
                BinaryCohort(*values)

    def test_large_exact_rational_difference(self):
        n, m = MAX_TOTAL, MAX_TOTAL - 1
        forward = outcome_contrast(BinaryCohort(n, n, n - 1), BinaryCohort(m, m, m - 1))
        reverse = outcome_contrast(BinaryCohort(m, m, m - 1), BinaryCohort(n, n, n - 1))
        self.assertEqual(
            forward, OutcomeContrast(Fraction(1, n * m), Fraction(1, n * m), "strictly_higher")
        )
        self.assertEqual(
            reverse, OutcomeContrast(Fraction(-1, n * m), Fraction(-1, n * m), "strictly_lower")
        )


if __name__ == "__main__":
    unittest.main()
