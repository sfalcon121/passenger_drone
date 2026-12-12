import unittest

from pdrone.collision import Alert, Detection, avoid, cpa, fuse, _min_miss, AvoidanceConfig
from pdrone.energy import EnergyModel, Site, assess, BatteryState
from pdrone.envelope import Command, State, protect
from pdrone.interfaces import (AirframeRequirement, FccOutput, PropulsionRegistry, PropulsionSpec,
                               SimulatedPropulsionUnit, check_propulsion, vote)
from pdrone.modes import FlightMode, Health, ModeConfig, ModeManager, PilotInput
from pdrone.safety_systems import (FireConfig, Nacelle, ParachuteConfig, ParachuteState, descent_rate,
                                   fire_step, float_decision, parachute_sequence, solar_mode)


class TestModes(unittest.TestCase):
    def air(self, **kw):
        return Health(airborne=True, flight_plan_loaded=True, altitude_agl_m=300, **kw)

    def test_auto_interrupted_by_stick(self):
        mm = ModeManager()
        mm.update(PilotInput(mode_request=FlightMode.AUTO), self.air())
        self.assertIs(mm.mode, FlightMode.AUTO)
        mm.update(PilotInput(pitch=0.5), self.air())
        self.assertIs(mm.mode, FlightMode.MANUAL)

    def test_small_stick_noise_does_not_interrupt(self):
        mm = ModeManager()
        mm.update(PilotInput(mode_request=FlightMode.AUTO), self.air())
        mm.update(PilotInput(pitch=0.05), self.air())
        self.assertIs(mm.mode, FlightMode.AUTO)

    def test_freestyle_gated(self):
        mm = ModeManager()
        mm.update(PilotInput(mode_request=FlightMode.FREESTYLE, freestyle_confirm=True), self.air())
        self.assertIsNot(mm.mode, FlightMode.FREESTYLE)
        mm = ModeManager(ModeConfig(freestyle_enabled=True))
        mm.update(PilotInput(mode_request=FlightMode.FREESTYLE), self.air())
        self.assertIsNot(mm.mode, FlightMode.FREESTYLE)
        mm.update(PilotInput(mode_request=FlightMode.FREESTYLE, freestyle_confirm=True), self.air())
        self.assertIs(mm.mode, FlightMode.FREESTYLE)
        self.assertFalse(mm.envelope_protection)
        self.assertEqual(mm.avoidance_authority, "advisory")

    def test_auto_failure_goes_to_emergency_land(self):
        mm = ModeManager()
        mm.update(PilotInput(mode_request=FlightMode.AUTO), self.air())
        mm.update(PilotInput(), self.air(propulsion_degraded=True))
        self.assertIs(mm.mode, FlightMode.EMERGENCY_LAND)

    def test_parachute_handle_always_wins(self):
        mm = ModeManager(ModeConfig(freestyle_enabled=True))
        mm.update(PilotInput(mode_request=FlightMode.FREESTYLE, freestyle_confirm=True), self.air())
        mm.update(PilotInput(parachute_handle=True), self.air())
        self.assertIs(mm.mode, FlightMode.PARACHUTE)
        mm.update(PilotInput(mode_request=FlightMode.MANUAL), self.air())
        self.assertIs(mm.mode, FlightMode.PARACHUTE)

    def test_uncontrollable_auto_deploys(self):
        mm = ModeManager()
        mm.update(PilotInput(mode_request=FlightMode.MANUAL), self.air())
        mm.update(PilotInput(), self.air(propulsion_lost=True))
        self.assertIs(mm.mode, FlightMode.PARACHUTE)


