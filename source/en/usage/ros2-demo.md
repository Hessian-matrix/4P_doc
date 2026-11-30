# ROS2 Demo Usage

This page explains V2 ROS2 startup, configuration, and data checks. Before use, check topics, compressed images, native IMU rates, and required camera rates on the target board.

Supported parameters do not establish sustained operation for every mode, load, or duration, or guarantee complete DDS delivery. See {ref}`Capability and Verification Boundaries <capability-verification-boundary>`.

```{important}
ROS2 and non-ROS RTSP are two independent usage paths. The ROS2 demo does not provide RTSP; do not mix directories, headers, or `.so` between the non-ROS `/root/demo` runtime package and the ROS2 `/root/ros2_demo` install package.
```

## Feature Boundary

The ROS2 package is `robobaton_4p_ros2_demo`; software versions follow packaged `VERSION`/`package.xml` and `--version`, not an automatic increase for V2 hardware or documentation revisions. Main artifacts:

- Node: `robobaton_sensors_node`
- IMU frequency check tool: `robobaton_imu_rate_monitor`
- Launch: `launch/robobaton_sensors.launch.py`
- Default configuration: `config/robobaton_sensors.yaml`
- Install environment script: `robobaton_ros2_env.bash` in the install root, for uniformly loading the ROS2 underlay, this package's overlay, the FastDDS SHM profile, and the log-buffering setting.

Exposed capabilities:

- Four raw images: `sensor_msgs/msg/Image`, encoding `nv12`.
- Four compressed images: `sensor_msgs/msg/CompressedImage`, JPEG payload; published only when there is a compressed subscriber.
- Four `sensor_msgs/msg/CameraInfo`.
- IMU: `sensor_msgs/msg/Imu`.
- Temperature: `sensor_msgs/msg/Temperature`.
- Per-frame ISP exposure observations and per-sample native-clock/output-bridge IMU timing JSON.

RTSP, physical sampling/exposure-sync guarantees, TF extrinsics, and camera calibration are unavailable. CameraInfo has current width/height only; IMU orientation is unavailable and no FSYNC association exists.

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
| `/robobaton/imu/timing` | `std_msgs/msg/String` | Per-sample `robobaton_imu_timing_v3` native-clock/output-bridge JSON | Reliable, keep last256 |

Exposure `timestamp_ns` equals that camera's Image stamp, a trigger-edge time by default. `exposure.status=1` is an estimate, not certified applied exposure; `0` is unavailable. Source frame ID/opaque source time and RAW query-completion time are diagnostic only. For the opt-in {ref}`Exposure-Midpoint Test Switch <test-exposure-midpoint>`, set `SC132_TEST_EXPOSURE_MIDPOINT=1` before starting the node/launch: Image/CameraInfo/exposure use trigger time plus half exposure. Set `0` or unset it and restart to restore the original mode. No trigger-delay compensation or certified exposure midpoint is provided; unavailable exposure stops acquisition. Use a complete matched runtime package supporting this switch. See [Exposure Observations](../development/data-contracts.md#per-frame-exposure-observations).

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

`camera_timestamp_path` accepts `official` (default) or `observer`; `imu_timestamp_mode` accepts `host` (default) or `tmst`. Edit these independent keys in the installed `config/robobaton_sensors.yaml` used by launch, or use direct-node overrides. All four pairs use the same node; run one at a time:

```bash
ros2 run robobaton_4p_ros2_demo robobaton_sensors_node --ros-args -p camera_timestamp_path:=observer -p imu_timestamp_mode:=host
ros2 run robobaton_4p_ros2_demo robobaton_sensors_node --ros-args -p camera_timestamp_path:=observer -p imu_timestamp_mode:=tmst
ros2 run robobaton_4p_ros2_demo robobaton_sensors_node --ros-args -p camera_timestamp_path:=official -p imu_timestamp_mode:=host
ros2 run robobaton_4p_ros2_demo robobaton_sensors_node --ros-args -p camera_timestamp_path:=official -p imu_timestamp_mode:=tmst
```

Both parameters are read only at startup: stop and restart the node to change them, not `ros2 param set`. Invalid values fail before hardware startup even when that sensor is disabled. Official provides a same-frame trigger-time estimate. Bounded timing validity `0` and uncertainty `UINT32_MAX` mean unknown accuracy, not invalid imagery or physical synchronization. Observer is an explicit diagnostic/precision option retaining a `500µs` capture-window limit, `200µs` output-projection admission limit, and stop on exceeding those limits; they do not terminate official capture. Host retains a MONOTONIC host-time estimate without a physical-error bound. Tmst additionally provides mapped RAW sample times while retaining original MONOTONIC values; its `200µs` mapping-admission limit is not a physical-accuracy guarantee either. Invalid timing information, device faults, and transport failures still fail, without automatic fallback or a guarantee of arbitrary-load no-exit operation. All combinations provide independent FSYNC diagnostics, not automatic camera-frame association.

