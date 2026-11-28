# Traceability report

Generated 2026-11-28 21:20 by `pytest`.

| Requirement | Tests | Result |
| --- | --- | --- |
| REQ-01 | test_req01_overvoltage_trips_within_10ms<br>test_req01_overvoltage_threshold_boundary[999.9V]<br>test_req01_overvoltage_threshold_boundary[1000.0V]<br>test_req01_overvoltage_threshold_boundary[1000.1V]<br>test_req01_overvoltage_also_trips_in_standby | PASS (5 tests) |
| REQ-02 | test_req02_short_spike_does_not_trip[1]<br>test_req02_short_spike_does_not_trip[2]<br>test_req02_spike_of_3ms_trips<br>test_req02_repeated_short_spikes_do_not_accumulate | PASS (4 tests) |
| REQ-03 | test_req03_undervoltage_trips_while_running<br>test_req03_undervoltage_threshold_boundary[400.0V]<br>test_req03_undervoltage_threshold_boundary[399.9V]<br>test_req03_low_voltage_in_standby_is_not_a_fault | PASS (4 tests) |
| REQ-04 | test_req04_linear_derating[25.0-100.0]<br>test_req04_linear_derating[85.0-100.0]<br>test_req04_linear_derating[88.0-80.0]<br>test_req04_linear_derating[92.5-50.0]<br>test_req04_linear_derating[99.0-6.6667]<br>test_req04_derating_is_monotonic | PASS (6 tests) |
| REQ-05 | test_req05_overtemperature_trips_in_same_cycle<br>test_req05_just_below_trip_keeps_running | PASS (2 tests) |
| REQ-06 | test_req06_fault_stays_latched_after_conditions_recover[OV]<br>test_req06_fault_stays_latched_after_conditions_recover[UV]<br>test_req06_fault_stays_latched_after_conditions_recover[OT] | PASS (3 tests) |
| REQ-07 | test_req07_reset_refused_while_condition_persists<br>test_req07_reset_goes_to_standby_not_running<br>test_req07_no_restart_without_start_command<br>test_req07_reset_refused_while_still_hot | PASS (4 tests) |
| REQ-08 | test_req08_start_refused_during_fault<br>test_req08_start_window_boundaries[449.9-25.0-False]<br>test_req08_start_window_boundaries[450.0-25.0-True]<br>test_req08_start_window_boundaries[950.0-25.0-True]<br>test_req08_start_window_boundaries[950.1-25.0-False]<br>test_req08_start_window_boundaries[700.0-80.0-True]<br>test_req08_start_window_boundaries[700.0-80.1-False] | PASS (7 tests) |
| REQ-09 | test_req09_each_fault_is_logged_with_code_and_time | PASS (1 tests) |
| REQ-10 | test_req10_overcurrent_trips_within_5ms<br>test_req10_overcurrent_threshold_boundary[500.0A]<br>test_req10_overcurrent_threshold_boundary[500.1A]<br>test_req10_one_ms_spike_is_ignored<br>test_req10_overcurrent_ignored_in_standby | PASS (5 tests) |

Requirements: 10, not covered: 0
