# Data Contracts

This page records the data formats, fields, and time semantics that users can rely on. The relevant sections describe limitations on physical orientation, coordinate systems, extrinsics, and hardware synchronization.

See [API Reference](api-reference.md) for interface structures and ownership, and [non-ROS Usage](../usage/non-ros-demo.md) or [ROS2 Usage](../usage/ros2-demo.md) for configuration and usage steps.

## Camera Images and RTSP

| Item | Contract |
|---|---|
| `libsc132.so` / camera callback raw frame | NV12; native `1280x1088` or scaled `640x480`/`720x480`/`1280x720`; rotation `0/180` keeps width/height unchanged, `90/270` swaps width/height |
| RTSP external stream | H.264 default; H.265 supported |
| FOV | Camera A/B retain horizontal `148.4°`/`115.6°`, vertical `126.6°`/`96.8°`, diagonal `193.8°`/`157.2°`. |
| camera FPS | Default `30fps`, supports `25fps`, `30fps`, `40fps`, `50fps`, and `60fps`; other values rejected before startup side effects |
| RTSP path | `/PRR` |
| Port mapping | CAM1..CAM4 map respectively to software cam0..cam3 and `554/555/556/557`. |

The `libsc132.so` callback exposes NV12 raw frames, while RTSP carries H.264/H.265 encoded video. Frame information includes `width`, `height`, `stride`, `vstride`, Y/UV virtual/physical addresses, and sizes. Rotation `90/270` swaps dimensions; consumers must use each frame's metadata and stride/size rather than assume compact `1280x1088`.

For complete C declarations, field-by-field meanings, NV12 row layout, and reference lifetime, see the {ref}`API Image Output Structure Reference <camera-output-structures>`.

Only full four-camera operation or single-sensor diagnostics is supported, not 2/3-camera combinations; rotation `180` requires `30fps`. Scaling supports the discrete sizes above, not arbitrary dimensions.

## Frame Set Fields

| Field | Meaning |
|---|---|
| `camera_count` | Number of cameras in the current frame group; full four-camera is `4`. |
| `group_id` | Frame-group sequence number. |
| `group_timestamp_ns` | Frame-group timestamp in `ns`. |
| `max_skew_ns` | Difference between the earliest and latest trigger-time estimates in the group, in `ns`. |
| `items[i].camera_id` | Software ID `0..3`, mapping respectively to physical CAM1..CAM4. |
| `items[i].frame_id` | Normalized frame ID. |
| `items[i].timestamp_ns` | Single-channel frame timestamp in `ns`. |

`sc132_frame_set_config_t.max_skew_ns` sets the largest trigger-capture time difference allowed within one frame group, default `10000000 ns (10ms)`. Frames exceeding it are not combined into an output group. This threshold does not specify exposure alignment accuracy.

## Trigger Modes

| Mode | Current status | Public contract |
|---|---|---|
| `vin_lpwm` | Only supported camera trigger | Timestamps represent estimated trigger time; missing valid capture information stops acquisition without arrival-time fallback. |

V2 cameras use the `official` timestamp path only, delivering LPWM trigger-time estimates as `CLOCK_REALTIME` Unix nanoseconds. This is neither frame arrival, callback time, nor exposure midpoint. Invalid capture-time metadata or failed timestamp processing stops capture; there is no fallback to current time.

`SC132_GROUP_TIMING_VALID=0` and `SC132_GROUP_UNCERTAINTY_NS=UINT32_MAX` mean unknown physical error, not invalid images or proof of synchronization. By default, the first 30 warmup frames per camera are not delivered. Every delivered frame, including the first with warmup disabled, requires valid timing metadata.

Group time is the minimum delivered channel timestamp. `max_skew_ns` is the span of trigger-time estimates within the group, not exposure or camera/IMU alignment accuracy. Non-ROS diagnostics, RTSP input times, saved images, and ROS2 images use the delivered timestamps. Timestamps follow system-clock corrections, including backward steps.

Capture still groups frames using `max_skew_ns` and frame IDs and checks frame timeouts. Recording also requires valid settings for the selected format and sufficient queue capacity. Timestamp differences, processing errors, or excessive load can cause dropped groups or capture failure; realtime timestamps do not bypass these checks.

