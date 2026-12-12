import unittest
from dataclasses import replace

from pdrone.config import baseline, conservative
from pdrone.sizing import max_range_km, size
from pdrone.wind import assess_wind


class TestSizing(unittest.TestCase):
    def test_baseline_hybrid_closes_at_500km(self):
        r = size(baseline())
        self.assertTrue(r.closed, r.note)
        self.assertGreater(r.mtow_kg, 2000)
        self.assertLess(r.mtow_kg, 5000)
        self.assertAlmostEqual(sum(r.masses.values()), r.mtow_kg, delta=r.mtow_kg * 1e-3)

    def test_battery_only_cannot_reach_500km(self):
        self.assertFalse(size(baseline(powertrain="battery")).closed)
        self.assertLess(max_range_km(baseline(powertrain="battery")), 100)

    def test_conservative_assumptions_do_not_close(self):
        self.assertFalse(size(conservative()).closed)

    def test_bigger_rotors_lower_mtow(self):
        d = baseline()
        a = size(d)
        b = size(replace(d, rotors=replace(d.rotors, diameter_m=7.5)))
        self.assertLess(b.mtow_kg, a.mtow_kg)

    def test_flotation_and_parachutes_present(self):
        r = size(baseline())
        self.assertGreater(r.info["float_volume_m3"], r.mtow_kg / 1025)
        self.assertGreater(r.masses["parachutes"], 0)


class TestWind(unittest.TestCase):
    def test_helicopter_class_hover_wind(self):
        d = baseline()
        w = assess_wind(d, size(d))
        self.assertTrue(w.passed)
        self.assertGreaterEqual(w.max_hold_wind_kt, 50)

    def test_500km_into_25kt_headwind_is_met(self):
        d = baseline()
        w = assess_wind(d, size(d))
        self.assertGreaterEqual(w.range_in_headwind_km, 0.99 * d.mission.range_km)


class TestAxialFlux(unittest.TestCase):
    """Doc 18: axial-flux motors and generators."""

    def test_axial_flux_is_lighter_than_radial(self):
        d = baseline()
        radial = replace(d, eff=replace(d.eff, motor_inverter=0.92),
                         hybrid=replace(d.hybrid, fuel_kg_per_kwh_e=0.40))
        a, r = size(d), size(radial)
        self.assertTrue(a.closed and r.closed)
        self.assertLess(a.mtow_kg, r.mtow_kg - 100)
        self.assertLess(a.info["fuel_usable_kg"], r.info["fuel_usable_kg"])

    def test_badly_tuned_rotor_stack_still_closes(self):
        d = baseline()
        self.assertTrue(size(replace(d, rotors=replace(d.rotors, stack_interference=1.25))).closed)


class TestRotorSpeed(unittest.TestCase):
    """Doc 12: improved blades and slower rotors in cruise."""

    def test_rotors_slow_down_in_cruise_within_stall_limit(self):
        from pdrone.sizing import cruise_tip_speed, _ct_sigma_limit
        d = baseline()
        r = size(d)
        W = r.mtow_kg * 9.80665
        vt = cruise_tip_speed(d, W, 45.0)
        self.assertLess(vt, d.rotors.tip_speed_mps)
        self.assertGreaterEqual(vt, d.rotors.cruise_rpm_min_frac * d.rotors.tip_speed_mps)
        ct_sigma = d.rotors.hover_ct_sigma * (d.rotors.tip_speed_mps / vt) ** 2
        self.assertLessEqual(ct_sigma, d.rotors.stall_margin * _ct_sigma_limit(45.0 / vt) + 1e-3)
        self.assertEqual(cruise_tip_speed(d, W, 0.0), d.rotors.tip_speed_mps)   # full rpm in hover

    def test_variable_rpm_saves_cruise_power(self):
        d = baseline()
        fixed = replace(d, rotors=replace(d.rotors, cruise_rpm_min_frac=1.0))
        self.assertLess(size(d).powers_kw["cruise"], size(fixed).powers_kw["cruise"])

    def test_better_blades_are_lighter(self):
        d = baseline()
        ordinary = replace(d, rotors=replace(d.rotors, figure_of_merit=0.75))
        self.assertLess(size(d).mtow_kg, size(ordinary).mtow_kg - 200)


if __name__ == "__main__":
    unittest.main()
