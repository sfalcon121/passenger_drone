import unittest
from dataclasses import replace

from pdrone.allocation import Requirement, stacked_rect8, survey
from pdrone.config import baseline
from pdrone.quadplane import default_quadplane, qp_range_km, size_quadplane, stall_speed
from pdrone.sizing import size


class TestQuadplane(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q = default_quadplane()
        cls.r = size_quadplane(cls.q)
        cls.m = size(baseline())

    def test_closes(self):
        self.assertTrue(self.r.closed, self.r.note)
        self.assertAlmostEqual(sum(self.r.masses.values()), self.r.mtow_kg, delta=self.r.mtow_kg * 1e-3)

    def test_wing_beats_rotors_in_cruise(self):
        self.assertGreater(self.r.info["lift_to_drag"], 10)
        self.assertLess(self.r.info["fuel_usable_kg"], 0.75 * self.m.info["fuel_usable_kg"])
        self.assertGreater(self.r.info["cruise_speed_mps"], self.m.info["cruise_speed_mps"])

    def test_meets_500km_into_headwind(self):
        f = self.r.info["fuel_usable_kg"]
        self.assertGreaterEqual(qp_range_km(self.q, self.r, 635, f, 25 * 0.514444), 495)

    def test_stall_speed_reasonable_and_cruise_above_it(self):
        W = self.r.mtow_kg * 9.80665
        vs = stall_speed(self.q, W)
        self.assertLess(vs * 3.6, 130)
        self.assertGreater(self.r.info["cruise_speed_mps"], 1.3 * vs)

    def test_one_pusher_can_hold_cruise(self):
        self.assertGreaterEqual(self.r.powers_kw["pusher_each"], 0.9 * self.r.powers_kw["cruise"])

    def test_rectangular_lift_layout_survives_cross_pod_doubles(self):
        rotors, k = stacked_rect8(0.02, self.r.info["hub_x_m"], self.r.info["hub_y_m"])
        res = survey(rotors, k, 0.30, Requirement(), 2, exclude_same_arm=True)
        self.assertTrue(all(c.passed for c in res))

    def test_small_lift_rotors_do_not_close(self):
        self.assertFalse(size_quadplane(default_quadplane(diameter_m=4.0)).closed)

    def test_front_wing_stalls_first(self):
        from pdrone.quadplane import stall_order
        self.assertEqual(stall_order(self.q), "front")

    def test_heavier_wing_costs_weight(self):
        r2 = size_quadplane(replace(self.q, wing=replace(self.q.wing, kg_per_m2=13.0)))
        self.assertGreater(r2.mtow_kg, self.r.mtow_kg + 300)


class TestAirfoil(unittest.TestCase):
    """Doc 14: Selig S1223 vs the baseline NLF section."""

    def test_s1223_has_more_lift_but_more_drag_at_cruise_lift(self):
        from pdrone.quadplane import AIRFOILS, section_cd
        nlf, s = AIRFOILS["nlf_16"], AIRFOILS["s1223"]
        self.assertGreater(s.cl_max, nlf.cl_max)
        self.assertGreater(section_cd(s, 0.6), section_cd(nlf, 0.6))

    def test_s1223_wing_burns_more_fuel(self):
        q = default_quadplane()
        base = size_quadplane(q)
        s = size_quadplane(replace(q, wing=replace(q.wing, airfoil="s1223")))
        self.assertTrue(base.closed and s.closed)
        self.assertGreater(s.info["fuel_usable_kg"], base.info["fuel_usable_kg"])
        self.assertLess(s.info["lift_to_drag"], base.info["lift_to_drag"])


if __name__ == "__main__":
    unittest.main()