### Per-frame Exposure Observations

`sc132_frame_info_t.exposure` holds the latest ISP exposure observation, fixed for that frame. `status=1` (ESTIMATED) is an estimate, not proof of the exposure actually applied to that frame, and has no error bound. Adjacent values can differ substantially during automatic exposure convergence or abrupt lighting changes. An unavailable observation sets `status=0` (UNAVAILABLE) and zeros all other fields rather than carrying forward an old value. Image delivery continues in the default configuration.

| Field | Meaning |
|---|---|
| `status` | `0` unavailable (all other exposure fields zero); `1` latest ISP estimate, without accuracy or applied-frame guarantees. |
| `duration_ns` | SDK integration seconds converted to ns, not host waiting/arrival latency. |
| `source_frame_id` / `source_timestamp` | Current SDK identity; timestamp is opaque, not RAW or realtime. Compare with `raw_frame_id` diagnostically, not as proof of the applied-parameter frame. |
| `observed_raw_ns` | Query completion in `CLOCK_MONOTONIC_RAW`, not exposure start/end. |

Bag `/cameraN/frame_metadata` and tee `camN/frames.jsonl` preserve `exposure`. MP4 `exposure.jsonl` records camera identity, raw/normalized frame IDs, group ID, group/per-camera delivered times, and exposure. It can contain input frames not saved by the encoder: join the camera's timestamp CSV using `group_timestamp_ns // 1000 * 1000`, not source frame ID as a file index. ROS2 `/robobaton/camN/exposure` (`std_msgs/msg/String`, Reliable KeepLast(8)) publishes `robobaton_exposure_v1` JSON with `camera_id/sequence/frame_id/raw_frame_id/timestamp_ns/exposure`; join by camera and Image `header.stamp`. Clock steps may repeat stamps, so preserve sequence and acquisition boundaries. Parse integer JSON losslessly.

MP4 sidecar top-level keys are `camera_id/raw_frame_id/frame_id/group_id/group_timestamp_ns/camera_timestamp_ns/exposure`. Its per-camera delivered-time field is named `camera_timestamp_ns`, unlike `timestamp_ns` in ROS2 JSON. Check `exposure.status` before using `duration_ns`; do not use `source_timestamp` to align Unix time.

(manual-exposure)=
### Startup-only Manual Exposure Configuration

Non-ROS `sensor_demo` accepts boolean `camera.auto_exposure`, default `true`, and integer microseconds `camera.exposure_time_us`, default `2000`, with valid input `1..4294967295`. Zero, negatives, fractions, overflow, trailing text, and invalid booleans are rejected before startup. Auto mode ignores the duration and retains automatic exposure. Manual mode requests the specified exposure duration for each enabled camera and fixes analog, sensor digital, and ISP gains to `1x` for repeatable calibration. The SDK/profile limits the usable range: rejected settings fail startup without silent fallback to auto.

The library reads `SC132_AUTO_EXPOSURE=1|0` and decimal `SC132_EXPOSURE_TIME_US` once at each `sc132_start_frame_set()` startup, defaulting to `1` / `2000` when unset. `sensor_demo` always writes explicit or default YAML options into the environment, overriding inherited values; omitting YAML keys does not preserve environment control. Settings are startup-only: stop and restart the application after changes. See the {ref}`non-ROS YAML Configuration <non-ros-yaml>` for examples.

Manual mode discards `3` transition frames per camera even when normal warmup is disabled. Bag `/robobaton/session_config` fields `auto_exposure` / `exposure_time_us` record requested values, not measured exposure. Manual settings do not change timestamp semantics, C ABI, or SONAME.


## IMU

Before using the IMU, ensure the device runs the official system release matched to the current application. Follow [System Flashing](../ops/system-flashing.md) to update the system. Rebuilding or deploying applications alone does not update the system and cannot replace a required system upgrade. Use matching applications, public headers, and runtime libraries. For startup failures, follow [Troubleshooting and Upgrades](../ops/fix-and-upgrade.rst) rather than mixing application and library versions.

