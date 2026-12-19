"""FG-ISFET pH measurement: calibration, conversion, drift check (demo).

Clean-room demo code. In the lab the analyser is an HP 4142B driven over
PyVISA/GPIB; here a simulated device implements the same interface.
"""

from __future__ import annotations

import csv
import random
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol


class ParameterAnalyser(Protocol):
    """Source/measure interface (PyVISA/GPIB driver in the lab)."""

    def measure_output_voltage(self) -> float:
        """Return the ISFET output voltage (V) at the operating point."""
        ...


class SimulatedIsfet:
    """ISFET model: Vout = offset - sensitivity * pH, plus slow drift."""

    def __init__(self, sensitivity_v_per_ph: float = 0.053,
                 offset_v: float = 0.783, seed: int = 11) -> None:
        self.sensitivity = sensitivity_v_per_ph
        self.offset = offset_v
        self.ph = 7.0
        self.drift_v = 0.0
        self._rng = random.Random(seed)

    def immerse(self, ph: float) -> None:
        self.ph = ph

    def advance_time(self, minutes: float, drift_mv_per_30min: float = 1.9) -> None:
        self.drift_v += drift_mv_per_30min / 1000 * minutes / 30

    def measure_output_voltage(self) -> float:
        noise = self._rng.gauss(0, 0.0002)
        return self.offset - self.sensitivity * self.ph + self.drift_v + noise


@dataclass
class Calibration:
    sensitivity_v_per_ph: float   # signed slope of Vout vs pH
    offset_v: float               # Vout extrapolated to pH 0
    max_residual_mv: float
    buffers: dict[float, float] = field(default_factory=dict)

    @property
    def sensitivity_mv_per_ph(self) -> float:
        return abs(self.sensitivity_v_per_ph) * 1000

    def voltage_to_ph(self, voltage_v: float) -> float:
        return (voltage_v - self.offset_v) / self.sensitivity_v_per_ph


def calibrate(device: SimulatedIsfet,
              buffers: tuple[float, ...] = (4.0, 7.0, 10.0),
              averages: int = 5) -> Calibration:
    """Three-point buffer calibration with a least-squares line fit."""
    readings: dict[float, float] = {}
    for ph in buffers:
        device.immerse(ph)
        readings[ph] = sum(device.measure_output_voltage()
                           for _ in range(averages)) / averages

    xs = list(readings.keys())
    ys = [readings[x] for x in xs]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    slope = (sum((x - mx) * (y - my) for x, y in zip(xs, ys))
             / sum((x - mx) ** 2 for x in xs))
    offset = my - slope * mx
    max_residual_mv = max(abs(y - (slope * x + offset))
                          for x, y in zip(xs, ys)) * 1000
    return Calibration(slope, offset, max_residual_mv, readings)


@dataclass
class DriftCheck:
    drift_mv: float
    drift_ph: float
    within_limit: bool


def drift_check(device: SimulatedIsfet, calibration: Calibration,
                reference_ph: float = 7.0, limit_mv: float = 5.0,
                averages: int = 5) -> DriftCheck:
    """Re-measure a reference buffer and compare with calibration time."""
    device.immerse(reference_ph)
    now_v = sum(device.measure_output_voltage()
                for _ in range(averages)) / averages
    drift_mv = (now_v - calibration.buffers[reference_ph]) * 1000
    drift_ph = abs(drift_mv / 1000 / calibration.sensitivity_v_per_ph)
    return DriftCheck(drift_mv, drift_ph, abs(drift_mv) <= limit_mv)


class MeasurementLog:
    """Append-only CSV log: timestamp, sample, voltage, converted pH."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        if not self.path.exists():
            with open(self.path, "w", newline="") as fh:
                csv.writer(fh).writerow(
                    ["timestamp_utc", "sample", "voltage_v", "ph"])

    def record(self, sample: str, voltage_v: float, ph: float) -> None:
        with open(self.path, "a", newline="") as fh:
            csv.writer(fh).writerow([
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
                sample, f"{voltage_v:.5f}", f"{ph:.2f}",
            ])
