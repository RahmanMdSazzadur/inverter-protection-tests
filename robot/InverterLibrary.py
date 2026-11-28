"""Robot Framework keyword library for the simulated inverter.

Each public method becomes a keyword, e.g. `apply_dc_voltage` ->
`Apply DC Voltage`.
"""

from robot.api.deco import keyword, library

from inverter_sim import Inverter


@library(scope="TEST")
class InverterLibrary:
    def __init__(self):
        self.inv = Inverter()
        self._temp = 25.0

    @keyword
    def start_inverter(self):
        if not self.inv.start():
            raise AssertionError(f"Start refused in state {self.inv.state.value}")

    @keyword
    def start_should_be_refused(self):
        if self.inv.start():
            raise AssertionError("Start was accepted but should have been refused")

    @keyword
    def apply_dc_voltage(self, volts, duration_ms=1):
        for _ in range(int(duration_ms)):
            self.inv.step(float(volts), self._temp)

    @keyword
    def apply_phase_current(self, amps, duration_ms=1):
        for _ in range(int(duration_ms)):
            self.inv.step(self.inv.dc_voltage, self._temp, float(amps))

    @keyword
    def apply_temperature(self, celsius, duration_ms=1):
        self._temp = float(celsius)
        for _ in range(int(duration_ms)):
            self.inv.step(self.inv.dc_voltage, self._temp)

    @keyword
    def reset_inverter(self):
        return self.inv.reset()

    @keyword
    def state_should_be(self, expected):
        actual = self.inv.state.value
        if actual != expected.upper():
            raise AssertionError(f"Expected state {expected}, got {actual}")

    @keyword
    def active_fault_should_be(self, expected):
        actual = self.inv.active_fault.value if self.inv.active_fault else "NONE"
        if actual != expected.upper():
            raise AssertionError(f"Expected fault {expected}, got {actual}")

    @keyword
    def power_limit_should_be(self, expected_pct, tolerance=0.01):
        actual = self.inv.power_limit_pct
        if abs(actual - float(expected_pct)) > float(tolerance):
            raise AssertionError(f"Expected power limit {expected_pct} %, got {actual:.2f} %")

    @keyword
    def fault_log_should_contain(self, code, time_ms):
        for rec in self.inv.fault_log:
            if rec.code.value == code.upper() and rec.time_ms == int(time_ms):
                return
        log = [(r.code.value, r.time_ms) for r in self.inv.fault_log]
        raise AssertionError(f"No {code} fault at {time_ms} ms in log {log}")
