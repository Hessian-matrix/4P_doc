# Time Synchronization

This chapter uniformly explains the current public time-related configuration methods for RoboBaton 4P. Different methods solve different problems: system clock calibration, external PPS edge input, and external device PTP sync must not be conflated into a single "sync".

## Current Method Overview

| Method | Main purpose | Current public entry | Key boundary |
|---|---|---|---|
| NTP | Calibrate X5 `CLOCK_REALTIME` from public or private LAN servers with automatic boot-time `ntpd`; change servers on the board or use manual recovery | [NTP Sync](ntp-sync.md) | Network path and UDP 123 required; DNS only for hostnames, Internet not mandatory; initial correction may step time |
| PPS | Bring edges through the independent IO on the UART7 5-pin connector into Linux PPS, enabled by default | [PPS Sync](pps-sync.md) | Does not automatically discipline the system clock |
| PTP | Use the X5 as a LinuxPTP master, serving time from the X5 system clock via PHC to external PTP slaves | [PTP Sync](ptp-sync.md) | The current page uses X5 master + Livox Mid-360 slave as the example |

The system automatically synchronizes with public NTP servers and displays time in `Asia/Shanghai` (UTC+08:00) by default. See [NTP Sync](ntp-sync.md) for time-source configuration, timezone checks, and synchronization status.

## How to Choose

- X5 can reach a public or private LAN NTP server and needs its system time calibrated: use **NTP**. A private server without a trusted upstream only aligns device clocks, not certified UTC; NTP cannot operate without networking.
- An external device provides a physical PPS signal and the goal is for Linux to capture that edge: use **PPS**.
- An external LiDAR or similar device needs the X5 to provide an IEEE 1588v2 PTP master: use **PTP**.

## Common Safety Boundaries

1. The time direction of the current PTP example is `CLOCK_REALTIME -> phc2sys -> eth0 PHC -> ptp4l master -> PTP slave`; PTP does not calibrate the X5 `CLOCK_REALTIME` in reverse.
2. NTP can be upstream of X5 `CLOCK_REALTIME` and must not compete with reverse PHC discipline or another system-clock owner. The manual recovery script stops `phc2sys`. To serve PTP master afterward, separately confirm the system-to-PHC direction and start/verify the PHC/PTP chain. Do not restore an owner that writes system time in reverse or run the scripts together without checking.
3. The PPS page covers Linux PPS input only; identify the enumerated node rather than assume `/dev/pps2`. Without a PPS consumer/clock-discipline configuration, PPS does not calibrate `CLOCK_REALTIME`.
4. Before running NTP/PTP configuration, exit demos, ROS2 nodes, and other timestamp-sensitive tasks first; keep `cam-service` running.
5. Before wiring PPS, confirm the 5-pin order, voltage, and common ground, and wire with power off.
6. System time sync is not the same as sampling sync. Camera, IMU, PPS, PTP, and ROS `header.stamp` are different layers; field semantics are in [Data Contracts](../development/data-contracts.md).
7. Camera `official` timestamps estimate trigger time, not actual exposure time, without a physical-accuracy guarantee. `SC132_GROUP_TIMING_VALID=0` and uncertainty `UINT32_MAX` denote unknown physical error, not invalid imagery.
8. IMU `host` is MONOTONIC sample time; `burst_complete_raw_ns` is in a separate clock domain and cannot be subtracted directly. Recording and ROS2 outputs include native time, converted REALTIME time, and conversion uncertainty. Bag record time independently records current realtime and can be affected by backward wall-clock steps. Synchronize before capture; see [Data Contracts](../development/data-contracts.md).
9. Timestamp fields do not replace checks of system-clock synchronization. After each boot, confirm the time source and synchronization state per [NTP Sync](ntp-sync.md) before starting a recording that requires UTC.

## Three Sync Methods

```{toctree}
:maxdepth: 1

ntp-sync
pps-sync
ptp-sync
```
