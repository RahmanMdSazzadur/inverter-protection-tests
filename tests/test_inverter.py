"""Requirements-based tests for the simulated inverter protection function.

Each test is named and tagged after the requirement it verifies.
Techniques used: boundary values, timing checks, negative tests and
state-transition tests.
"""

import pytest

from conftest import run_cycles
from inverter_sim import FaultCode, Inverter, State


# ---------------------------------------------------------------- REQ-01
@pytest.mark.req("REQ-01")
def test_req01_overvoltage_trips_within_10ms(running):
    for ms in range(1, 11):
        running.step(1050.0, 25.0)
        if running.state is State.FAULT:
            break
    assert running.state is State.FAULT
    assert running.active_fault is FaultCode.OV
    assert ms <= 10


@pytest.mark.req("REQ-01")
@pytest.mark.parametrize(
    "voltage, should_trip",
    [(999.9, False), (1000.0, False), (1000.1, True)],
    ids=["999.9V", "1000.0V", "1000.1V"],
)
def test_req01_overvoltage_threshold_boundary(running, voltage, should_trip):
    run_cycles(running, 10, voltage)
    assert (running.state is State.FAULT) is should_trip


@pytest.mark.req("REQ-01")
def test_req01_overvoltage_also_trips_in_standby(inv):
    run_cycles(inv, 10, 1100.0)
    assert inv.active_fault is FaultCode.OV


# ---------------------------------------------------------------- REQ-02
@pytest.mark.req("REQ-02")
@pytest.mark.parametrize("spike_ms", [1, 2])
def test_req02_short_spike_does_not_trip(running, spike_ms):
    run_cycles(running, spike_ms, 1200.0)
    run_cycles(running, 5, 700.0)
    assert running.state is State.RUNNING


@pytest.mark.req("REQ-02")
def test_req02_spike_of_3ms_trips(running):
    run_cycles(running, 3, 1200.0)
    assert running.active_fault is FaultCode.OV


@pytest.mark.req("REQ-02")
def test_req02_repeated_short_spikes_do_not_accumulate(running):
    for _ in range(5):
        run_cycles(running, 2, 1200.0)
        run_cycles(running, 1, 700.0)
    assert running.state is State.RUNNING


# ---------------------------------------------------------------- REQ-03
@pytest.mark.req("REQ-03")
def test_req03_undervoltage_trips_while_running(running):
    run_cycles(running, 10, 350.0)
    assert running.active_fault is FaultCode.UV


@pytest.mark.req("REQ-03")
@pytest.mark.parametrize(
    "voltage, should_trip",
    [(400.0, False), (399.9, True)],
    ids=["400.0V", "399.9V"],
)
def test_req03_undervoltage_threshold_boundary(running, voltage, should_trip):
    run_cycles(running, 10, voltage)
    assert (running.state is State.FAULT) is should_trip


@pytest.mark.req("REQ-03")
def test_req03_low_voltage_in_standby_is_not_a_fault(inv):
    run_cycles(inv, 10, 100.0)
    assert inv.state is State.STANDBY


# ---------------------------------------------------------------- REQ-04
@pytest.mark.req("REQ-04")
@pytest.mark.parametrize(
    "temp, expected_pct",
    [(25.0, 100.0), (85.0, 100.0), (88.0, 80.0), (92.5, 50.0), (99.0, 6.6667)],
)
def test_req04_linear_derating(running, temp, expected_pct):
    running.step(700.0, temp)
    assert running.state is State.RUNNING
    assert running.power_limit_pct == pytest.approx(expected_pct, abs=0.01)


@pytest.mark.req("REQ-04")
def test_req04_derating_is_monotonic(running):
    limits = []
    for tenth in range(850, 1000, 5):  # 85.0 to 99.5 °C
        running.step(700.0, tenth / 10)
        limits.append(running.power_limit_pct)
    assert all(a >= b for a, b in zip(limits, limits[1:]))


# ---------------------------------------------------------------- REQ-05
@pytest.mark.req("REQ-05")
def test_req05_overtemperature_trips_in_same_cycle(running):
    running.step(700.0, 100.0)
    assert running.active_fault is FaultCode.OT


@pytest.mark.req("REQ-05")
def test_req05_just_below_trip_keeps_running(running):
    running.step(700.0, 99.9)
    assert running.state is State.RUNNING


