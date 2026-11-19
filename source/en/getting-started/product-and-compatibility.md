# Product Version and Compatibility

This page describes compatibility between current RoboBaton 4P V2 source, non-ROS/ROS2 demos, and runtime environments. Technical facts follow public headers, configuration, VERSION, and runtime manifests.

## Documentation and Software Versions

See [Release, License, and Support](../release-and-support.md#documentation-version-policy) for the current documentation revision, software releases, and shared version definitions. A documentation revision does not require software versions to increase with it.

Hardware identity, software `2.0.0`, documentation, and SO ABI are identified independently. Supported parameters do not mean all mode/load/duration combinations passed. See {ref}`Capability and Verification Boundaries <capability-verification-boundary>` for high-rate, pressure, long-recording, and peripheral limits.

Current IMU capture uses kernel IIO public ABI 6.0: real file `libicm42670.so.6.0.0`, SONAME `libicm42670.so.6`, and nine exports under `ICM42670_X5_6.0`. A matched kernel IIO V4 capture module must already bind the device; V2/V3 are incompatible even for host. Rebuild all consumers with matching headers/libraries and remove old-major artifacts without cross-major links. Startup `camera_timestamp_path=observer|official` (default `official`) and `imu_timestamp_mode=host|tmst` (default `host`) give four pairs in the same binary with the same IIO reads/owner. Stop/restart to change, without hot switching or fallback. Host retains MONOTONIC with unknown physical error; tmst adds bounded-affine RAW sample mapping from kernel FIFO/UI evidence while preserving MONOTONIC. Its `200µs` computational admission and IMU output-bridge contracts remain unchanged, not physical accuracy. Official camera time is an IRQ-derived estimate with unknown physical bound, never starting the SIF MMIO observer and using actual measured per-group realtime bridge brackets. Availability-first is not an accuracy or arbitrary-load stability guarantee. Saving/ROS2 retain native time and bridge evidence, with independent FSYNC diagnostics and without userspace SPI/spidev. See [non-ROS Usage](../usage/non-ros-demo.md), [ROS2 Usage](../usage/ros2-demo.md), and [Data Contracts](../development/data-contracts.md). The default official + host pair has passed bounded board acceptance; see {ref}`Initial Runtime Package and Verified Scope <public-runtime-acceptance>`. This does not certify the other three pairs or physical accuracy. Software, documentation, ABI, and release status remain independent.

| Deliverable | User entry |
|---|---|
| Documentation | This site and the `4P_doc` repository. |
| non-ROS demo / runtime package | `/root/demo`, from `RoboBaton_4p_demo`'s `demo/`. |
| ROS2 package/install | `/root/ros2_demo/install`, package name `robobaton_4p_ros2_demo`. |


## Capabilities and runtime directories

| Path | Main capabilities | Runtime directory | Notes |
|---|---|---|---|
| non-ROS | Four-channel RTSP, IMU, UART, mutually exclusive bag/MP4 saving, IMU timing metadata, exposure observations | `/root/demo` | RTSP `554..557/PRR`, H.264 default, H.265 optional; four-view mosaic example at `558/PRR`. |
| ROS2 | raw/compressed images, CameraInfo, per-frame exposure observations, IMU, temperature, IMU timing metadata | `/root/ros2_demo/install` | ROS2 Humble; compressed uses X5 `MEDIA_CODEC_ID_JPEG` hardware encoding; no RTSP. |

Do not mix directories, headers, or `.so` files between the two paths. Run only one application that uses camera/VIO/encoding resources at a time.

## Runtime requirements

| Item | Requirement |
|---|---|
| On-device platform | X5; camera operation depends on `cam-service`, which should not be stopped or reconfigured. |
| ROS2 | Humble underlay; load the environment via `robobaton_ros2_env.bash`. |
| Cross compilation | Only use the X5 cross-compilation package on the host; native compilation on the X5 is not recommended. |
| non-ROS camera configuration | default `1280x1088@30fps`; supports `25/30/40/50/60fps`; output canvas `1280x1088`/`640x480`/`720x480`/`1280x720`. |
| Trigger | All camera entries support only `vin_lpwm` (VIN LPWM hardware triggering); no free-run or software GPIO triggering. |
| Permissions and scheduling | Only camera `observer` needs read-only `/dev/mem` and `SCHED_FIFO/60`; `official` does not start that observer. IMU owner/consumer realtime threads require scheduling permission; failure rejects startup. See [Data Contracts](../development/data-contracts.md). |

Cameras support only full four-camera operation or single-sensor diagnostics, not 2/3 cameras; rotation `180` requires `30fps`. Single-camera diagnostics are user-confirmed, not acceptance of every mode or pressure load.

The ROS2 path does not provide RTSP; use the non-ROS path when RTSP is needed. TF, extrinsics, camera intrinsics, and distortion calibration are not currently provided; CameraInfo only has width/height, and IMU orientation is unavailable.

Camera ABI 3.0 retains frozen per-frame ISP `exposure` observations and frame-info prefix-size reads; estimates do not certify applied-frame exposure. The startup selector chooses official (default) or observer timestamps, still estimating trigger time by default; see [Data Contracts](../development/data-contracts.md). Identical software versions do not prove identical packages: check [release information](../release-and-support.md), manifests, headers, and loaded libraries.

## Factory system image and target-board compatibility

The V2 system image has been built and devices have booted after flashing. The current matching image preinstalls non-ROS, ROS2 Humble, the IIO capture module, and system dependencies; only non-ROS autostarts by default. Current firmware supports holding SW1 during power-on or reset, then flashing with XBurn over USB3 Fastboot, without a debug UART connection. See [System Flashing](../ops/system-flashing.md) for the procedure. Image download: [4P_V2.0.0_image.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/4P_V2.0.0_image.tar.gz); confirm the release archive's SHA-256 and supported hardware with Product Support before flashing. Image completion does not establish acceptance of every interface. Before flashing, confirm that the image matches the current hardware and back up data; do not flash an image of unconfirmed compatibility.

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

System images and factory devices include the current ABI6 application runtime, matching IIO V4 kernel module, and system tools, with UTC+08:00 as the default timezone. See {ref}`Initial Runtime Package and Verified Scope <public-runtime-acceptance>` for the verification scope.
