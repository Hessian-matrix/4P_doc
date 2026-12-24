# ROS2 Demo Usage

Use ROS2 to subscribe to four cameras, IMU, and temperature in your own application. This page covers startup, configuration, and data checks. After the first launch, follow Quick Check to confirm the required topics, images, and received rates.

```{important}
ROS2 and non-ROS RTSP are two independent usage paths. The ROS2 demo does not provide RTSP; do not mix directories, headers, or `.so` between the non-ROS `/root/demo` runtime package and the ROS2 `/root/ros2_demo` install package.
```

## Feature Boundary

The ROS2 package is `robobaton_4p_ros2_demo`. Check its software version in the packaged `VERSION`/`package.xml` and program `--version` output. Common programs and configuration:

- Node: `robobaton_sensors_node`
- IMU frequency check tool: `robobaton_imu_rate_monitor`
- Launch: `launch/robobaton_sensors.launch.py`
- Default configuration: `config/robobaton_sensors.yaml`
- Install environment script: `robobaton_ros2_env.bash` in the install root, for uniformly loading the ROS2 underlay, this package's overlay, the FastDDS SHM profile, and the log-buffering setting.

Available data:

- Four raw images: `sensor_msgs/msg/Image`, encoding `nv12`.
- Four compressed images: `sensor_msgs/msg/CompressedImage`, JPEG payload; published only when there is a compressed subscriber.
- Four `sensor_msgs/msg/CameraInfo`.
- IMU: `sensor_msgs/msg/Imu`.
- Temperature: `sensor_msgs/msg/Temperature`.
- Per-frame ISP exposure observations and per-sample IMU timing JSON, for inspecting original clock timestamps and their conversion to system time.

The node does not provide RTSP or publish calibration parameters or TF. `CameraInfo` reports image dimensions only. IMU orientation is unavailable, FSYNC does not associate frames, and timestamps do not guarantee simultaneous exposure and sampling.

For calibration, stop the ROS2 node normally, then {ref}`restore browser preview <non-ros-autostart>`. Follow [Recording Calibration Data](calibration-capture.md) to record a ROS1 bag on the device page and process it on your computer.