| Item | Contract |
|---|---|
| ABI | Use matching public headers and runtime libraries; see [API Reference](api-reference.md) for versions and linking requirements. |
| Native ODR | `25/50/100/200/400/800/1600Hz`, default `800Hz`; reject other values without resampling |
| FIFO watermark | Fixed at `1` |
| Buffer capacity | Default `buffer_capacity=4096`; power of two in `256..8192` only |
| Invalid six-axis payload policy | Default `allow-counted` counts and continues; `strict` fails on invalid payloads. Not a timestamp-precision policy |
| Timestamp | Fixed to `host` in applications and `ICM42670_TIMESTAMP_MODE_HOST=0` in the C configuration |

| Field | Units and semantics |
|---|---|
| `session_generation` / `sample_sequence` | Session identity and FIFO packet sequence; use sequence for order and never mix sessions |
| `sample_monotonic_ns` | `CLOCK_MONOTONIC` host-time estimate, not Unix time or a measured physical sampling edge |
| `observation_monotonic_ns` | Host observation in the same MONOTONIC domain; its difference from sample time does not measure physical sampling latency |
| `estimated_period_ns` | Host-estimated period, not a measured chip timestamp |
| `evidence_id` / `burst_flags` | In-session burst identity; bit `1` denotes an ordinary successful burst, bit `2` a STOP tail |
| `burst_complete_raw_ns` | Separate `CLOCK_MONOTONIC_RAW` burst-completion observation; shared within a burst. Never subtract it directly from MONOTONIC fields |
| `timestamp_source` | `1=IRQ`, `2=SERVICE`; SERVICE identifies a service-time estimate without IRQ, not a hardware sampling edge |
| `packet_flags` | Low three bits are accel/gyro/temperature valid (`1/2/4`) |
| `temperature_c` / `accel_mps2[3]` / `gyro_rps[3]` | Celsius, `m/s^2`, `rad/s`; `raw` retains original six-axis/temperature values |
| `timestamp_mode` | `0` in the C sample, `host` in JSON/CSV |
| `fifo_tmst` | Raw low 16 FIFO bits, or the delta in microseconds in FSYNC-tagged packets; zero-extended u32, not Unix time |
| `sample_raw_ns` | `0` |
| `timestamp_uncertainty_ns` | `UINT32_MAX` (unknown physical error) |

### Independent FSYNC diagnostics

`fsync_diagnostics` accepts `0/1`, default `1`. Non-ROS uses `imu.fsync_diagnostics: true|false` or `--imu-fsync-diagnostics on|off`; ROS2 uses the read-only startup bool `imu_fsync_diagnostics`. Stop normally and restart to change it. The standalone reader uses `--fsync-diagnostics on|off`; `imu_reader_demo` uses `--imu-fsync-diagnostics on|off`.

Samples provide six diagnostic fields: `fifo_header`, `fsync_flags`, `fsync_sequence`, `fsync_raw_ns`, `fsync_uncertainty_ns`, and `fsync_delta_us`. `fifo_header` retains the raw packet header; applications should use `fsync_flags` to interpret diagnostic status, with bits `1=ENABLED`, `2=TAGGED`, `4=TIME_VALID`, and `8=UNRESOLVED`. For FSYNC-tagged samples, `fifo_tmst` and `fsync_delta_us` are microsecond deltas, not absolute sample times. Ordinary samples have event sequence zero; tagged events have `fsync_sequence` increasing within the session. An invalid edge time has `fsync_raw_ns=0` and `fsync_uncertainty_ns=UINT32_MAX`, never interpreted as zero error.

`fsync_raw_ns` is an independent RAW-clock edge diagnostic. It neither corrects IMU timestamps nor associates camera frames automatically. `UNRESOLVED` means the event has no usable edge time; ordinary capture continues. Bag/ROS2 timing topics and MP4 `imu.csv` retain all six fields without a separate FSYNC file. These diagnostics do not bound per-frame latency, change the LPWM waveform, or guarantee physical synchronization within 1 ms.

### Web Attitude Preview Inputs

`GET /api/v1/info` returns the software version `version` and the current application-session identifier `application_session_id`.