# ---------------------------------------------------------------- REQ-06
@pytest.mark.req("REQ-06")
@pytest.mark.parametrize(
    "fault_voltage, fault_temp, code",
    [(1100.0, 25.0, FaultCode.OV), (300.0, 25.0, FaultCode.UV), (700.0, 105.0, FaultCode.OT)],
    ids=["OV", "UV", "OT"],
)
def test_req06_fault_stays_latched_after_conditions_recover(running, fault_voltage, fault_temp, code):
    run_cycles(running, 5, fault_voltage, fault_temp)
    assert running.active_fault is code
    run_cycles(running, 1000, 700.0, 25.0)  # one second of normal conditions
    assert running.state is State.FAULT
    assert running.active_fault is code


# ---------------------------------------------------------------- REQ-07
@pytest.mark.req("REQ-07")
def test_req07_reset_refused_while_condition_persists(running):
    run_cycles(running, 5, 1100.0)
    assert running.reset() is False
    assert running.state is State.FAULT


@pytest.mark.req("REQ-07")
def test_req07_reset_goes_to_standby_not_running(running):
    run_cycles(running, 5, 1100.0)
    run_cycles(running, 5, 700.0)
    assert running.reset() is True
    assert running.state is State.STANDBY
    assert running.active_fault is None


@pytest.mark.req("REQ-07")
def test_req07_no_restart_without_start_command(running):
    run_cycles(running, 5, 1100.0)
    run_cycles(running, 5, 700.0)
    running.reset()
    run_cycles(running, 100, 700.0)
    assert running.state is State.STANDBY
    assert running.start() is True
    assert running.state is State.RUNNING


@pytest.mark.req("REQ-07")
def test_req07_reset_refused_while_still_hot(running):
    running.step(700.0, 101.0)
    run_cycles(running, 5, 700.0, 90.0)  # cooled below trip but still derating range
    assert running.reset() is False


# ---------------------------------------------------------------- REQ-08
@pytest.mark.req("REQ-08")
def test_req08_start_refused_during_fault(running):
    # Conditions are back to normal, so only the latched fault can block
    # the start. (Found by tools/mutation_check.py: starting while still at
    # 1100 V hid this case behind the voltage-window check.)
    run_cycles(running, 5, 1100.0)
    run_cycles(running, 5, 700.0)
    assert running.state is State.FAULT
    assert running.start() is False
    assert running.state is State.FAULT


@pytest.mark.req("REQ-08")
@pytest.mark.parametrize(
    "voltage, temp, allowed",
    [
        (449.9, 25.0, False),
        (450.0, 25.0, True),
        (950.0, 25.0, True),
        (950.1, 25.0, False),
        (700.0, 80.0, True),
        (700.0, 80.1, False),
    ],
)
def test_req08_start_window_boundaries(voltage, temp, allowed):
    inv = Inverter()
    inv.step(voltage, temp)
    assert inv.start() is allowed


# ---------------------------------------------------------------- REQ-09
@pytest.mark.req("REQ-09")
def test_req09_each_fault_is_logged_with_code_and_time(running):
    run_cycles(running, 5, 1100.0)          # OV trips at t = 3 ms
    run_cycles(running, 2, 700.0)
    running.reset()
    running.start()
    running.step(700.0, 100.0)              # OT trips at t = 8 ms
    codes = [r.code for r in running.fault_log]
    times = [r.time_ms for r in running.fault_log]
    assert codes == [FaultCode.OV, FaultCode.OT]
    assert times == [3, 8]


# ---------------------------------------------------------------- REQ-10
@pytest.mark.req("REQ-10")
def test_req10_overcurrent_trips_within_5ms(running):
    for ms in range(1, 6):
        running.step(700.0, 25.0, 600.0)
        if running.state is State.FAULT:
            break
    assert running.active_fault is FaultCode.OC
    assert ms <= 5


@pytest.mark.req("REQ-10")
@pytest.mark.parametrize(
    "current, should_trip", [(500.0, False), (500.1, True)], ids=["500.0A", "500.1A"]
)
def test_req10_overcurrent_threshold_boundary(running, current, should_trip):
    for _ in range(10):
        running.step(700.0, 25.0, current)
    assert (running.state is State.FAULT) is should_trip


@pytest.mark.req("REQ-10")
def test_req10_one_ms_spike_is_ignored(running):
    running.step(700.0, 25.0, 900.0)
    for _ in range(5):
        running.step(700.0, 25.0, 100.0)
    assert running.state is State.RUNNING


@pytest.mark.req("REQ-10")
def test_req10_overcurrent_ignored_in_standby(inv):
    for _ in range(10):
        inv.step(700.0, 25.0, 900.0)
    assert inv.state is State.STANDBY
