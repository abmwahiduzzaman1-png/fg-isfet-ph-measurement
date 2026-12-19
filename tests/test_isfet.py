import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from isfet import SimulatedIsfet, calibrate, drift_check  # noqa: E402


class TestCalibration(unittest.TestCase):
    def test_recovers_sensitivity(self):
        cal = calibrate(SimulatedIsfet())
        self.assertAlmostEqual(cal.sensitivity_mv_per_ph, 53.0, delta=1.0)
        self.assertLess(cal.max_residual_mv, 1.0)

    def test_voltage_to_ph_round_trip(self):
        device = SimulatedIsfet()
        cal = calibrate(device)
        device.immerse(5.5)
        ph = cal.voltage_to_ph(device.measure_output_voltage())
        self.assertAlmostEqual(ph, 5.5, delta=0.05)

    def test_drift_is_detected_and_bounded(self):
        device = SimulatedIsfet()
        cal = calibrate(device)
        device.advance_time(minutes=30)
        check = drift_check(device, cal)
        self.assertAlmostEqual(check.drift_mv, 1.9, delta=0.5)
        self.assertTrue(check.within_limit)


if __name__ == "__main__":
    unittest.main()
