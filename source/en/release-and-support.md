# Release, License, and Support

This page records the release status of public deliverables, the known limitations users will encounter, licensing, and problem-feedback information.

## Documentation Version Policy

This page defines the version policy for the entire public documentation set. The [Changelog](changelog.md) introduces the main features of the initial public release, `V2.0.0`, without pre-release development change or synchronization records.

- Documentation versions use major.minor.revision. The final revision number identifies small bug fixes, build-script adjustments, or documentation corrections within the same release series, without automatically changing individual software versions.
- `4P_doc/VERSION` is the sole source of the documentation revision, stored without the `V` prefix. Both Sphinx configurations read it directly. The initial changelog contains only a main-feature overview. Later revisions update version information in both languages and record user-visible changes.
- Software versions in the main, non-ROS, and ROS2 repositories remain identified by their own `VERSION`, ROS2 `package.xml`, package version, and `--version` output. Documentation revisions must not change these versions or require them to equal the documentation revision.
- Library ABI versions are independent of documentation and software versions. For application development, see the [API Reference](development/api-reference.md). Documentation updates do not imply a new software release or a device update.

## Version Set

| Item | Current version | Status |
|---|---|---|
| Documentation version | `V2.0.0` | See the [Changelog](changelog.md) for first-version features. |
| non-ROS demo/runtime package | `V2.0.0` | Standard path: `/root/demo`. Verify the whole package with `manifest.sha256`. |
| ROS2 package/install | `V2.0.0` | Standard path: `/root/ros2_demo/install`; package name: `robobaton_4p_ros2_demo`. See [ROS2 Demo Usage](usage/ros2-demo.md). |
| System image package | `V2.0.0` | [4P_V2.0.0_image.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/4P_V2.0.0_image.tar.gz); see [System Flashing](ops/system-flashing.md) for the procedure, checksums, and hardware-matching requirements. |

Current capabilities, compatibility, and known limitations are documented on this page and in the corresponding usage guides.

V2 source and documentation repositories use the `V2_main` main branch. Repository browsing, source links, and clone examples select it explicitly; the branch name does not replace version, manifest, or compatibility checks. Read the Docs build configuration is managed separately.

The online documentation continues to update based on user feedback. See the [Chinese](https://4p-docs.readthedocs.io/zh-cn/4pv2.main/) and [English](https://4p-doc-en.readthedocs.io/en/4pv2.main/) editions. Read the Docs `4pv2.main` identifies a deployment, not a software version or a fixed release snapshot.

This guide applies to `V2.0.0` software and its matching runtime packages. Verify each runtime package against its manifest and use the matching headers, libraries, applications, and configuration together.

UVC source, standalone build, USB management, and offline installation tools are under non-ROS Demo `scripts/env_setup/x5_usb/`. See {ref}`USB Development Entry Points <usb-uvc-development>` for commands and update boundaries. UVC runtime tools are included in the system. For development changes, use the standalone build and installation workflow.

(public-runtime-acceptance)=
## Runtime Package Verification

From the non-ROS Demo source checkout matching the runtime package, run `python3 scripts/verify_runtime_package.py demo --portable` to check source provenance, payload, symlinks, ELF, and ABI. `--portable` does not require files from the original toolchain. Omit it on the original build host to check the toolchain as well.

Before deployment, check the delivery inventory for a matching system image and runtime package. Updating the application alone does not update the system. See [System Flashing](ops/system-flashing.md) for downloads, flashing, and verification.

The matching system defaults to public NTP servers and the `Asia/Shanghai` (UTC+08:00) display timezone. See [NTP Sync](time-sync/ntp-sync.md) for time-source configuration, timezone checks, and synchronization status.

## Features and Requirements

| Path | Current capability | Constraints |
|---|---|---|
| Camera | `25/30/40/50/60fps`, default `30fps`; native NV12 at `1280x1088`, with `640x480`, `720x480`, and `1280x720` also available | Full four-camera operation or single-camera diagnostics only, not 2/3 cameras; rotation `180` only at `30fps`. |
| IMU | `25/50/100/200/400/800/1600Hz`, default `800Hz` | Requires a matching system and runtime package. The standalone demo reports monotonic host time, not Unix time. |
| non-ROS | Four H.264/H.265 RTSP streams, with either ROS1 bag or H.264 MP4 recording | Bag and MP4 are mutually exclusive; MP4 requires four H.264 streams. |
| ROS2 | Raw/compressed Image, CameraInfo, exposure observations, IMU, temperature, and IMU timing metadata | No RTSP, TF, or calibration. |
| Exposure and timestamps | Camera exposure estimates and camera/IMU timestamps | Neither actual exposure time nor physical synchronization accuracy is guaranteed. See [Data Contracts](development/data-contracts.md) for field meanings. |

## Known Limitations

- TF extrinsics, camera intrinsics, and distortion calibration are currently not provided.
- ROS2 does not provide RTSP; use non-ROS `/root/demo` when RTSP is needed.
- Run only one camera acquisition application at a time. Exit the previous application normally before switching, and keep `cam-service` running.
- non-ROS camera, RTSP, ROS1 bag, H.264 MP4, and the ROS2 image node publicly support `25/30/40/50/60fps`, default `30fps`; `--rotate 180` still supports only `30fps`.
- Cameras support hardware triggering only.
- CameraInfo only has width/height, and IMU orientation is unavailable.
- Camera exposure information is an estimate. It does not establish the actual exposure applied to a frame or its exposure midpoint.
- FSYNC diagnostics do not associate camera frames. A common time base does not establish physical sampling or exposure synchronization.
- Supported frame rates are configuration options. Sustained throughput depends on encoding, networking, storage, and subscriber load. When recording to eMMC or TF, avoid other high-throughput writes where possible. Follow [Saving Data](usage/save-data-guide.md) to check the final status and files.
- IMU capture requires realtime scheduling permission. Excessive system load can lead to dropped samples or a capture stop; see [Troubleshooting](troubleshooting.md).
- H.265 or four-channel high-frame-rate playback depends on the client's decode and render capability.
- Over Wi-Fi, video may stutter even with a single four-camera preview page. Video requests from a second preview page may also be rejected (HTTP `429`). Prefer Ethernet or USB networking when stable preview matters.
- UART1/UART7 use `3.3V` logic; DEBUG_UART uses `1.8V`. UART1 uses CN1 4-pin and UART7 CN2 5-pin. Power off before wiring; see [Hardware and Safety](getting-started/hardware-and-safety.md) for pins and signal order. The independent PPS input defaults on and uses `3.3V` logic; see [PPS Sync](time-sync/pps-sync.md).

## License and Support

| Item | Current status |
|---|---|
| Documentation/source license | Documentation, non-ROS example source, and ROS2 example source use Apache-2.0; governed by each repository's `LICENSE`. |
| Precompiled vendor dynamic-library license | Not covered by Apache-2.0; the current product binary restrictions are retained; delivered with the RoboBaton 4P product and licensed to run only on RoboBaton 4P hardware and its matching system; see `LICENSE_SCOPE.md` in the demo repository. |
| Technical support entry | WeChat: 189-2619-5421 |

## Problem Feedback Checklist

When submitting a problem, include the version, usage path, executed command, error text, and a necessary log summary: non-ROS attach the `manifest.sha256` verification result, camera ID, RTSP URL, codec/fps, and `ffprobe` output; ROS2 attach the launch command, topic names, `robobaton_imu_rate_monitor` output, and the `abi_manifest.sha256` verification result; UART attach the device node, baud, mode, and wiring description. Do not submit real IPs, accounts, credentials, internal paths, internal log packages, or unpublicized verification material.
