"""Check that the test suite actually catches bugs.

Plants one deliberate bug ("mutant") at a time in a copy of the source,
runs pytest, and reports whether the tests caught it. A mutant that
survives means a gap in the tests.

Run:  python tools/mutation_check.py
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "inverter_sim" / "inverter.py"

# (description, original text, mutated text)
MUTANTS = [
    ("OV filter too short (1 ms): spikes trip", "OV_FILTER_MS = 3", "OV_FILTER_MS = 1"),
    ("OV filter too long (11 ms): misses 10 ms deadline", "OV_FILTER_MS = 3", "OV_FILTER_MS = 11"),
    ("OV compare >= instead of >", "dc_voltage > OV_LIMIT_V else 0", "dc_voltage >= OV_LIMIT_V else 0"),
    ("UV compare <= instead of <", "dc_voltage < UV_LIMIT_V else 0", "dc_voltage <= UV_LIMIT_V else 0"),
    ("OT compare > instead of >=", "temperature_c >= OT_TRIP_C:", "temperature_c > OT_TRIP_C:"),
    ("Fault not latched", "            return  # latched until reset (REQ-06)", "            pass"),
    ("Reset restarts the inverter", "self.state = State.STANDBY  # never straight back to RUNNING", "self.state = State.RUNNING"),
    ("Reset ignores conditions", "if not self._conditions_ok():\n            return False", "if False:\n            return False"),
    ("Derating starts at 80 C", "DERATE_START_C = 85.0", "DERATE_START_C = 80.0"),
    ("Faults not logged", "        self.fault_log.append(FaultRecord(code, self.time_ms))  # REQ-09", "        pass"),
    ("Start ignores temperature", "if self.temperature_c > START_MAX_C:", "if False:"),
    ("Start allowed during fault", "if self.state is not State.STANDBY:\n            return False", "if self.state is State.RUNNING:\n            return False"),
    ("OC compare >= instead of >", "current_a > OC_LIMIT_A", "current_a >= OC_LIMIT_A"),
    ("OC filter too short (1 ms): spikes trip", "OC_FILTER_MS = 2", "OC_FILTER_MS = 1"),
    ("UV active in standby too", "        if self.state is State.RUNNING:\n            self._uv_count", "        if True:\n            self._uv_count"),
]


def run_with(source_text: str) -> bool:
    """Return True if pytest fails (the mutant was caught)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copytree(ROOT / "src", tmp / "src")
        shutil.copytree(ROOT / "tests", tmp / "tests")
        shutil.copy(ROOT / "pyproject.toml", tmp)
        shutil.copy(ROOT / "requirements.md", tmp)
        (tmp / "src" / "inverter_sim" / "inverter.py").write_text(source_text)
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider"],
            cwd=tmp, capture_output=True, text=True,
        )
        return result.returncode != 0


def main() -> int:
    original = SRC.read_text()
    if run_with(original):
        print("Baseline tests fail; fix them before mutation testing.")
        return 1
    caught = 0
    for desc, old, new in MUTANTS:
        if old not in original:
            print(f"  SKIP     {desc} (pattern not found)")
            continue
        killed = run_with(original.replace(old, new, 1))
        caught += killed
        print(f"  {'CAUGHT ' if killed else 'SURVIVED'} {desc}")
    print(f"\n{caught}/{len(MUTANTS)} planted bugs caught by the tests")
    return 0 if caught == len(MUTANTS) else 1


if __name__ == "__main__":
    sys.exit(main())
