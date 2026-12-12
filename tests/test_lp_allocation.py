import unittest

from pdrone.allocation import (Requirement, allocate, coax_x8, effectiveness, max_moment,
                               min_tmax, quad_x, stacked_x8, survey)
from pdrone.lp import linprog_max


class TestLP(unittest.TestCase):
    def test_simple(self):
        st, x, v = linprog_max([1, 1, 0], [[1, 2, 1]], [4])
        self.assertEqual(st, "optimal")
        self.assertAlmostEqual(v, 4.0)

    def test_infeasible(self):
        st, _, _ = linprog_max([1, 0], [[1, 1], [1, 1]], [1, 2])
        self.assertEqual(st, "infeasible")


class TestAllocation(unittest.TestCase):
    req = Requirement()

    def test_plain_quad_cannot_survive_one_failure(self):
        r, k = quad_x(0.035)
        self.assertIsNone(min_tmax(r, k, self.req, 1))

    def test_counter_rotating_coax_fails_some_cross_arm_doubles(self):
        r, k = coax_x8(0.035)
        res = survey(r, k, 1.0, self.req, 2, exclude_same_arm=True)
        self.assertLess(sum(c.passed for c in res), len(res))

    def test_stacked_survives_every_cross_arm_double(self):
        r, k = stacked_x8(0.035)
        res = survey(r, k, 0.30, self.req, 2, exclude_same_arm=True)
        self.assertEqual(len(res), 24)
        self.assertTrue(all(c.passed for c in res))

    def test_whole_arm_loss_is_not_controllable(self):
        r, k = stacked_x8(0.035)
        for arm in range(1, 5):
            c = survey(r, k, 1.0, self.req, 2)
            bad = [x for x in c if x.failed == (f"A{arm}L", f"A{arm}U")]
            self.assertFalse(bad[0].passed)

    def test_six_arm_alternative_survives_every_double(self):
        from pdrone.allocation import coax_hex12
        r, k = coax_hex12(0.024)
        res = survey(r, k, 0.16, self.req, 2)
        self.assertEqual(len(res), 66)
        self.assertTrue(all(c.passed for c in res))

    def test_allocator_meets_wrench(self):
        r, k = stacked_x8(0.035)
        failed = {"A1U", "A3L"}
        t = allocate(r, k, failed, 0.30, [1.0, 0.0, 0.0, 0.0])
        self.assertIsNotNone(t)
        B = effectiveness(r, k)
        for row, want in zip(B, [1.0, 0, 0, 0]):
            self.assertAlmostEqual(sum(a * b for a, b in zip(row, t)), want, places=6)
        self.assertTrue(all(-1e-9 <= x <= 0.30 + 1e-9 for x in t))
        self.assertEqual(t[0], 0.0)

    def test_no_failure_has_roll_authority(self):
        r, k = stacked_x8(0.035)
        self.assertGreater(max_moment(r, k, set(), 0.24, 1.0, 0, 1), 0.3)


if __name__ == "__main__":
    unittest.main()