The `sensor_demo` IMU SSE uses **`schema_version: 2`**, without `sample_timestamp_ns` / `host_timestamp_ns` aliases. SSE `session_id` matches `/api/v1/info.application_session_id` as the application-session identity; `source_generation` identifies the IMU acquisition session, and `sample_sequence` is the native sample sequence. There is no SSE field named `sequence`. Every u64 field is a decimal string to avoid JavaScript precision loss.

SSE retains `sample_realtime_ns`, `sample_monotonic_ns`, `sample_raw_ns`, `observation_monotonic_ns`, `burst_complete_raw_ns`, `estimated_period_ns`, `source_generation`, `evidence_id`, `burst_flags`, `packet_flags`, `timestamp_source`, `fifo_tmst`, and the clock-conversion observation fields listed below. `timestamp_mode` is `host`; `timestamp_uncertainty_ns` is JSON `null`, meaning there is no known physical timing-error bound. Never subtract RAW and MONOTONIC directly.

The three-element `attitude_accel_mps2` and `attitude_gyro_rps` arrays are only for browser attitude preview. They do not change the original six-axis data, sampling rate, or recordings.

Attitude-preview arrays are low-pass filtered, not single raw observations; the default 800→50Hz configuration has about 64ms low-frequency group delay. The timestamp identifies the current input sample without compensating for filter delay. Invalid input produces JSON `null` attitude-array elements. Non-increasing timestamps, a sequence reset, or native-sample gaps over 100ms restart the preview without synthesizing missing samples. The preview does not provide bias calibration, absolute heading, or removal of vibration-rectification error.

The library and standalone readers do not convert to Unix time. `IMU_TIMING_SUMMARY` separates the MONOTONIC timestamp rate `timestamp_hz` from the independent acquisition rate `acquisition_hz`; the latter requires `acquisition_valid=yes` and at least two ordinary bursts. Neither rate alone proves accuracy or completeness.

### Output Realtime Bridge and Timing Metadata

Recording and ROS2 use paired MONOTONIC and REALTIME observations to convert `sample_monotonic_ns` to realtime without rewriting native fields; a failed clock conversion fails output. `bridge_uncertainty_ns` is the clock-observation window's half-width rounded up, not a physical-error bound. Output retains backward wall-clock steps.

Bag `/imu/data` and ROS2 IMU/Temperature `Header.stamp` use the explicitly converted realtime. Bag `/robobaton/imu/timing` (`std_msgs/String`) and the same ROS2 topic (`std_msgs/msg/String`, Reliable KeepLast(256)) retain per-sample `robobaton_imu_timing_v3` JSON:

- Clock declarations: `sample_clock` and `bridge_clock` are `CLOCK_MONOTONIC`, `output_clock=CLOCK_REALTIME`, and `burst_complete_clock=CLOCK_MONOTONIC_RAW`;
- Identity: `generation`, `sample_sequence`, `evidence_id`, `burst_flags`;
- Times and origin: `sample_monotonic_ns`, `sample_realtime_ns`, `burst_complete_raw_ns`, `observation_monotonic_ns`, `estimated_period_ns`, `timestamp_source`, `packet_flags`, `timestamp_mode`, `fifo_tmst`, `sample_raw_ns`, and `timestamp_uncertainty_ns`;
- Clock-conversion observations: `bridge_monotonic_ns`, `bridge_raw_ns` (zero), `bridge_realtime_ns`, and `bridge_uncertainty_ns`, recording the paired clock values and observation window used for conversion.

MP4 `imu.csv` also retains realtime, native times, identity (`session_generation`), burst, origin, clock-conversion observations, temperature, and raw six-axis data. FSYNC diagnostics do not associate triggers with camera frames. A common Unix epoch does not establish physical synchronization.

Parse JSON timestamps and sequences losslessly as integers. Epoch nanoseconds exceed IEEE-754's safe integer range; ordinary JavaScript `JSON.parse` rounds them, so use a lossless integer parser.

### STOP, ACK, and Final Health

Callbacks run serially and borrow the sample until return. They must not throw or call stop/destroy; `user_data` must remain alive until stop returns. Samples may still arrive during stop, so asynchronous processing threads must keep accepting samples and draining the queue rather than closing it before stop returns. `--count N` is a stop-request threshold, and final counts may exceed N. Repeated stop retains final diagnostics.