class TestEnvelope(unittest.TestCase):
    def test_bank_and_vrs(self):
        out, acted = protect(Command(roll_deg=40, climb_mps=-8), State(300, airspeed_mps=3))
        self.assertEqual(out.roll_deg, 25)
        self.assertEqual(out.climb_mps, -3)
        self.assertIn("vortex_ring_protection", acted)

    def test_ground_proximity(self):
        out, acted = protect(Command(climb_mps=-3), State(10, airspeed_mps=20))
        self.assertEqual(out.climb_mps, -1.5)
        self.assertIn("ground_proximity", acted)

    def test_geofence_blocks_outward(self):
        out, acted = protect(Command(pitch_deg=10), State(300, 30, north_m=49_500, heading_deg=0))
        self.assertIn("geofence", acted)
        self.assertAlmostEqual(out.pitch_deg, 0.0, places=6)


class TestCollision(unittest.TestCase):
    def test_cpa(self):
        t, d = cpa((100, 0, 0), (-10, 0, 0), 60)
        self.assertAlmostEqual(t, 10)
        self.assertAlmostEqual(d, 0)

    def test_fusion_merges_sensors(self):
        tr = fuse([Detection("radar", (200, 0, 0), confidence=0.8),
                   Detection("camera", (205, 3, 0), confidence=0.6)])
        self.assertEqual(len(tr), 1)
        self.assertGreater(tr[0].confidence, 0.9)

    def test_head_on_resolved(self):
        tr = fuse([Detection("adsb", (600, 0, 0), velocity=(-30, 0, 0), confidence=0.95)])
        r = avoid((40, 0, 0), tr)
        self.assertIs(r.alert, Alert.RESOLVE)
        self.assertTrue(r.overridden)
        cfg = AvoidanceConfig()
        self.assertGreaterEqual(_min_miss(r.velocity_cmd, tr, cfg.resolve_horizon_s),
                                cfg.own_radius_m + cfg.separation_m)

    def test_freestyle_advisory_only(self):
        tr = fuse([Detection("adsb", (600, 0, 0), velocity=(-30, 0, 0), confidence=0.95)])
        r = avoid((40, 0, 0), tr, authority="advisory")
        self.assertIs(r.alert, Alert.RESOLVE)
        self.assertFalse(r.overridden)
        self.assertEqual(r.velocity_cmd, (40, 0, 0))

    def test_clear(self):
        tr = fuse([Detection("radar", (0, 2000, 0), confidence=0.9)])
        self.assertIs(avoid((40, 0, 0), tr).alert, Alert.CLEAR)


class TestEnergy(unittest.TestCase):
    m = EnergyModel(cruise_kw=300, cruise_speed_mps=45, hover_kw=750, endurance_kw=250)

    def test_ok_divert_land(self):
        dest, alt = Site("dest", 100_000), [Site("alt", 20_000)]
        self.assertEqual(assess(1000, self.m, dest, alt).status, "OK")
        self.assertEqual(assess(150, self.m, dest, alt).status, "DIVERT")
        self.assertEqual(assess(60, self.m, dest, alt).status, "LAND_NOW")

    def test_headwind_costs_energy(self):
        self.assertGreater(self.m.leg_kwh(50_000, 12), self.m.leg_kwh(50_000, 0))

    def test_cold_battery_derate(self):
        self.assertLess(BatteryState(100, 0.9, temp_c=-10).usable_kwh, BatteryState(100, 0.9).usable_kwh)


