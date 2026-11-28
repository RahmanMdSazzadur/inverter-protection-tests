"""Simulated inverter protection function.

This is a simplified model written for practising requirements-based testing.
It is not real product firmware. See requirements.md for the specification.
"""

from dataclasses import dataclass, field
from enum import Enum


class State(Enum):
    STANDBY = "STANDBY"
    RUNNING = "RUNNING"
    FAULT = "FAULT"


class FaultCode(Enum):
    OV = "OV"  # overvoltage
    UV = "UV"  # undervoltage
    OT = "OT"  # overtemperature
    OC = "OC"  # over-current


@dataclass(frozen=True)
class FaultRecord:
    code: FaultCode
    time_ms: int


# Limits (see requirements.md)
OV_LIMIT_V = 1000.0
OV_FILTER_MS = 3
UV_LIMIT_V = 400.0
UV_FILTER_MS = 3
START_MIN_V = 450.0
START_MAX_V = 950.0
DERATE_START_C = 85.0
OT_TRIP_C = 100.0
START_MAX_C = 80.0
OC_LIMIT_A = 500.0
OC_FILTER_MS = 2


@dataclass
class Inverter:
    """Protection logic, executed once per 1 ms control cycle via step()."""

    state: State = State.STANDBY
    active_fault: FaultCode | None = None
    fault_log: list[FaultRecord] = field(default_factory=list)
    time_ms: int = 0
    dc_voltage: float = 700.0
    temperature_c: float = 25.0
    _ov_count: int = 0
    _uv_count: int = 0
    _oc_count: int = 0

    # ---- commands -------------------------------------------------------

    def start(self) -> bool:
        """Request start. Returns True if the inverter starts (REQ-08)."""
        if self.state is not State.STANDBY:
            return False
        if not (START_MIN_V <= self.dc_voltage <= START_MAX_V):
            return False
        if self.temperature_c > START_MAX_C:
            return False
        self.state = State.RUNNING
        return True

    def stop(self) -> None:
        if self.state is State.RUNNING:
            self.state = State.STANDBY

    def reset(self) -> bool:
        """Clear a latched fault if conditions allow it (REQ-07)."""
        if self.state is not State.FAULT:
            return False
        if not self._conditions_ok():
            return False
        self.state = State.STANDBY  # never straight back to RUNNING
        self.active_fault = None
        self._ov_count = 0
        self._uv_count = 0
        self._oc_count = 0
        return True

    # ---- control cycle --------------------------------------------------

    def step(self, dc_voltage: float, temperature_c: float, current_a: float = 0.0) -> None:
        """Run one 1 ms control cycle with new measurements."""
        self.time_ms += 1
        self.dc_voltage = dc_voltage
        self.temperature_c = temperature_c

        if self.state is State.FAULT:
            return  # latched until reset (REQ-06)

        # Overtemperature: immediate trip, same cycle (REQ-05)
        if temperature_c >= OT_TRIP_C:
            self._trip(FaultCode.OT)
            return

        # Overvoltage with 3 ms filter (REQ-01, REQ-02)
        self._ov_count = self._ov_count + 1 if dc_voltage > OV_LIMIT_V else 0
        if self._ov_count >= OV_FILTER_MS:
            self._trip(FaultCode.OV)
            return

        # Undervoltage, only while running (REQ-03)
        if self.state is State.RUNNING:
            self._uv_count = self._uv_count + 1 if dc_voltage < UV_LIMIT_V else 0
            if self._uv_count >= UV_FILTER_MS:
                self._trip(FaultCode.UV)
                return
        else:
            self._uv_count = 0

        # Over-current with 2 ms filter, only while running (REQ-10)
        if self.state is State.RUNNING:
            self._oc_count = self._oc_count + 1 if current_a > OC_LIMIT_A else 0
            if self._oc_count >= OC_FILTER_MS:
                self._trip(FaultCode.OC)
                return
        else:
            self._oc_count = 0

    # ---- outputs --------------------------------------------------------

    @property
    def power_limit_pct(self) -> float:
        """Allowed output power in percent (REQ-04)."""
        if self.state is not State.RUNNING:
            return 0.0
        t = self.temperature_c
        if t <= DERATE_START_C:
            return 100.0
        if t >= OT_TRIP_C:
            return 0.0
        return 100.0 * (OT_TRIP_C - t) / (OT_TRIP_C - DERATE_START_C)

    # ---- internals ------------------------------------------------------

    def _trip(self, code: FaultCode) -> None:
        self.state = State.FAULT
        self.active_fault = code
        self.fault_log.append(FaultRecord(code, self.time_ms))  # REQ-09

    def _conditions_ok(self) -> bool:
        return (
            UV_LIMIT_V <= self.dc_voltage <= OV_LIMIT_V
            and self.temperature_c < DERATE_START_C
        )
