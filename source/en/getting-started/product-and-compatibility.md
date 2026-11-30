# Product Version and Compatibility

This page describes compatibility between RoboBaton 4P V2 non-ROS/ROS2 demos and the supplied system. Use release information, public interfaces, configuration, and runtime-package manifests to identify versions and compatibility.

## Documentation and Software Versions

See [Release, License, and Support](../release-and-support.md#documentation-version-policy) for the current documentation revision, software releases, and shared version definitions. A documentation revision does not require software versions to increase with it.

Hardware identity, software `2.0.0`, documentation, and SO ABI are identified independently. Supported parameters do not mean all mode/load/duration combinations passed. See {ref}`Capability and Verification Boundaries <capability-verification-boundary>` for high-rate, pressure, long-recording, and peripheral limits.

The current public IMU library ABI is `6.0`: library file `libicm42670.so.6.0.0`, SONAME `libicm42670.so.6`. Use the supplied system and complete runtime package matching your hardware. When building applications, match programs, public headers, and libraries as a set; do not substitute cross-major links for an upgrade. Select `camera_timestamp_path=observer|official` (default `official`) and `imu_timestamp_mode=host|tmst` (default `host`) independently for four combinations in the same program. Stop and restart to change them; neither hot switching nor automatic fallback on failure is supported. `official` prioritizes acquisition availability, while `observer` retains strict timing checks. By default, both estimate trigger time rather than actual exposure time. IMU `host` provides MONOTONIC host-time estimates; `tmst` additionally provides RAW sample-time estimates while retaining MONOTONIC. Saving and ROS2 preserve native time and realtime-conversion metadata, with independent FSYNC diagnostics available. None of these choices guarantees physical synchronization or arbitrary-load stability. See [non-ROS Usage](../usage/non-ros-demo.md), [ROS2 Usage](../usage/ros2-demo.md), and [Data Contracts](../development/data-contracts.md) for configuration and timing fields. See {ref}`Initial Runtime Package and Verified Scope <public-runtime-acceptance>` for the default combination's scope, without extending it to other combinations or physical accuracy.

| Deliverable | User entry |
|---|---|
| Documentation | This site and the `4P_doc` repository. |
| non-ROS demo / runtime package | `/root/demo`, from `RoboBaton_4p_demo`'s `demo/`. |
| ROS2 package/install | `/root/ros2_demo/install`, package name `robobaton_4p_ros2_demo`. |


## Capabilities and runtime directories

| Path | Main capabilities | Runtime directory | Notes |
|---|---|---|---|
| non-ROS | Four-channel RTSP, IMU, UART, mutually exclusive bag/MP4 saving, IMU timing metadata, exposure observations | `/root/demo` | RTSP `554..557/PRR`, H.264 default, H.265 optional; four-view mosaic example at `558/PRR`. |
| ROS2 | raw/compressed images, CameraInfo, per-frame exposure observations, IMU, temperature, IMU timing metadata | `/root/ros2_demo/install` | ROS2 Humble; compressed output is JPEG; no RTSP. |

Do not mix directories, headers, or `.so` files between the two paths. Run only one application that uses camera or encoding resources at a time.

## Runtime requirements

| Item | Requirement |
|---|---|
| On-device platform | X5; camera operation depends on `cam-service`, which should not be stopped or reconfigured. |
| ROS2 | Humble underlay; load the environment via `robobaton_ros2_env.bash`. |
| Cross compilation | Only use the X5 cross-compilation package on the host; native compilation on the X5 is not recommended. |
| non-ROS camera configuration | default `1280x1088@30fps`; supports `25/30/40/50/60fps`; output canvas `1280x1088`/`640x480`/`720x480`/`1280x720`. |
| Trigger | All camera entries support only `vin_lpwm` (VIN LPWM hardware triggering); no free-run or software GPIO triggering. |
| Permissions and scheduling | Use the supplied system and an account with device-access and realtime-scheduling permissions; insufficient permissions may reject startup. See [Data Contracts](../development/data-contracts.md) for additional `observer` requirements. |

Cameras support only full four-camera operation or single-sensor diagnostics, not 2/3 cameras; rotation `180` requires `30fps`. Single-camera diagnostics do not establish sustained operation in every mode or load.

The ROS2 path does not provide RTSP; use the non-ROS path when RTSP is needed. TF, extrinsics, camera intrinsics, and distortion calibration are not currently provided; CameraInfo only has width/height, and IMU orientation is unavailable.

The current public camera library ABI is `3.0`, with frame-info prefix-size reads and per-frame `exposure` observations. Exposure observations are estimates, not proof of the exposure applied to that frame. See [Data Contracts](../development/data-contracts.md) for `official` (default) and `observer` trigger-time semantics. Identical software versions do not prove identical packages: check [release information](../release-and-support.md), runtime manifests, headers, and loaded libraries.

## Factory system image and target-board compatibility

The supplied V2 system image preinstalls non-ROS, ROS2 Humble, and required system dependencies; only non-ROS autostarts by default. Current firmware supports holding SW1 during power-on or reset, then flashing with XBurn over USB3 Fastboot, without a debug UART connection. See [System Flashing](../ops/system-flashing.md) for the procedure. Image download: [4P_V2.0.0_image.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/4P_V2.0.0_image.tar.gz); confirm the release archive's SHA-256 and supported hardware with Product Support before flashing. Back up data first, and do not flash an image of unconfirmed compatibility.

## Version query and whole-package matching

```bash
/root/demo/cam_demo --version
/root/demo/sensor_demo --version
/root/ros2_demo/install/robobaton_ros2_env.bash \
  /root/ros2_demo/install/lib/robobaton_4p_ros2_demo/robobaton_sensors_node --version
/root/ros2_demo/install/robobaton_ros2_env.bash \
  /root/ros2_demo/install/lib/robobaton_4p_ros2_demo/robobaton_imu_rate_monitor --version
```

Deploy and verify as a whole package: non-ROS uses `manifest.sha256`, and the ROS2 install uses the archive checksum plus the runtime `abi_manifest.sha256`. Do not replace only a single executable or a single `.so`; programs, headers, and runtime libraries must come from the same verified software package. The documentation revision cannot establish software or ABI compatibility.

System images and factory devices provide the matching application runtime and system tools, with `Asia/Shanghai` (UTC+08:00) as the default timezone. See {ref}`Initial Runtime Package and Verified Scope <public-runtime-acceptance>` for supported scope and limits.
