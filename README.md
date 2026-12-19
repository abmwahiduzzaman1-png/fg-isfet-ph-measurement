# FG-ISFET pH Measurement

Measurement logger and calibration workflow for a floating-gate ISFET
(FG-ISFET) pH sensor: buffer calibration at pH 4 / 7 / 10, sensitivity fit,
drift checks and timestamped logging.

This is clean-room demo code with synthetic data, written for my GitHub
profile. It follows the setup I worked with at Fraunhofer EMFT, where an
FG-ISFET pH measurement was driven from Python over PyVISA/GPIB with an
HP 4142B parameter analyser and pH 4 / 7 / 10 reference buffers. No employer
code or data is included.

## How it works

1. **Instrument behind an interface.** A `ParameterAnalyser` protocol wraps
   the source/measure unit; the demo uses a simulated device so the full
   flow runs without hardware.
2. **Three-point buffer calibration.** Output voltage is recorded in each
   buffer, a linear fit gives sensitivity (mV/pH) and offset, and the fit
   residuals are reported - a calibration you cannot check is not a
   calibration.
3. **Measurement with drift control.** Unknown samples are converted through
   the calibration, and a periodic re-check in the pH 7 buffer quantifies
   drift so it can be flagged instead of silently absorbed.

## Run the demo

```bash
python3 examples/run_demo.py
python3 -m unittest discover tests
```

Example output:

```text
Calibration: sensitivity 53.0 mV/pH, offset 0.783 V, max residual 0.1 mV
Sample A: pH 6.40 | Sample B: pH 8.19
Drift check in pH 7 buffer after 30 min: +1.9 mV (0.04 pH) - within limit
```

## Layout

```text
src/isfet.py        analyser interface, calibration fit, drift check, logger
examples/run_demo.py end-to-end demo with a simulated ISFET
tests/              unit tests for calibration and conversion
```

## Skills shown

Python/PyVISA-style instrument control, electrochemical sensor calibration,
sensitivity and drift analysis, structured measurement logging.
