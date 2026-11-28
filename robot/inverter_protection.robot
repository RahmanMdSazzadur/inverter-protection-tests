*** Settings ***
Documentation     System-level checks of the simulated inverter protection
...               function, written as readable test scenarios.
...               Each test is tagged with the requirement it verifies.
Library           InverterLibrary.py


*** Test Cases ***
Overvoltage Trips Within 10 ms
    [Tags]    REQ-01
    Start Inverter
    Apply DC Voltage    1050    duration_ms=10
    State Should Be    FAULT
    Active Fault Should Be    OV

Short Overvoltage Spike Is Ignored
    [Tags]    REQ-02
    Start Inverter
    Apply DC Voltage    1200    duration_ms=2
    Apply DC Voltage    700     duration_ms=5
    State Should Be    RUNNING

Undervoltage Trips While Running
    [Tags]    REQ-03
    Start Inverter
    Apply DC Voltage    350    duration_ms=10
    Active Fault Should Be    UV

Power Is Derated Above 85 C
    [Tags]    REQ-04
    Start Inverter
    Apply Temperature    92.5
    State Should Be    RUNNING
    Power Limit Should Be    50

Overtemperature Trips Immediately
    [Tags]    REQ-05
    Start Inverter
    Apply Temperature    100
    Active Fault Should Be    OT

Fault Stays Latched After Recovery
    [Tags]    REQ-06
    Start Inverter
    Apply DC Voltage    1100    duration_ms=5
    Apply DC Voltage    700     duration_ms=1000
    State Should Be    FAULT

Reset Does Not Restart The Inverter
    [Tags]    REQ-07
    Start Inverter
    Apply DC Voltage    1100    duration_ms=5
    Apply DC Voltage    700     duration_ms=5
    Reset Inverter
    Apply DC Voltage    700     duration_ms=100
    State Should Be    STANDBY
    Start Inverter
    State Should Be    RUNNING

Start Is Refused Outside The Voltage Window
    [Tags]    REQ-08
    Apply DC Voltage    449
    Start Should Be Refused
    Apply DC Voltage    951
    Start Should Be Refused

Fault Is Logged With Code And Time
    [Tags]    REQ-09
    Start Inverter
    Apply DC Voltage    1100    duration_ms=3
    Fault Log Should Contain    OV    3

Over-Current Trips Within 5 ms
    [Tags]    REQ-10
    Start Inverter
    Apply Phase Current    600    duration_ms=5
    State Should Be    FAULT
    Active Fault Should Be    OC