CAM1..CAM4 map respectively to software cam0..cam3 and `/robobaton/cam0..3`. See [Hardware Connection and Safety](../getting-started/hardware-and-safety.md#camera-interface).

## Topics

| Topic | Message type | Encoding / purpose | QoS |
|---|---|---|---|
| `/robobaton/cam0/image_raw` | `sensor_msgs/msg/Image` | cam0 raw NV12 | Reliable, keep last 8 |
| `/robobaton/cam1/image_raw` | `sensor_msgs/msg/Image` | cam1 raw NV12 | Reliable, keep last 8 |
| `/robobaton/cam2/image_raw` | `sensor_msgs/msg/Image` | cam2 raw NV12 | Reliable, keep last 8 |
| `/robobaton/cam3/image_raw` | `sensor_msgs/msg/Image` | cam3 raw NV12 | Reliable, keep last 8 |
| `/robobaton/cam0/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | cam0 JPEG compressed transport | Follows raw QoS, Reliable, keep last 8 |
| `/robobaton/cam1/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | cam1 JPEG compressed transport | Follows raw QoS, Reliable, keep last 8 |
| `/robobaton/cam2/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | cam2 JPEG compressed transport | Follows raw QoS, Reliable, keep last 8 |
| `/robobaton/cam3/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | cam3 JPEG compressed transport | Follows raw QoS, Reliable, keep last 8 |
| `/robobaton/cam0/camera_info` | `sensor_msgs/msg/CameraInfo` | cam0 width/height info, empty calibration | Reliable + Transient Local, keep last 1 |
| `/robobaton/cam1/camera_info` | `sensor_msgs/msg/CameraInfo` | cam1 width/height info, empty calibration | Reliable + Transient Local, keep last 1 |
| `/robobaton/cam2/camera_info` | `sensor_msgs/msg/CameraInfo` | cam2 width/height info, empty calibration | Reliable + Transient Local, keep last 1 |
| `/robobaton/cam3/camera_info` | `sensor_msgs/msg/CameraInfo` | cam3 width/height info, empty calibration | Reliable + Transient Local, keep last 1 |
| `/robobaton/imu/data` | `sensor_msgs/msg/Imu` | ICM-42670-P gyro/accel | `SensorDataQoS`, keep last 100 |
| `/robobaton/imu/temperature` | `sensor_msgs/msg/Temperature` | ICM-42670-P temperature | `SensorDataQoS`, keep last 10 |
| `/robobaton/cam0..3/exposure` | `std_msgs/msg/String` | `robobaton_exposure_v1` per-frame ISP observation JSON | Reliable, keep last 8 |
| `/robobaton/imu/timing` | `std_msgs/msg/String` | Per-sample `robobaton_imu_timing_v3` timing JSON with original clocks and system-time conversion records | Reliable, keep last 256 |

Exposure `timestamp_ns` equals that camera's Image stamp and represents a trigger-time estimate by default. `exposure.status=1` is an estimate, not proof of applied exposure; `0` means unavailable. Source frame ID, source time, and RAW query-completion time are diagnostic only. See [Per-frame Exposure Observations](../development/data-contracts.md#per-frame-exposure-observations).

## Safe Deployment

The ROS2 install package deploys to `/root/ros2_demo/install`, without touching the non-ROS `/root/demo`. Deployment must verify the transferred content with the full archive checksum, and after unpacking verify the executables, plugins, and related dynamic libraries with the runtime `abi_manifest.sha256`. If the checksum or `abi_manifest.sha256` fails, do not switch, and keep the old `/root/ros2_demo`.

Before switching, confirm the old ROS2 node has exited and keep `cam-service` running; when switching, back up the old `/root/ros2_demo` and roll back to the most recent backup on failure. See [Deployment, Upgrade, and Rollback](../development/deployment-and-upgrade.md) for the full upload, verification, switch, and rollback commands.

## Running

The current image starts non-ROS `sensor_demo` at boot. Before launching ROS2, wait for any recording session to finalize, then gracefully exit non-ROS. IMU-only nodes also cannot run alongside other IMU acquisition applications. Run:

```bash
cd /root/demo && ./start_sensor_demo.sh stop
```

Wait for a successful stop and for the old acquisition process to exit before running the launch commands below. Do not start ROS2 after a stop timeout or failure, or use another instance to compete for resources. Keep `cam-service` running.

On the X5 device, loading the install-root environment script is recommended. The script loads `/opt/ros/humble/setup.bash` by default, then loads this package's overlay, and sets the FastDDS SHM profile and `RCUTILS_LOGGING_BUFFERED_STREAM=0`:

```bash
source /root/ros2_demo/install/robobaton_ros2_env.bash
ros2 launch robobaton_4p_ros2_demo robobaton_sensors.launch.py
```

The default FastDDS profile **enables only SHM and disables built-in transports, so it is same-host only**. Run the subscriber checks below on the X5 itself; this profile does not enable cross-computer UDP discovery or data transport. Loading the overlay sets both `FASTDDS_DEFAULT_PROFILES_FILE` and `FASTRTPS_DEFAULT_PROFILES_FILE`, overriding profile variables set beforehand. Cross-computer DDS requires an explicitly applicable network profile and separate validation, not an assumption based on this default configuration.

To run a single command once, execute the script directly as a wrapper:

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic list --no-daemon --include-hidden-topics
```

When the on-device ROS2 underlay path differs, set `ROBOBATON_ROS_UNDERLAY=/path/to/setup.bash` first. When POSIX `sh` is genuinely required, you must provide the install prefix explicitly:

```sh
. /opt/ros/humble/setup.sh
COLCON_CURRENT_PREFIX=/root/ros2_demo/install \
  . /root/ros2_demo/install/setup.sh
```

IMU-only:

```bash
ros2 run robobaton_4p_ros2_demo robobaton_sensors_node --ros-args \
  -p enable_camera:=false -p enable_imu:=true
```

Single-camera diagnostics:

```bash
ros2 run robobaton_4p_ros2_demo robobaton_sensors_node --ros-args \
  -p enable_camera:=true -p enable_imu:=false -p camera.camera_mask:=1
```

Default combined run:

```bash
ros2 launch robobaton_4p_ros2_demo robobaton_sensors.launch.py
```

### Startup Timestamp Selectors

Set the two keys at the top level of `ros__parameters`, not inside `camera` or `imu`:

```yaml
robobaton_sensors_node:
  ros__parameters:
    camera_timestamp_path: official
    imu_timestamp_mode: host
```

V2 supports only `camera_timestamp_path: official` and `imu_timestamp_mode: host`. Both top-level parameters are read-only after startup. Other values are rejected before hardware starts, even when the corresponding sensor is disabled. Cameras use trigger-time estimates; the IMU uses MONOTONIC host-time estimates. Neither has a known physical-error bound. See [Data Contracts](../development/data-contracts.md).

Use a delivered system compatible with this install package; updating the application does not upgrade the system. Check IMU data and final health summaries after startup. If system incompatibility is reported, keep the full error and check the system/application pairing using [Product and Compatibility](../getting-started/product-and-compatibility.md). See [Data Contracts](../development/data-contracts.md) for timestamp fields.

## Quick Check

When viewing the graph, prefer bypassing the possibly-stale daemon:

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic list --no-daemon --include-hidden-topics
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 node list --no-daemon
```

If plain `ros2 topic list` must be used, first restart the daemon under the loaded environment:

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash --restart-daemon
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic list --include-hidden-topics
```

For IMU frequency, prefer the in-package monitor:

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 run robobaton_4p_ros2_demo robobaton_imu_rate_monitor
```

It subscribes to `/robobaton/imu/data` by default and outputs `ROB2_IMU_RATE ... hz=...` every second. The first line after startup may include DDS matching and half a statistics window; judge the stable frequency from the subsequent consecutive lines.

Common override parameters:

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 run robobaton_4p_ros2_demo robobaton_imu_rate_monitor --ros-args \
  -p topic:=/robobaton/imu/data -p report_period_ms:=1000 -p qos_depth:=100
```

raw, compressed, and CameraInfo checks:

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic hz /robobaton/cam0/image_raw
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic hz /robobaton/cam0/image_raw/compressed
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic echo /robobaton/cam0/camera_info --once
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic echo /robobaton/imu/temperature --once
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic echo /robobaton/cam0/exposure --once
```

FastDDS SHM and environment variable checks:

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash --check
```

The FastDDS SHM profile reserves `256 MiB` per participant. The node, monitor, and each subscriber process use separate segments; three participants require at least `768 MiB` plus DDS metadata and port resources. Check `/dev/shm` and available RAM before starting. Subscribers must also load the same SHM profile.

Only when the launch has been stopped, `ros2 daemon stop` has run, and you have confirmed there are no `robobaton_sensors_node`, `ros2 launch`, or `ros2 run` processes, may you clean up leftover FastDDS SHM files:

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash --clean-shm
```

`ros2 topic hz` can be used for interactive diagnosis. When comparing IMU rates, prefer the in-package monitor with the same parameters and consecutive statistics windows.

## YAML Parameters

| Parameter | Default | Boundary / semantics |
|---|---:|---|
| `enable_camera` | `true` | Whether to start the camera publishers. |
| `enable_imu` | `true` | Whether to start the IMU publisher. |
| `camera_timestamp_path` | `official` | Only supported value; top-level, read-only startup parameter. |
| `imu_timestamp_mode` | `host` | Only supported value; top-level, read-only startup parameter. |
| `camera.camera_mask` | `15` | bit0..bit3 map respectively to CAM1..CAM4 / software cam0..cam3; only single or full four-channel is supported, not 2/3 channels. |
| `camera.fps` | `30` | Supports `25/30/40/50/60fps`; other values are rejected before the camera starts. |
| `camera.rotate_degrees` | `0` | Supports `0/90/180/270`; `180` only allows `30fps`, `25/40/50/60fps` rejected; `0/180` output `1280x1088`, `90/270` output `1088x1280`. |
| `camera.frame_set_max_skew_ns` | `10000000` | Maximum allowed difference in trigger capture times across cameras in one frame set (ns). This is not the exposure duration or synchronization accuracy. |
| `camera.frame_set_timeout_ms` | `100` | Frame-set wait timeout in ms. |
| `camera.queue_capacity` | `4` | Per-channel ROS publish queue capacity, must be greater than 0. |
| `camera.queue_policy` | `block` | Supports `block`, `drop_newest`; `drop_newest` does not guarantee complete four-frame groups. |
| `camera.publish_camera_info` | `true` | Whether to publish CameraInfo. |
| `camera.image_encoding` | `nv12` | Currently only supports `nv12`. |
| `camera.publish_compressed_image` | `true` | Whether to register raw and compressed image_transport publish plugins. |
| `camera.compressed_jpeg_quality` | `80` | JPEG quality, range `1..100`. |
| `camera.frame_id_prefix` | `robobaton_cam` | Generates frame_ids such as `robobaton_cam0_optical_frame`. |
| `camera.trigger_mode` | `vin_lpwm` | Only VIN LPWM hardware triggering is supported; other values are rejected. |
| `imu.sample_rate_hz` | `800` | Only native `25/50/100/200/400/800/1600`; other values are explicitly rejected. |
| `imu.buffer_capacity` | `4096` | IMU buffer capacity; accepts powers of two from `256..8192`. |
| `imu.fifo_watermark_samples` | `1` | Currently fixed to `1`. |
| `imu.sample_drop_policy` | `allow_counted` | Invalid six-axis payload policy: `allow_counted` or `strict`, not timestamp precision. |
| `imu.frame_id` | `robobaton_imu_link` | Message-source identifier; V2 physical axes pending confirmation, see [Data Contracts](../development/data-contracts.md#imu). |
| `imu.publish_temperature` | `true` | Whether to publish `/robobaton/imu/temperature`. |

Default stable monitor windows should approach the configured `800Hz`; camera and IMU rates are independent. Old `imu.read_mode` and FSYNC association parameters remain unsupported; the independent diagnostic parameter is `imu.fsync_diagnostics`.

If startup fails on permissions or system configuration, keep the full error and check the matched system and runtime privileges. Do not bypass checks or change system scheduling settings yourself. After normal exit, inspect final `IMU_RUNTIME_HEALTH`; topic presence or send counts do not prove DDS delivery.

`diagnostics.rate_metrics_enabled` defaults to false: final `IMU_RUNTIME_HEALTH` reports `imu_published_samples=unavailable imu_publish_count_valid=no`, rather than treating an unmeasured count as zero. When enabled, the field counts IMU messages successfully submitted for publication and `imu_publish_count_valid=yes`; it is not a DDS delivery acknowledgment. `published_samples` is the separate acquisition-side health count, not a substitute for publisher or subscriber counts.

Use `Ctrl+C`, `SIGINT`, or `SIGTERM` for normal shutdown and wait for exit and the final health summary. Normal finalization does not guarantee best-effort DDS delivery. For fatal errors, judge the failure state, logs, and actual received payloads; send counts are not a completeness guarantee.

## Data Semantics

raw `Image` uses NV12 with possible alignment padding. `Image.step` gives the row stride; `data.size()` may exceed the compact `width * height * 3 / 2`. Subscribers must follow `step` and `data.size()` rather than assume a compact layout.

The compressed topic is a standard `CompressedImage` JPEG payload, preserving the original message `header`. It is published only when an `/image_raw/compressed` subscriber exists and can be used by general visualization tools that do not support raw NV12.


`header.stamp` is not message publication time. Cameras use trigger-time estimates on the system realtime clock. IMU and Temperature convert MONOTONIC timestamps for each batch read to REALTIME so outputs can use Unix system time. Backward steps caused by system-clock correction are retained, without conversion to simulation `/clock`. A shared time axis does not establish physical synchronization between camera exposure and IMU sampling.

For timestamp analysis, subscribe to `/robobaton/imu/timing`. Each `robobaton_imu_timing_v3` JSON record includes the sample sequence, original `sample_monotonic_ns`, converted `sample_realtime_ns`, and the `bridge_monotonic_ns` / `bridge_realtime_ns` clock observations used for conversion. `bridge_uncertainty_ns` is the rounded-up half-width of the clock-observation window, **not a physical error bound on sensor sampling time**. Do not directly subtract the independent RAW clock from MONOTONIC. See [Data Contracts](../development/data-contracts.md#imu) for complete fields and parsing precautions.

`CameraInfo` only carries the current frame width/height, with the distortion model and calibration matrices empty. IMU orientation is unavailable, and messages set `orientation_covariance[0] = -1.0`; gyro/accel covariance does not provide calibrated noise estimates. `robobaton_imu_link` only identifies the IMU message source; it does not define physical axis directions or transforms to camera, base, optical, or other frames. Applications that need these relationships must determine and configure calibration and transforms for their actual installation, rather than assume TF or extrinsics are supplied.

`imu.fsync_diagnostics` is a read-only startup bool, default `true`; use `--ros-args -p imu.fsync_diagnostics:=false` to disable it. Six diagnostic fields reuse the timing v3 topic without adding frame association or a physical synchronization guarantee.
