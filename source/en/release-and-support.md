# Release, License, and Support

This page records the release status of public deliverables, the known limitations users will encounter, licensing, and problem-feedback information.

## Documentation Version Policy

This page defines the version policy for the entire public documentation set; [Changelog](changelog.md) records user-visible updates under this policy.

- Documentation versions use major.minor.revision. The final revision number identifies small bug fixes, build-script adjustments, or documentation corrections within the same release series, without automatically changing individual software versions.
- `4P_doc/VERSION` is the sole source of the documentation revision; both Sphinx language configurations read it directly. Each revision updates the latest versioned changelog entry and this page's version information in both languages.
- Software versions in the non-ROS and ROS2 repositories remain identified by their own `VERSION`, ROS2 `package.xml`, package version, and `--version` output. Documentation revisions must not change these versions or require them to equal the documentation revision.
- SO SONAME/ABI versions are independent of documentation revisions and software versions: for example, the `2` in `libicm42688.so.2` is the ABI major. A documentation revision does not imply an ABI change, a software re-release, or an update on the target board.

## Version Set

| Item | Current version | Status |
|---|---|---|
| Documentation revision | `1.3.4` | This site updates continuously; see [Changelog](changelog.md) for revision details. Selected independently of the software version. |
| non-ROS demo/runtime package | `v1.3.4` | Software patch candidate; the runtime package targets `/root/demo` and is whole-package verified by `manifest.sha256`. |
| ROS2 package/install | `v1.3.4` | Software patch candidate; the install targets `/root/ros2_demo/install`, package name `robobaton_4p_ros2_demo`. See [ROS2 Demo Usage](usage/ros2-demo.md). |
| ICM runtime library (candidate revision) | `libicm42688.so.2.1.2` | SONAME `libicm42688.so.2`, ABI 2.1, and symbol nodes `ICM42688_X5_2.0`/`ICM42688_X5_2.1` are unchanged. |
| SC132 runtime library (candidate revision) | `libsc132.so.2.0.2` | SONAME `libsc132.so.2`, ABI 2.0, and symbol node `LIBSC132_2.0` are unchanged. |
| PRRTSP runtime library | `libprrtsp.so.2.0.0` | Filename and SONAME/ABI are unchanged; fixes the H.264 access-unit end marker, not unchanged ELF bytes. |

Software patch candidate `1.3.4` is not yet formally released; documentation revision `1.3.4` is managed independently. Existing versioned download URLs and artifacts remain unchanged, so old downloads do not gain these fixes. Deploy updates as a whole package using its actual versions and manifest; a documentation update does not update the target board. See [Changelog](changelog.md) for the fix summary.

The online documentation continues to update based on user feedback; there is currently no separately pinned `stable` documentation version. Documentation revisions follow the policy above; Read the Docs `latest` is a deployment identifier, not a software version.

## Scope of the Candidate Fixes

- UART treats `EINTR` during a normal stop as shutdown, restores the original termios settings, and cleans up file descriptors; disconnects still report failure rather than successful completion.
- ROS2 environment hooks add X5 ISP/media dependency-library search paths; the default FastDDS SHM segment per participant changes from `512 MiB` to `256 MiB`, with topic QoS unchanged.
- X5 JPEG output removes only the known private APP9 segment immediately after SOI, without deleting other APP metadata or changing encoded image data; decoded pixels remain identical. Per-camera image-buffer reuse reduces repeated allocation.
- IMU fixes deque event lifetime, bracketed clock reads and uncertainty handling for the `CLOCK_MONOTONIC`/`CLOCK_MONOTONIC_RAW` bridge, old-anchor retirement, and session reset; failed GPIO requests clean up file descriptors. Existing timing and accuracy checks are not relaxed.
- SC132 fixes pipeline resource ownership and failure-path cleanup. Output scaling first uses legal VSE channel 0 downscaling, then Nano2D for residual scaling and rotation; native `90`-degree output no longer swaps width/height twice. Scaling covers the whole frame without changing the FOV.
- Combined acquisition uses a fixed sequence: cameras start first, then the IMU, with no startup-order option. Shutdown reverses the sequence (IMU before cameras), avoiding IMU acquisition during camera initialization.
- Deployment pre-checks use `--artifact-only` to check artifact contents, ABI, links, and public provenance artifact bindings, not source commits, toolchains, or signatures. Preview-only shutdown also waits for the IMU owner before blocking camera destruction.

## Known Limitations

- TF extrinsics, camera intrinsics, and distortion calibration are currently not provided.
- ROS2 does not provide RTSP; use non-ROS `/root/demo` when RTSP is needed.
- Camera applications exclusively hold camera/VIO/encoding resources; before switching, exit the old application and keep `cam-service` running.
- non-ROS camera, RTSP, ROS1 bag, H.264 MP4, and the ROS2 image node accept `25/30/40/50/60fps`, default `30fps`; `--rotate 180` still supports only `30fps`. High load can cause frame loss, especially at `60fps`; judge save completeness using the results and file checks in [Saving Data](usage/save-data-guide.md). ROS2 reception also depends on QoS and subscriber load.
- `software_gpio` is the only supported trigger, using GPIO417 software pulses; other configuration values are rejected before hardware access, with no aliases or fallback. Do not relax skew/timeout limits to hide failures.
- IMU samples can be dropped at runtime. If drops or sample-sequence gaps are reported, inspect result summaries and runtime health after a successful stop, and retain configuration and error text; see [Troubleshooting](troubleshooting.md).
- For camera I2C timeouts or startup failures, check the system, drivers, power, and wiring. Retain error details; do not blindly reset hardware, repeatedly force restarts, or stop `cam-service`. See [Troubleshooting](troubleshooting.md).
- `system_realtime`/wall-clock timestamps do not prove true UTC; UTC accuracy requires a confirmed synchronization source and state. See [Time Synchronization](time-sync/system-time-sync.md).
- CameraInfo only has width/height, and IMU orientation is unavailable.
- H.265 or four-channel high-frame-rate playback depends on the client's decode and render capability.
- DEBUG_UART is the `1.8V` system console/debug port; in normal mode UART1/UART7 use `3.3V` TX/RX/GND with common ground, and hardware communication passed V1 acceptance. The `3V3` pins of UART1/UART7 support input/output and can power peripherals, with a shared `500 mA` total limit across the two interfaces and hot-plug support; `serial_port_demo` applies only to normal UART mode. PPS mode occupies UART7 RX as `/dev/pps2` separately and releases UART7 TX as GPIO/IO; see [PPS Sync](time-sync/pps-sync.md).

## License and Support

| Item | Current status |
|---|---|
| Documentation/source license | Documentation, non-ROS example source, and ROS2 example source use Apache-2.0; governed by each repository's `LICENSE`. |
| Precompiled vendor dynamic-library license | Not covered by Apache-2.0; the current product binary restrictions are retained; delivered with the RoboBaton 4P product and licensed to run only on RoboBaton 4P hardware and its matching system; see `LICENSE_SCOPE.md` in the demo repository. |
| Technical support entry | WeChat: 189-2619-5421 |

## Problem Feedback Checklist

When submitting a problem, include the version, usage path, executed command, error text, and a necessary log summary: non-ROS attach the `manifest.sha256` verification result, camera ID, RTSP URL, codec/fps, and `ffprobe` output; ROS2 attach the launch command, topic names, `robobaton_imu_rate_monitor` output, and the `abi_manifest.sha256` verification result; UART attach the device node, baud, mode, and wiring description. Do not submit real IPs, accounts, credentials, internal paths, internal log packages, or unpublicized verification material.
