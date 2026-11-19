# Changelog

This file records user-visible updates in the RoboBaton 4P public delivery, following the shared [Documentation Version Policy](release-and-support.md#documentation-version-policy). Documentation revisions on this page do not automatically change software versions and are distinct from SO SONAME/ABI versions.

## 1.3.4 - 2026-11-17

Software patch candidate `1.3.4` consolidates the fixes below and is not yet formally released. Documentation revision `1.3.4` is selected independently; equal numbers do not change their separate version policies. Existing versioned download URLs and artifacts are unchanged, so old downloads do not gain these fixes.

### Improvements and Fixes

- The ICM real SO is `libicm42688.so.2.1.2` and the SC132 real SO is `libsc132.so.2.0.2`; SONAMEs remain `libicm42688.so.2`/`libsc132.so.2`, with ICM ABI 2.1, SC132 ABI 2.0, and symbol nodes unchanged. PRRTSP fixes the H.264 access-unit end marker while retaining filename `libprrtsp.so.2.0.0` and SONAME/ABI; an unchanged filename does not mean unchanged ELF bytes.
- UART handles `EINTR` correctly during a normal stop, restores the original termios settings, and cleans up file descriptors; disconnects still return failure.
- ROS2 environment hooks add X5 ISP/media dependency-library search paths; the default FastDDS SHM segment per participant decreases from `512 MiB` to `256 MiB`, with topic QoS unchanged.
- X5 JPEG output removes only the known private APP9 segment immediately after SOI, retaining other metadata and encoded image data with identical decoded pixels. Per-camera image-buffer reuse reduces repeated allocation.
- IMU fixes deque event lifetime, bracketed clock reads and uncertainty handling for the `CLOCK_MONOTONIC`/`CLOCK_MONOTONIC_RAW` bridge, old-anchor retirement, session reset, and file-descriptor cleanup after failed GPIO requests; timing and accuracy checks are not relaxed.
- SC132 fixes pipeline ownership and failure-path cleanup. Output scaling first uses legal VSE channel 0 downscaling, then Nano2D for residual scaling and rotation; native `90`-degree output no longer swaps width/height twice. Scaling still covers the whole frame without changing the FOV.
- Combined acquisition uses a fixed camera-then-IMU startup sequence with no startup-order option, then stops in reverse order (IMU before cameras), excluding camera-initialization load from IMU acquisition. Preview-only shutdown also waits for the IMU owner before blocking camera destruction, preserving the existing recorder-drain order in saving modes.
- Camera triggering is standardized on `software_gpio`: non-ROS `--trigger-mode`, ROS2 `camera.trigger_mode`, and producer `SC132_TRIGGER_MODE` accept only this value. Other explicit values are rejected before hardware access, with no aliases or fallback. ROS2 validates this parameter before either hardware owner starts even when cameras are disabled; an unset or empty producer environment variable defaults to `software_gpio`. Chinese and English trigger configuration, timestamp contracts, and troubleshooting guidance are updated together; GPIO417 pulses, frame-set skew/timeout, payload, QoS, and SHM contracts are unchanged.
- Project runtime libraries now use one real ELF plus two same-directory relative symbolic links. Synchronization, non-ROS packaging, and ROS2 install preserve links; verifiers strictly check entry types and exact targets. The link layout itself does not change ELF contents or SONAME/ABI.
- The public non-ROS package retains version, file and exact link bindings, and a provenance digest without build paths. The manifest remains compatible with `sha256sum -c`. Use `--artifact-only` before deployment; artifact checks are not source or signature authentication. See [Deployment, Upgrade, and Rollback](development/deployment-and-upgrade.md).
- The ROS2 install package no longer embeds cross-build host paths. Preserve symlinks when relocating it and load the ROS Humble environment on the target.
- Clarifies camera parameters, data-completeness criteria, and diagnostic information; see [Saving Data](usage/save-data-guide.md) and [Troubleshooting](troubleshooting.md).

## 1.3.3 - 2026-10-21

This update provides a software patch and documentation revision within the 1.3 series, fixing IMU acquisition issues while managing software versions and documentation revisions independently.

### Improvements and Fixes

- Updates the non-ROS Demo and ROS2 package to software patch `1.3.3`, fixing IMU acquisition issues without new public functionality or ABI changes.
- Updates the ICM real SO to `libicm42688.so.2.1.1`; SONAME remains `libicm42688.so.2`, with ABI 2.1 unchanged.
- Pairs GPIO/FIFO samples incrementally in the IMU runtime library to avoid unnecessary whole-batch resynchronization under backlog; waits within the existing timeout when FIFO data is not yet ready to avoid busy-spinning in the real-time thread; and finishes TMST initialization after the first fit meeting the existing requirements. Checks for actual GPIO sequence gaps, pairing timeouts, FIFO overflow, and timestamp accuracy remain in place. Gap-free acquisition is not guaranteed under hardware sample loss or sustained consumer overload.
- Moves ROS2 IMU/temperature publication to a separate thread so a slow publisher does not block acquisition callbacks; a full queue or publication exception fails explicitly. The `source` metric counts acquisition callbacks rather than hiding input behind publication backlog.
- Stops ROS2 acquisition and drains admitted samples before closing the ROS context during normal shutdown, including `SIGINT`/`SIGTERM`. Message timestamps still come from acquisition samples rather than publication time; SensorDataQoS does not guarantee delivery of every message to subscribers.
- A Git release does not automatically update a target board or replace target-board acceptance.

## 1.3.2 - 2026-10-10

This update revises build scripts and documentation within the 1.3 series. All software version numbers remain unchanged.

### Improvements and Fixes

- Corrects ROS2 explicit toolchain argument precedence and runtime-library selection, and supports generating and verifying runtime packages from standalone non-ROS clones.
- Adds Ubuntu 22.04 x86_64 host preparation and complete build steps for five non-ROS examples and ROS2 nodes/plugins; see [Building the Public Demo Source](development/open-source-build.md). Build and package verification do not replace on-device hardware acceptance.
- Defines a shared documentation version policy and maintenance constraints; documentation revisions are independent of software versions, and both language builds read the same revision from `4P_doc/VERSION`.

## 20261009 Toolchain - 2026-10-10

- Publishes [x5_4cam_cross_toolchain_20261009.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/x5_4cam_cross_toolchain_20261009.tar.gz), adding target ROS Humble, image_transport/pluginlib, and environment entries, with a fixed bundled compiler and sysroot search paths. See [Building the Public Demo Source](development/open-source-build.md) for the size, SHA-256, and usage.

## 1.3.1 - 2026-09-20

### Added

- The runtime package adds the `sensor_demo` boot-autostart script `start_sensor_demo.sh`: foreground start with no arguments, and `enable`/`disable`/`status` to manage boot autostart. Autostart is implemented through the on-device `/userdata/startup.sh` (the system `S99auto_startup` runs after `/userdata` is mounted); the script only appends/removes its own marked block and can coexist with `wifi_setup.sh` and others; usage is in {ref}`non-ROS Demo Usage: Boot Autostart <non-ros-autostart>`.
- Ships the factory system image and flashing tool matching on-device software `v1.3.0`, supporting factory-system restore and system-version upgrade; image acquisition, flashing steps, and acceptance are in {ref}`Fixes and Upgrades: System Flashing <system-flashing>`.

## 1.3.0 - 2026-09-16

### Added

- Releases the non-ROS `mosaic_rtsp_demo`: composites four SC132 `1280x1088` NV12 frames into one `2560x2176` frame in CPU, outputting fixed H.264 RTSP via `libprrtsp`; the public frame-rate set is `25/30/40/50/60fps`, default `30fps`, fixed address `rtsp://<X5_IP>:558/PRR`. For application details, exit statistics, and resource usage see {ref}`non-ROS Demo Usage: Four-Channel Mosaic RTSP (mosaic_rtsp_demo) <non-ros-mosaic>`.

### Improvements and Fixes

- Releases the updated SC132GS ISP tuning parameter `patch/sc132gs_tuning.json`, improving image quality in some lighting scenarios; usage and rollback are in {ref}`Fixes and Upgrades: ISP Image Quality Fix <isp-image-quality-fix>`.

## 1.2.0 - 2026-09-14

### Added

- non-ROS `cam_demo`/`sensor_demo` support VSE hardware full-frame scaled output canvas: `640x480`, `720x480`, `1280x720`, either axial orientation is legal; scaling does not change the FOV, software rotation (180/270) is done by Nano2D after scaling, and external rotation `90/270` swaps the delivered canvas width/height.
- ROS2 image-node frame rate extends to `25/30/40/50/60fps` (default `30fps`), aligned with the non-ROS/RTSP public set.
- `libsc132` real SO upgrades from `libsc132.so.2.0.0` to `libsc132.so.2.0.1`; SONAME is still `libsc132.so.2`, and the ABI node `LIBSC132_2.0` is unchanged.
- Documentation adds NTP, PPS input/UART7 IO reuse, and the X5 master + Mid-360 slave PTP reference configuration; PPS fixedly uses `/dev/pps2` in the current product combination.
- Updates deployment verification, the public API, the version-compatibility entry, and the time-sync boundary. The per-frame-rate completeness and stress boundary of save modes uniformly follows {ref}`Saving Data: Frame Rate and Stress Boundaries <persistence-fps-boundary>`.

## 1.1.1 - 2026-09-08


### Added

- Relative to v1.0.0, non-ROS `sensor_demo` adds ROS1 bag v2.0 saving, including four-channel synchronized JPEG images, camera info, frame metadata, independent IMU, and session status.
- non-ROS `sensor_demo` adds the mutually exclusive H.264 MP4 session save mode, outputting four MP4s, four precise timestamp CSVs, independent IMU CSV, camera parameters, session status, and publication receipt.
- Adds the host offline conversion tool from MP4 session to timestamp-named JPEG, supporting complete and recovery sources and never upgrading partial to complete.
- ICM real SO upgrades from `libicm42688.so.2.0.0` to `libicm42688.so.2.1.0`, ABI minor 2.1; SONAME continues as `libicm42688.so.2`. Existing functions keep the `ICM42688_X5_2.0` node; the new `icm42688_get_runtime_health()` uses the `ICM42688_X5_2.1` node, with sample/config layout unchanged.
- Adds [Saving Data](usage/save-data-guide.md), covering whole-package verification, ROS1 bag/MP4 configuration, graceful exit, acceptance, offline conversion, and recovery.
- The non-ROS public repository adds the interactive `scripts/wifi_setup.sh`, supporting on-board Wi-Fi AP/STA configuration, status viewing, disabling, and optional boot restore; adds the [Wi-Fi Configuration](getting-started/wifi-configuration.md) usage guide.

### Improvements and Fixes

- Strengthens temporary writing, partial/quarantine, atomic no-replace publication, receipt, directory durability, and crash recovery for ROS1 bag and MP4.
- Strengthens stop ordering, callback ownership, timeout process-group cleanup, and error propagation for SC132, RTSP, IMU, writer, and external tools.
- MP4 complete strictly binds the full four-channel inventory, four-channel equal nonzero frames, IMU final health, and status/receipt identity.

### Known Limitations

- ROS1 bag and MP4 currently support only one save mode and cannot be enabled simultaneously in the same process.
- MP4 supports only H.264 full four-channel and no frame skip; the device requires `ffmpeg`, and offline extraction requires a full `ffmpeg`/`ffprobe` on the Host.
- v1.1.1 non-ROS camera and RTSP public frame-rate set is `25/30/40/50/60fps`, default `30fps`; the ROS2 image node is `25/30fps`. IMU supports `25/50/100/200/500/1000/2000Hz`. Save-backend parameter acceptance, completeness, and stress boundaries are in {ref}`Saving Data: Frame Rate and Stress Boundaries <persistence-fps-boundary>`.
- The current camera-trigger contract supports only `software_gpio`.
- The non-ROS ROS1 bag and H.264 MP4 complete-save criteria and per-frame-rate boundaries are in [Saving Data](usage/save-data-guide.md).

## v1.0.0 - 2026-08-06


### Added

- non-ROS four-camera H.264/H.265 RTSP example, default four-channel `1280x1088@30fps`.
- Initial version exposes `25/30/40/50/60fps` discrete camera and RTSP configuration.
- camera ID 0/1/2/3 single-channel diagnostics, 0/90/180/270-degree rotation, and pre-configuration validation.
- ICM-42688 FIFO/TMST timestamps, `25/50/100/200/500/1000/2000Hz` discrete ODR, and the non-ROS combined `sensor_demo`.
- ROS2 four-channel NV12 raw, X5 hardware JPEG compressed image, and IMU topic publishing.
- ROS2 runtime environment script, FastDDS SHM configuration, publish-rate metrics, and IMU frequency check tool.
- ROS2 install-root environment script `robobaton_ros2_env.bash`, uniformly loading underlay, overlay, FastDDS SHM profile, and log-buffering settings.
- All in-house SOs provide `*_get_version()` C ABI; delivered executables provide hardware-free `--version`.
- UART1/UART7 3.3V hardware communication passed V1 acceptance; the combined rated boundary for peripheral power from the two UART 3.3V power pins is `500 mA`.

### Known Limitations

- 40/50/60fps are usable, but under high system CPU pressure frame drops may occur, especially at 60fps.
- V1 stability and formal delivery default to four-channel `30fps`.
- Four-channel `trigger` supports only `software_gpio`.
- `180`-degree rotation is supported only under the `30fps` configuration.