`icm42670_get_runtime_health` can return obtained terminal diagnostics even after stop reports failure; never replace failed-stop fields with zero and call them healthy. See [API Reference](api-reference.md) for interfaces, fields, and integration requirements.

To determine whether capture ended normally, evaluate stop/health statuses, nonzero generation, final errors, counts, sequences, and actual received/saved sample totals together. `transport_complete=1` covers only complete delivery within the stopping scope: it does not cancel fatal errors or establish delivery of every physical sample. `unknown_hardware_tail` identifies physical samples at the stop boundary whose completeness cannot be checked. `allow-counted` counts invalid payloads and continues, so it does not mean zero loss; strict fails on invalid payloads but does not guarantee physical timing precision. A missing CLI final summary leaves normal completion unconfirmed.

`accel_mps2` is `[X,Y,Z]`. This interface does not define these axes' directions or signs relative to the main board or cameras, and provides no corresponding coordinate transform, TF, or extrinsics.

## non-ROS Save Output

| Output | Contract |
|---|---|
| ROS bag | `sensor_demo --record-bag <absolute .bag>` saves four-channel JPEG images, camera parameters, and IMU data; unfinished or abnormally terminated recordings use an explicit `.partial.bag` recovery file. |
| MP4 session | Four H.264 MP4s, four timestamp CSVs, extended `imu.csv`, input `exposure.jsonl`, `camera_params.yaml`, `session_status.json`, `publication_receipt.json`; no FSYNC file. |
| MP4 path conflict | When the configured final directory or a same-named `.partial` already exists, the actual output automatically switches to the sibling `<name>-YYYYMMDDTHHMMSSZ[-NNNN]`; follow `SENSOR_MP4_RESULT path=`. |
| `.partial` | Keeps the recovery namespace; a `.partial` MP4 session can be extracted for inspection but is not declared complete. |

MP4 requires H.264, full mask `0x0f`, and no simultaneous bag/frame-skip. `cameraN_timestamps.csv` associates encoded frames by `frame_index` with microsecond-quantized realtime group times. Match exposure input observations by camera/group time, not source `frame_id` as an encoded-frame index. To determine whether the session files are complete, also check that `publication_receipt.json` matches all four MP4/CSV pairs.

Bag payload stamps are separate from record time: image and first-frame CameraInfo `header.stamp` preserve realtime camera captures; IMU payloads retain realtime sample stamps. Bag record time is `CLOCK_REALTIME` at writing, not sampling. Backward clock steps are preserved rather than clamped. Session config declares `camera_timestamp_domain`, `imu_timestamp_domain`, and `record_timestamp_domain` all as `"realtime"`.

Bag `/robobaton/session_config` also records `camera_timestamp_path: official` and `imu_timestamp_mode: host`.

MP4 CSV indexes use the realtime system timeline, subject to the precision and per-camera distinction above; container playback remains relative/nominal, not Unix epoch. A backward step unsupported by the encoder/container produces an error and incomplete files rather than fabricated increasing times. Complete system-clock synchronization before continuous recording.

Bag and MP4 determine recording completeness separately. Bag complete does not independently establish zero invalid acquisition payloads. Dynamic MP4's `imu_health_scope=callback_window` covers only the recording's callback window and cannot determine completeness outside it. Startup-auto sessions use `imu_health_scope=producer_session` and require final health after normal application exit. Check valid health results, sequence continuity, received/saved totals, and error counts, not just file readability. Completeness within the stopping scope is not all-physical-sample completeness; check exposure coverage separately. See [Saving Data](../usage/save-data-guide.md).

Bag overload retains/drops complete four-camera groups together. The default minimum interval `10` uses contiguous `source_group_order`, not `group_id`. Without a candidate satisfying the drop rules, capture stops and drains to a readable partial bag with nonzero exit. Every group drop means `data_complete=false`; the drop policy cannot restore discarded source data. Intentional alternate saving explicitly requires minimum interval `2`; see [Saving Queue Diagnostics](../usage/save-data-guide.md).