Every pair requires a delivered system compatible with the application; updating the application does not upgrade the system. Check the package and configuration before startup and confirm fresh images and IMU data afterward. Consult [Compatibility](../getting-started/product-and-compatibility.md) for compatibility errors. Supported combinations do not establish every load, duration, or cross-machine DDS setup as verified; see {ref}`Initial Runtime Package and Verified Scope <public-runtime-acceptance>` and [Data Contracts](../development/data-contracts.md).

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

The default profile reserves `256 MiB` per participant; the node, monitor, and each separate subscriber process use one allocation each. Three participants require at least `768 MiB` plus DDS metadata and port resources. Check `/dev/shm` and available RAM before starting, leaving headroom for other processes. Other processes must load the same SHM profile; this budget does not guarantee arbitrary participant counts or loads.

For SHM initialization errors, run `--check` above and retain the complete error. Increasing capacity or cleaning leftover files may not resolve the problem. Never clean SHM while ROS2 processes still use it.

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
| `camera_timestamp_path` | `official` | Top-level startup-only/read-only: `official` or `observer`; stop/restart to change. |
| `imu_timestamp_mode` | `host` | Top-level startup-only/read-only: `host` or `tmst`; both modes use the same acquired data. |
| `camera.camera_mask` | `15` | bit0..bit3 map respectively to CAM1..CAM4 / software cam0..cam3; only single or full four-channel is supported, not 2/3 channels. |
| `camera.fps` | `30` | Supports `25/30/40/50/60fps`; other values are rejected before the camera starts. |
| `camera.rotate_degrees` | `0` | Supports `0/90/180/270`; `180` only allows `30fps`, `25/40/50/60fps` rejected; `0/180` output `1280x1088`, `90/270` output `1088x1280`. |
| `camera.frame_set_max_skew_ns` | `10000000` | Group admission bound on trigger-capture differences in ns, not exposure duration or synchronization accuracy. |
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

The node needs device-access and realtime-scheduling permissions from the matched system. Insufficient permissions fail startup without automatic system changes or bypassing checks. Retain the complete error and check the system and runtime permissions. Topic presence or increasing send counts do not prove DDS delivery; inspect subscriber data and the final health summary.

`diagnostics.rate_metrics_enabled` defaults to false: final `IMU_RUNTIME_HEALTH` reports `imu_published_samples=unavailable imu_publish_count_valid=no`, rather than treating an unmeasured count as zero. When enabled, the field counts IMU messages successfully submitted for publication and `imu_publish_count_valid=yes`; it is not a DDS delivery acknowledgment. `published_samples` is the separate acquisition-side health count, not a substitute for publisher or subscriber counts.

Use `Ctrl+C`, `SIGINT`, or `SIGTERM` for normal shutdown and wait for exit and the final health summary. Normal finalization does not guarantee best-effort DDS delivery. For fatal errors, judge the failure state, logs, and actual received payloads; send counts are not a completeness guarantee.

## Data Semantics

raw `Image` uses NV12 with possible alignment padding. `Image.step` gives the row stride; `data.size()` may exceed the compact `width * height * 3 / 2`. Subscribers must follow `step` and `data.size()` rather than assume a compact layout.

The compressed topic is a standard `CompressedImage` JPEG payload, preserving the original message `header`. It is published only when an `/image_raw/compressed` subscriber exists and can be used by general visualization tools that do not support raw NV12.


`header.stamp` is not publication time. Cameras use the selected realtime trigger estimate or opt-in exposure-midpoint estimate. IMU/Temperature use the output adapter's per-burst MONOTONIC→REALTIME bridge in host mode or RAW→REALTIME bridge in tmst mode. `/robobaton/imu/timing` uses `robobaton_imu_timing_v3`, retaining the original MONOTONIC host estimate even in tmst, independent RAW burst time, mode/FIFO TMST/RAW sample/uncertainty, identity, and correctly labeled bridge bases/half-width. The bridge bound and tmst `200µs` computational admission are not physical precision. Backward wall-clock steps remain visible without monotonic clamping or simulation `/clock` conversion. See [Data Contracts](../development/data-contracts.md#imu) for fields/lossless parsing.

`CameraInfo` only carries the current frame width/height, with the distortion model and calibration matrices empty. IMU orientation is unavailable, and messages set `orientation_covariance[0] = -1.0`; gyro/accel covariance is currently not fabricated. `robobaton_imu_link` only identifies the source of the IMU message; it does not establish a transform to the camera, base, optical frame, or other coordinate systems, nor declare TF or extrinsics.

`imu.fsync_diagnostics` is a read-only startup bool, default `true`; use `--ros-args -p imu.fsync_diagnostics:=false` to disable it. Six diagnostic fields reuse the timing v3 topic without adding frame association or a physical synchronization guarantee.
