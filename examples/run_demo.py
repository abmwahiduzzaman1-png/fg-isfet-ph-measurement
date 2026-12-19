"""End-to-end demo: calibrate, measure samples, drift-check, log."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from isfet import (MeasurementLog, SimulatedIsfet, calibrate,  # noqa: E402
                   drift_check)

here = Path(__file__).resolve().parent
device = SimulatedIsfet()
cal = calibrate(device)
print(f"Calibration: sensitivity {cal.sensitivity_mv_per_ph:.1f} mV/pH, "
      f"offset {cal.offset_v:.3f} V, max residual {cal.max_residual_mv:.1f} mV")

log = MeasurementLog(here / "measurements.csv")
results = []
for name, true_ph in (("Sample A", 6.4), ("Sample B", 8.2)):
    device.immerse(true_ph)
    voltage = device.measure_output_voltage()
    ph = cal.voltage_to_ph(voltage)
    log.record(name, voltage, ph)
    results.append(f"{name}: pH {ph:.2f}")
print(" | ".join(results))

device.advance_time(minutes=30)
check = drift_check(device, cal)
print(f"Drift check in pH 7 buffer after 30 min: {check.drift_mv:+.1f} mV "
      f"({check.drift_ph:.2f} pH) - "
      f"{'within limit' if check.within_limit else 'OVER LIMIT'}")
