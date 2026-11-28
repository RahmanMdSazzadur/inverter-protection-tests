# Inverter protection tests

[![tests](https://github.com/RahmanMdSazzadur/inverter-protection-tests/actions/workflows/tests.yml/badge.svg)](https://github.com/RahmanMdSazzadur/inverter-protection-tests/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![pytest](https://img.shields.io/badge/pytest-41%20tests-brightgreen)
![Robot Framework](https://img.shields.io/badge/Robot%20Framework-10%20scenarios-brightgreen)
![Requirements](https://img.shields.io/badge/requirements-10%2F10%20covered-brightgreen)
![Mutation check](https://img.shields.io/badge/mutation%20check-15%2F15%20caught-brightgreen)

Requirements-based testing of a **simulated** inverter protection function, using **pytest** and **Robot Framework**.

The project practises what a software test engineer does day to day: start from written requirements, design test cases for them (normal, boundary, timing and fault cases), automate them, trace every test back to a requirement, and produce test evidence.

> **Scope:** `inverter.py` is a simplified Python model written for this exercise. It is not real inverter firmware, and nothing here has run on hardware.

## Screenshots

Test runs on my laptop (Windows, Python 3.12):

| pytest | Mutation check | Robot Framework report |
| --- | --- | --- |
| ![pytest: 41 passed](docs/screenshots/pytest_41_passed.jpg) | ![mutation check: 15/15 caught](docs/screenshots/mutation_15_of_15.jpg) | ![Robot report: 10/10 passed](docs/screenshots/robot_report_10_of_10.jpg) |

## What is tested

The protection function runs a 1 ms control cycle and covers ten requirements ([requirements.md](requirements.md)):

| ID | Behaviour |
| --- | --- |
| REQ-01 | Overvoltage (> 1000 V) trips within 10 ms |
| REQ-02 | Spikes shorter than 3 ms are ignored |
| REQ-03 | Undervoltage (< 400 V) trips while running |
| REQ-04 | Linear power derating from 85 °C to 100 °C |
| REQ-05 | Overtemperature (≥ 100 °C) trips in the same cycle |
| REQ-06 | Faults are latched |
| REQ-07 | Reset only when safe, and never restarts by itself |
| REQ-08 | Start refused during a fault or outside the start window |
| REQ-09 | Every fault is logged with code and time |
| REQ-10 | Over-current (> 500 A) trips within 5 ms while running |

## Project layout

```
requirements.md              the specification (REQ-01 … REQ-10)
src/inverter_sim/inverter.py simulated protection logic (system under test)
tests/test_inverter.py       41 pytest cases, each tagged @pytest.mark.req("REQ-xx")
tests/conftest.py            fixtures + automatic traceability report
robot/                       10 Robot Framework scenarios + keyword library
tools/mutation_check.py      plants 15 bugs to check the tests catch them
reports/traceability.md      generated: requirement -> tests -> result
.github/workflows/tests.yml  CI: runs everything on every push
```

## Run it

```bash
pip install pytest robotframework

python -m pytest                                                     # 41 tests + traceability report
python -m robot --pythonpath src --outputdir reports/robot robot/    # 10 scenarios, HTML log + report
python tools/mutation_check.py                                       # do the tests catch planted bugs?
```

## Test design

| Technique | Example |
| --- | --- |
| Boundary values | 999.9 V / 1000.0 V / 1000.1 V; start window 449.9 V / 450.0 V / 950.0 V / 950.1 V |
| Timing | Overvoltage must trip within 10 ms; a 2 ms spike must not trip, a 3 ms one must |
| Negative tests | Low voltage in STANDBY is *not* a fault; start must be refused during a fault |
| State transitions | FAULT → (reset) → STANDBY → (start) → RUNNING, never FAULT → RUNNING directly |
| Fault injection | Overvoltage, undervoltage and overtemperature, each followed by recovery |

## Traceability

`pytest` writes [`reports/traceability.md`](reports/traceability.md) on every run. It lists each requirement, the tests that cover it and the result, and flags any requirement with no test.

Current result: **10 / 10 requirements covered, 41 / 41 tests passing.**

## Checking the tests themselves

A test that has never failed proves little. `tools/mutation_check.py` plants 15 realistic bugs one at a time (wrong comparison operator, filter too short or long, fault not latched, reset restarting the inverter, and so on) and checks that the suite fails for each one.

The first run caught 12 of 13. The bug it missed was *"start allowed during a fault"*: the REQ-08 test tried to start while the voltage was still 1100 V, so the voltage-window check refused the start and masked the missing fault check. The test was changed to start only after conditions are back to normal but the fault is still latched. It caught 13 / 13 after the fix, and with REQ-10 (over-current) added it now catches **15 / 15**.

## Ideas for next steps

- Hardware-in-the-loop style: drive the model from recorded voltage and temperature profiles
- A CAN-style interface (message IDs and data bytes) for commands and fault reporting
- Port the protection logic to C and unit-test it with a C test framework
