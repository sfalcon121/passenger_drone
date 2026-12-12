import unittest

from pdrone.config import baseline
from pdrone.sizing import size
from pdrone.windops import EXAMPLE_LAYERS, WindLayer, leg_energy, plan_cruise_altitude


class TestWindOps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = baseline()
        cls.r = size(cls.d)

    def test_tailwind_layer_chosen(self):
        best, plans = plan_cruise_altitude(self.d, self.r, EXAMPLE_LAYERS, 500e3)
        self.assertLess(best.headwind_mps, 0)
        worst = max(p.total_kwh for p in plans)
        self.assertLess(best.total_kwh, 0.8 * worst)

    def test_updraft_saves_energy(self):
        m = self.r.mtow_kg
        flat = leg_energy(self.d, m, 100e3, WindLayer(450, 0.0))
        lift = leg_energy(self.d, m, 100e3, WindLayer(450, 0.0, updraft_mps=2.0, updraft_fraction=1.0))
        self.assertLess(lift.total_kwh, 0.8 * flat.total_kwh)

    def test_climb_cost_counted(self):
        m = self.r.mtow_kg
        low = leg_energy(self.d, m, 10e3, WindLayer(150, 0.0))
        high = leg_energy(self.d, m, 10e3, WindLayer(3000, 0.0))
        self.assertGreater(high.climb_kwh, low.climb_kwh)

    def test_unflyable_headwind_skipped(self):
        layers = [WindLayer(300, 60.0), WindLayer(600, 5.0)]
        best, plans = plan_cruise_altitude(self.d, self.r, layers, 50e3)
        self.assertEqual(best.alt_m, 600)
        self.assertEqual(len(plans), 1)


if __name__ == "__main__":
    unittest.main()
