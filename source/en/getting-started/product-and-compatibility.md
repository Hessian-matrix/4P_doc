# Product Version and Compatibility

This page describes compatibility between RoboBaton 4P V2 non-ROS/ROS2 demos and the supplied system. Use release information, public interfaces, configuration, and runtime-package manifests to identify versions and compatibility.

## Documentation and Software Versions

See [Release, License, and Support](../release-and-support.md#documentation-version-policy) for the current documentation revision, software releases, and shared version definitions. A documentation revision does not require software versions to increase with it.

Hardware identity, software `2.0.0`, documentation, and SO ABI are identified independently.

The current public IMU library ABI is 6.0: real file `libicm42670.so.6.0.0`, SONAME `libicm42670.so.6`, and symbol version `ICM42670_X5_6.0`. Applications, headers, runtime libraries, and the system image must be matched. Rebuild them together for major-version changes and remove old-major artifacts without cross-major links. Defaults are camera `official` and IMU `host` timestamps: camera time estimates trigger time, while IMU time uses the MONOTONIC host clock. These timestamps do not guarantee physical accuracy or sampling synchronization. Recording and ROS2 outputs retain native time and clock-conversion metadata. See [non-ROS Usage](../usage/non-ros-demo.md), [ROS2 Usage](../usage/ros2-demo.md), and [Data Contracts](../development/data-contracts.md) for usage and time semantics.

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
| Trigger | All camera entries support only `vin_lpwm` hardware triggering; no free-run or software GPIO triggering. |
| Permissions and scheduling | IMU acquisition requires realtime scheduling permission; insufficient permission prevents startup. See [Data Contracts](../development/data-contracts.md). |

Cameras support only full four-camera operation or single-sensor diagnostics, not 2/3 cameras; rotation `180` requires `30fps`.

The ROS2 path does not provide RTSP; use the non-ROS path when RTSP is needed. TF, extrinsics, camera intrinsics, and distortion calibration are not currently provided; CameraInfo only has width/height, and IMU orientation is unavailable.

The current public camera library ABI is 3.0, with frame-info prefix-size reads. Per-frame `exposure` observations do not certify applied-frame exposure. The `official` timestamp estimates trigger time, not exposure time. Identical software versions do not prove identical packages: check [release information](../release-and-support.md), manifests, headers, and loaded libraries.

## Factory system image and target-board compatibility

When using the matching preinstalled system, do not reinstall non-ROS or ROS2. If flashing is needed, follow [System Flashing](../ops/system-flashing.md) to confirm supported hardware, image contents, and SHA-256, and back up data first. Do not establish compatibility from the filename alone.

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
