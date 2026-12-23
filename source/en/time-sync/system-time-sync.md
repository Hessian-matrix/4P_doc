# Time Synchronization

**To set the device clock before recording, check [NTP Sync](ntp-sync.md) first.** The device uses public NTP servers and displays time in `Asia/Shanghai` (UTC+08:00) by default. If Internet access is unavailable, specify an NTP server on your LAN.

## How to Choose

| Goal | Method | What to check |
|---|---|---|
| Set the X5 system clock | [NTP](ntp-sync.md): `ntpd` starts at boot | Requires network access on UDP 123 and DNS for hostnames. A LAN server without a trusted reference can align clocks but cannot ensure accurate UTC. |
| Receive external pulses | [PPS](pps-sync.md): dedicated input on the UART7 connector, enabled by default | Pulses carry no date and do not automatically set the clock. Identify the actual device node rather than assuming `/dev/pps2`. |
| Supply time to another device | [PTP](ptp-sync.md): X5 is the IEEE 1588v2 master, with a Livox Mid-360 as the example slave | In this configuration, the X5 supplies time, not the other way around. |

## Before Configuration

- The first NTP correction may cause a clock jump. Before changing NTP or PTP settings, stop recording and exit capture applications, ROS2 nodes, and other time-sensitive tasks. Keep `cam-service` running. For recordings that require UTC, check the time source and synchronization status after each boot.
- Only one service should adjust the system clock. In the PTP example, time flows from `CLOCK_REALTIME → phc2sys → eth0 PHC → ptp4l → slave`. The NTP recovery script stops `phc2sys`. Before restarting PTP, check the direction, then start and verify PHC and PTP synchronization. Do not run both setup scripts together or let both PHC and NTP adjust the system clock.
- Power off before wiring PPS. Check pin order, voltage, and common ground against the diagram for the 5-pin connector.

## Reading Camera and IMU Timestamps

Synchronized clocks do not mean that camera exposure and IMU sampling occurred at the same instant.

- Camera `official` timestamps estimate trigger time, not actual exposure time. `SC132_GROUP_TIMING_VALID=0` and uncertainty `UINT32_MAX` indicate an unknown physical timing error, not an invalid image.
- IMU `host` sample time uses MONOTONIC. Do not subtract `burst_complete_raw_ns` from it: the two use different clocks. Recordings and ROS2 messages include native time, converted REALTIME, and conversion uncertainty. The bag record time is read separately from the system clock and may jump backwards. See [Data Contracts](../development/data-contracts.md) for these fields and ROS `header.stamp`.

## Three Sync Methods

```{toctree}
:maxdepth: 1

ntp-sync
pps-sync
ptp-sync
```
