import math
import unittest
from dataclasses import replace

from pdrone.config import baseline, with_genset
from pdrone.hybrid import POLICIES, simulate
from pdrone.performance import capabilities, hover_ceiling_m, hover_endurance_min, isa_density, range_km
from pdrone.sizing import size


class TestHybrid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = baseline()
        cls.r = size(cls.d)

    def test_safety_policy_flies_500km_with_reserve(self):
        m = simulate(self.d, self.r, POLICIES["safety"])
        self.assertTrue(m.ok, m.issues)
        self.assertGreaterEqual(m.fuel_left_kg, m.fuel_reserve_kg)
        self.assertGreater(m.min_genset_out_margin_kwh, 0)

    def test_600hp_generator_allows_fully_quiet_operation(self):
        self.assertTrue(simulate(self.d, self.r, POLICIES["quiet_arrival"]).ok)
        q = simulate(self.d, self.r, POLICIES["quiet"])
        self.assertTrue(q.ok, q.issues)
        self.assertGreater(q.electric_only_min, 5)

    def test_minimum_generator_cannot_do_quiet_departure(self):
        d = with_genset(baseline(), "turboshaft_min")   # previous-generation design, rebuilt explicitly
        d = replace(d, rotors=replace(d.rotors, diameter_m=6.0, stack_interference=1.16),
                    mission=replace(d.mission, design_headwind_mps=0.0),
                    battery=replace(d.battery, n_strings=2), frac=replace(d.frac, gear_type="wheels"),
                    hybrid=replace(d.hybrid, n_generators=1, fuel_kg_per_kwh_e=0.40),
                    eff=replace(d.eff, motor_inverter=0.92))     # radial motors and generator
        q = simulate(d, size(d), POLICIES["quiet"])
        self.assertFalse(q.ok)

    def test_battery_recharges_in_cruise(self):
        m = simulate(self.d, self.r, POLICIES["quiet"])
        cruise = [s for s in m.samples if s.phase == "cruise"]
        self.assertTrue(any(s.battery_kw < 0 for s in cruise))
        self.assertGreater(cruise[-1].battery_frac, cruise[0].battery_frac)


class TestPerformance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = baseline()
        cls.r = size(cls.d)

    def test_isa(self):
        self.assertAlmostEqual(isa_density(0), 1.225, places=3)
        self.assertLess(isa_density(2000, 20), isa_density(2000))

    def test_range_meets_requirement(self):
        f = self.r.info["fuel_usable_kg"]
        self.assertGreaterEqual(range_km(self.d, self.r, self.d.mission.payload_kg, f), 700)
        self.assertGreaterEqual(range_km(self.d, self.r, self.d.mission.payload_kg, f, 25 * 0.514444), 495)

    def test_less_payload_more_range(self):
        f = self.r.info["fuel_usable_kg"]
        self.assertGreater(range_km(self.d, self.r, 0, f), range_km(self.d, self.r, 635, f))

    def test_600kw_generator_hovers_unlimited(self):
        self.assertTrue(math.isinf(hover_endurance_min(self.d, self.r, self.r.mtow_kg, 20.0)))

    def test_small_generator_hover_is_battery_limited(self):
        d = replace(self.d, hybrid=replace(self.d.hybrid, genset_fixed_kw=345.0))
        r = size(d)
        self.assertTrue(0 < hover_endurance_min(d, r, r.mtow_kg, 20.0) < math.inf)

    def test_hot_day_lowers_ceiling(self):
        self.assertLess(hover_ceiling_m(self.d, self.r, self.r.mtow_kg, 20),
                        hover_ceiling_m(self.d, self.r, self.r.mtow_kg, 0))

    def test_survives_generator_and_battery_string_failure(self):
        rows = {a: b for a, b, _ in capabilities(self.d, self.r).rows}
        self.assertEqual(rows["Generator failure"], "battery-only landing")
        self.assertEqual(rows["Battery module failure"], "continue and land vertically")
        self.assertEqual(rows["One of two generators fails"], "continue the mission")


class TestV8Variant(unittest.TestCase):
    def test_600hp_v8_needs_large_rotors_and_burns_less_fuel(self):
        d = with_genset(baseline(), "v8_600")
        self.assertFalse(size(replace(d, rotors=replace(d.rotors, diameter_m=5.0))).closed)
        r = size(replace(d, rotors=replace(d.rotors, diameter_m=7.0)))
        self.assertTrue(r.closed)
        t = size(with_genset(replace(d, rotors=replace(d.rotors, diameter_m=7.0)), "turboshaft_600"))
        self.assertLess(r.info["fuel_usable_kg"], t.info["fuel_usable_kg"])
        self.assertGreater(r.mtow_kg, t.mtow_kg)   # turbine is the lighter, higher-performance primary

    def test_600kw_generator_loafs_in_cruise(self):
        r = size(baseline())
        self.assertAlmostEqual(r.powers_kw["genset_rated"], 600.0, places=1)
        self.assertLess(r.powers_kw["cruise"] / r.powers_kw["genset_rated"], 0.60)


if __name__ == "__main__":
    unittest.main()
