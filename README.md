# 5-Pump Raspberry Pi Terminal Controller

Terminal-controlled Python scheduler for **5 peristaltic pumps** driven by **5 DRV8871 motor drivers (`MC1`–`MC5`)** on a Raspberry Pi using `gpiozero` and BCM GPIO numbering.

## Hardware & Pinout

Each DRV8871 driver uses two control inputs (`IN1` and `IN2`) per pump. Setting `IN1 = HIGH` and `IN2 = LOW` runs the pump; setting both `LOW` stops/coasts it. Make sure the Raspberry Pi and pump power supply share a common **GND**.

| Pump / Driver | Wire Label & Color | BCM `GPIO#` (`in1`, `in2`) | Board `Pin#` |
| :--- | :--- | :---: | :---: |
| **Pump 1 (`MC1`)** | `MC1-1` (Blue), `MC1-2` (White) | `(17, 27)` | `11`, `13` |
| **Pump 2 (`MC2`)** | `MC2-1` (Blue), `MC2-2` (White) | `(5, 6)` | `29`, `31` |
| **Pump 3 (`MC3`)** | `MC3-1` (Blue), `MC3-2` (White) | `(13, 14)` | `33`, `35` |
| **Pump 4 (`MC4`)** | `MC4-1` (Blue), `MC4-2` (White) | `(23, 24)` | `16`, `18` |
| **Pump 5 (`MC5`)** | `MC5-1` (Blue), `MC5-2` (White) | `(12, 16)` | `32`, `36` |[span_0](start_span)[span_0](end_span)

## Installation

Install `gpiozero` on your Raspberry Pi:

```bash
sudo apt update && sudo apt install -y python3-gpiozero python3-lgpio
