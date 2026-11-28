# Software requirements: inverter protection function

These requirements describe a **simulated** inverter protection function. They are written in the style of a real software requirements specification. The values are realistic for a high-voltage traction inverter but are not taken from any real product.

The controller runs one control cycle every **1 ms**.

| ID | Requirement | Verification |
| --- | --- | --- |
| REQ-01 | The inverter shall enter the FAULT state with fault code `OV` within **10 ms** when the DC-link voltage stays **above 1000 V**. | Test |
| REQ-02 | Overvoltage spikes lasting **less than 3 ms** shall **not** trip the inverter (noise immunity). | Test |
| REQ-03 | While RUNNING, the inverter shall enter the FAULT state with fault code `UV` within **10 ms** when the DC-link voltage stays **below 400 V**. | Test |
| REQ-04 | Above **85 °C** the inverter shall derate its power limit linearly, from 100 % at 85 °C to 0 % at 100 °C. | Test |
| REQ-05 | At or above **100 °C** the inverter shall enter the FAULT state with fault code `OT` in the **same control cycle**. | Test |
| REQ-06 | A fault shall be **latched**: the inverter shall not leave the FAULT state on its own, even after conditions return to normal. | Test |
| REQ-07 | A reset command shall clear a fault **only** when all conditions are back within limits. After a reset the inverter shall go to STANDBY and **shall not restart** without a separate start command. | Test |
| REQ-08 | A start command shall be **refused** while a fault is active or while the DC-link voltage or temperature is outside the start limits. | Test |
| REQ-09 | Every fault shall be **logged** with its fault code and the time (ms) at which it occurred. | Test |
| REQ-10 | While RUNNING, the inverter shall enter the FAULT state with fault code `OC` within **5 ms** when the phase current stays **above 500 A**. Spikes shorter than 2 ms shall not trip. | Test |

## Limits used

| Parameter | Value |
| --- | --- |
| Overvoltage threshold | > 1000 V |
| Overvoltage filter time | 3 ms (consecutive cycles) |
| Undervoltage threshold (while running) | < 400 V |
| Undervoltage filter time | 3 ms |
| Start voltage window | 450 V to 950 V |
| Derating start | 85 °C |
| Overtemperature trip | ≥ 100 °C |
| Maximum start temperature | 80 °C |
| Over-current threshold (while running) | > 500 A |
| Over-current filter time | 2 ms |
| Reset allowed when | 400 V ≤ DC-link ≤ 1000 V and temperature < 85 °C |
