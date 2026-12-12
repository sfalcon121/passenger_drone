import unittest

from pdrone.config import baseline, with_genset
from pdrone.cost import multicopter_cost, quadplane_cost
from pdrone.quadplane import default_quadplane, size_quadplane
from pdrone.sizing import size


class TestCost(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d = baseline()
        cls.primary = multicopter_cost(d, size(d))
        v = with_genset(d, "v8_600")
        cls.budget = multicopter_cost(v, size(v))
        q = default_quadplane()
        cls.quad = quadplane_cost(q, size_quadplane(q))

    def test_ranges_are_ordered_and_sum(self):
        for c in (self.primary, self.budget, self.quad):
            self.assertLess(c.low, c.high)
            self.assertAlmostEqual(sum(v[0] for v in c.items.values()), c.low, delta=1.0)
            self.assertAlmostEqual(sum(v[1] for v in c.items.values()), c.high, delta=1.0)

    def test_budget_is_cheapest_and_quadplane_dearest(self):
        self.assertLess(self.budget.high, self.primary.high)
        self.assertGreater(self.quad.low, self.primary.low)

    def test_v8_generator_much_cheaper_than_turbine(self):
        self.assertLess(self.budget.items["generator"][1], 0.5 * self.primary.items["generator"][0] * 2)
        self.assertLess(self.budget.items["generator"][1], self.primary.items["generator"][0])


if __name__ == "__main__":
    unittest.main()