class TestSafety(unittest.TestCase):
    def test_parachute_waits_for_rotor_stop(self):
        st = parachute_sequence(ParachuteConfig(), ParachuteState(), 0.2, 300, 30, rotors_stopped=False)
        self.assertFalse(any(st.deployed))
        st = parachute_sequence(ParachuteConfig(), st, 0.4, 300, 30, rotors_stopped=True)
        self.assertTrue(all(st.deployed))

    def test_parachute_timeout(self):
        st = parachute_sequence(ParachuteConfig(), ParachuteState(), 2.0, 300, 30, rotors_stopped=False)
        self.assertTrue(all(st.deployed))

    def test_one_canopy_descent_faster(self):
        self.assertAlmostEqual(descent_rate(3000, 400, 1) / descent_rate(3000, 400, 2), 2 ** 0.5)

    def test_fire_two_shots(self):
        n = Nacelle("A1U")
        msgs = fire_step(n, [250, 260], 0.0)
        self.assertTrue(n.motor_isolated)
        self.assertEqual(n.discharged, 1)
        fire_step(n, [250, 260], 10.0)
        self.assertEqual(n.discharged, 1)
        fire_step(n, [250, 260], 31.0)
        self.assertEqual(n.discharged, 2)

    def test_single_detector_does_not_discharge(self):
        n = Nacelle("A2L")
        fire_step(n, [250, 30], 0.0)
        self.assertEqual(n.discharged, 0)

    def test_float_and_solar(self):
        self.assertTrue(float_decision(True, 0, True, False))
        self.assertFalse(float_decision(False, 100, True, True))
        self.assertEqual(solar_mode(False, 0.5, 25), "avionics_bus")
        self.assertEqual(solar_mode(True, 0.5, 25), "charge_traction")


class TestInterfaces(unittest.TestCase):
    req = AirframeRequirement("1", required_emergency_thrust_n=9300, required_continuous_thrust_n=7400)

    def spec(self, **kw):
        base = dict(model="X", icd_version="1.2", max_thrust_n=7500, emergency_thrust_n=9400,
                    max_power_kw=230, mass_kg=30, torque_to_thrust_m=0.2, response_time_s=0.1)
        base.update(kw)
        return PropulsionSpec(**base)

    def test_compatible(self):
        self.assertEqual(check_propulsion(self.spec(), self.req), [])

    def test_weak_motor_rejected(self):
        reg = PropulsionRegistry(self.req, ["A1U"])
        with self.assertRaises(ValueError):
            reg.install("A1U", SimulatedPropulsionUnit(self.spec(emergency_thrust_n=8000)))

    def test_failed_detection(self):
        reg = PropulsionRegistry(self.req, ["A1U", "A1L"])
        u = SimulatedPropulsionUnit(self.spec())
        reg.install("A1U", u)
        reg.install("A1L", SimulatedPropulsionUnit(self.spec()))
        u.inject_failure()
        self.assertEqual(reg.failed_positions(), {"A1U"})

    def test_vote_masks_bad_fcc(self):
        good = {"A1U": 1000.0}
        voted, out = vote([FccOutput(good), FccOutput({"A1U": 1010.0}), FccOutput({"A1U": 9000.0})])
        self.assertAlmostEqual(voted["A1U"], 1010.0)
        self.assertEqual(out, [2])


if __name__ == "__main__":
    unittest.main()


class TestEightIdeas(unittest.TestCase):
    def test_battery_module_swap_rules(self):
        from pdrone.interfaces import BatteryModuleSpec, ModuleRequirement, check_battery_module
        req = ModuleRequirement("1", min_energy_kwh=10.0, min_peak_power_kw=90.0)
        good = BatteryModuleSpec("M", "1.0", 11.0, 48.0, 100.0, (550.0, 950.0))
        self.assertEqual(check_battery_module(good, req), [])
        heavy = BatteryModuleSpec("H", "1.0", 11.0, 70.0, 100.0, (550.0, 950.0))
        self.assertTrue(any("two-person" in p for p in check_battery_module(heavy, req)))
        unsafe = BatteryModuleSpec("U", "1.0", 11.0, 48.0, 100.0, (550.0, 950.0), has_vent_port=False)
        self.assertTrue(check_battery_module(unsafe, req))

    def test_parachute_low_altitude_target(self):
        self.assertLessEqual(ParachuteConfig().min_agl_m, 15.0)

    def test_dual_generators_and_modules_in_baseline(self):
        from pdrone.config import baseline
        d = baseline()
        self.assertEqual(d.hybrid.n_generators, 2)
        self.assertEqual(d.battery.n_strings, 8)
        self.assertEqual(d.frac.gear_type, "amphibious_floats")
        self.assertLessEqual(d.rotors.stack_interference, 1.10)