`rosbag_info.py --freq` measures record time; `--header-freq` separately reports saved-message `Header.stamp`. Neither alone proves lossless acquisition. Compare acquisition, received, recorded, and readback counts separately; continuous saved sequences can still omit source head/tail data.

## ROS2 Topics

| Topic | Message type | Contract |
|---|---|---|
| `/robobaton/cam0..3/image_raw` | `sensor_msgs/msg/Image` | Four raw NV12 images, `encoding="nv12"`. |
| `/robobaton/cam0..3/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | Standard compressed transport JPEG. |
| `/robobaton/cam0..3/camera_info` | `sensor_msgs/msg/CameraInfo` | Only contains the current frame width/height; calibration fields are empty. |
| `/robobaton/cam0..3/exposure` | `std_msgs/msg/String` | `robobaton_exposure_v1` frozen per-frame ISP observations; `status=1` is an estimate, not a guarantee of the frame to which the sensor applied the setting. |
| `/robobaton/imu/data` | `sensor_msgs/msg/Imu` | ICM-42670-P gyro/accel; orientation unavailable. |
| `/robobaton/imu/temperature` | `sensor_msgs/msg/Temperature` | ICM-42670-P temperature, reusing the IMU sample stamp. |
| `/robobaton/imu/timing` | `std_msgs/msg/String` | Per-sample `robobaton_imu_timing_v3`, retaining native timestamps and the clock observations used to convert to realtime. |

ROS2 QoS:

| Data | QoS |
|---|---|
| raw Image | Reliable + KeepLast(8) |
| compressed Image | Follows the raw publisher, also Reliable + KeepLast(8) |
| CameraInfo | Reliable + Transient Local + KeepLast(1) |
| Exposure | Reliable + KeepLast(8) |
| IMU timing | Reliable + KeepLast(256), active with IMU |
| IMU | `SensorDataQoS`, keep last 100 |
| Temperature | `SensorDataQoS`, keep last 10 |

ROS2 raw `Image.step` is the row stride; `data.size()` includes Y/UV buffer alignment space and may be larger than compact `width * height * 3 / 2`. Subscribers must not index the UV plane directly under the compact-NV12 assumption.

ROS2 Headers are not publication time. Camera timestamps are realtime trigger-time estimates; IMU/Temperature use realtime converted from native MONOTONIC time. Timing JSON retains native MONOTONIC, independent RAW, mode, identity, and clock-conversion observations. Backward wall-clock steps remain visible; there is no conversion to simulation `/clock`. A common epoch does not establish physical synchronization.

ROS2 provides no RTSP, TF extrinsics, calibration, or trigger-to-sample association. Prefer compressed for general visualization; RGB/BGR tools may not display NV12 directly.

## UART

| Item | Contract |
|---|---|
| Default device | `/dev/ttyS1` |
| Switchable example | `/dev/ttyS7` or another site device |
| Baud rate | `serial_port_demo` defaults to `115200`; DEBUG_UART uses `921600`. |
| serial_port_demo data format | 8N1, raw, no flow control |
| demo modes | `tx`, `rx`, `txrx`, `echo` |
| UART1/UART7 TX/RX signal logic level | `3.3V`; DEBUG_UART uses `1.8V`. |
| UART1/UART7 power pins | Pin 1 is the 3V3 power pin; leave it disconnected by default. No rated-load or hot-plug specifications are provided: do not use it to power peripherals or connect/disconnect it while powered. Wire with power off, leave adapter VCC disconnected, and prevent reverse feed. |

UART1 uses CN1 GH1.25 4-pin and `/dev/ttyS1`; UART7 uses CN2 GH1.25 5-pin and `/dev/ttyS7`. UART7 pin 4 is the independent PPS input, enabled by default without RX/TX mux switching; discover the enumerated PPS device. See the {ref}`Interface Wiring Diagram <wiring-diagram>` for pin numbers and signal order, and check orientation against physical labeling before crimping. DEBUG_UART is not a user serial port. Wire with power off after checking TX/RX/GND, peer voltage, and common ground; leave adapter VCC disconnected and prevent reverse feed. See [Hardware Connection and Safety](../getting-started/hardware-and-safety.md#uart).
