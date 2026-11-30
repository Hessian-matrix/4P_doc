# Release, License, and Support

This page records the release status of public deliverables, the known limitations users will encounter, licensing, and problem-feedback information.

## Documentation Version Policy

This page defines the version policy for the entire public documentation set. The [Changelog](changelog.md) introduces the main features of the initial public release, `V2.0.0`, without pre-release development change or synchronization records.

- Documentation versions use major.minor.revision. The final revision number identifies small bug fixes, build-script adjustments, or documentation corrections within the same release series, without automatically changing individual software versions.
- `4P_doc/VERSION` is the sole source of the documentation revision, stored without the `V` prefix. Both Sphinx configurations read it directly. The initial changelog contains only a main-feature overview. Later revisions update version information in both languages and record user-visible changes.
- Software versions in the main, non-ROS, and ROS2 repositories remain identified by their own `VERSION`, ROS2 `package.xml`, package version, and `--version` output. Documentation revisions must not change these versions or require them to equal the documentation revision.
- Library ABI versions are independent of documentation and software versions. For application development, see the [API Reference](development/api-reference.md). Documentation updates do not imply a new software release or a device update.

Use the matched system, runtime packages, headers, and libraries together. Updating an application does not update the system. See [Data Contracts](development/data-contracts.md) for timestamp and diagnostic fields and the [non-ROS](usage/non-ros-demo.md) and [ROS2](usage/ros2-demo.md) guides for startup options.

## Version Set

| Item | Current version | Status |
|---|---|---|
| Documentation version | `V2.0.1` | See the [Changelog](changelog.md) for updates. |
| non-ROS demo/runtime package | `V2.0.0` | Preinstalled at `/root/demo`; verify the whole package with `manifest.sha256`. |
| ROS2 package/install | `V2.0.0` | Preinstalled at `/root/ros2_demo/install`, package name `robobaton_4p_ros2_demo`. See [ROS2 Demo Usage](usage/ros2-demo.md), [non-ROS Demo Usage](usage/non-ros-demo.md), and [Saving Data](usage/save-data-guide.md). |
| System image package | `V2.0.0` | [4P_V2.0.0_image.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/4P_V2.0.0_image.tar.gz); see [System Flashing](ops/system-flashing.md) for the procedure, checksums, and hardware-matching requirements. |

Current capabilities, compatibility, and known limitations are documented on this page and in the corresponding usage guides.

V2 source and documentation repositories use the `V2_main` main branch. Repository browsing, source links, and clone examples select it explicitly; the branch name does not replace version, manifest, or compatibility checks. Read the Docs build configuration is managed separately.

The online documentation continues to update based on user feedback at the [Chinese](https://4p-docs.readthedocs.io/zh-cn/4pv2.main/) and [English](https://4p-doc-en.readthedocs.io/en/4pv2.main/) entry points; there is no separately pinned `stable` documentation version. Documentation revisions follow the policy above; Read the Docs `4pv2.main` is a deployment identifier, not a software version or immutable release snapshot. An official software release does not mean target-board runtime checks can be skipped. The public camera parameter set supports `25/30/40/50/60fps`, default `30fps`; the saving and ROS2 paths should be judged by actual results, exit codes, manifest, and target-board environment checks.

Current guides cover the initial `V2.0.0` software release and its matching runtime packages. An identical version number does not mean artifacts can be mixed; use the delivery inventory to check that the system and runtime package match before deployment.

To update the browser dashboard, update the complete matching runtime package and restart the application normally. Refreshing the page alone does not update the running code. See [Source Builds](development/open-source-build.md) and [non-ROS Usage](usage/non-ros-demo.md).

Hardware identity, software `2.0.0`, documentation revision, and each SO ABI are independent dimensions, not substitutes for compatibility or acceptance. Factory systems, images, and public runtime packages use the current release composition.

UVC source, standalone build, USB management, and offline installation tools are under non-ROS Demo `scripts/env_setup/x5_usb/`. See {ref}`USB Development Entry Points <usb-uvc-development>` for commands and update boundaries. UVC runtime tools are included in the system. For development changes, use the standalone build and installation workflow.

(public-runtime-acceptance)=
## Initial Runtime Package and Verified Scope

Use the complete matching non-ROS `demo/` package from `V2_main` and check its manifest before deployment. The results below apply only to the listed settings and test scope.

SHA-256 of the public package's `demo/manifest.sha256`:

```text
ecb2a043e5d52ee4133b4ba9a018ec0af2c1b2ff1a271f3d2e5cab1ff9454b0f
```

To verify the prebuilt package above, create a separate worktree of the complete public Demo repository at `e95a14ae682a9fffed0f4323fe34c7f6e957564d` and run `python3 scripts/verify_runtime_package.py demo --portable` there. Later source changes on `V2_main` are not build inputs for this package. `--portable` does not require the original build host's toolchain files or certify physical accuracy.

Capture, start and stop, ROS2 output, and short bag/MP4 readback were checked with the default camera `official` and IMU `host` combination, four cameras at `1280×1088@30fps`, and the IMU set to `800Hz`. The same runtime configuration also completed a 30-minute MP4 readback. Default NCM passed bidirectional transfer and post-load capture checks; TCP retransmissions were still observed in the host-to-board direction.

Normal reboot and power-loss recovery while not recording were checked. This does not establish complete recording recovery after a power loss. After cold boot, network time synchronization may take time; confirm synchronization before recording.

Check the delivery inventory for a matching system image and runtime package. See [System Flashing](ops/system-flashing.md) for image downloads, flashing, and verification.

The system automatically synchronizes with public NTP servers. All current images display time in `Asia/Shanghai` (UTC+08:00) by default. See [NTP Sync](time-sync/ntp-sync.md) for time-source configuration, timezone checks, and synchronization status.

## Current Implemented Capabilities

These are parameters and output contracts accepted by current public source, not acceptance of every mode, load, and duration combination.

| Path | Current capability | Constraints |
|---|---|---|
| Camera | `25/30/40/50/60fps`, default `30fps`; native NV12 `1280x1088`, with `640x480`, `720x480`, or `1280x720` available | Full four-camera operation or single-camera diagnostics only, not 2/3 cameras; rotation `180` only at `30fps`. |
| IMU | `25/50/100/200/400/800/1600Hz`, default `800Hz` | Requires the matched system and runtime package; unsupported rates are rejected. The standalone example does not convert sample time to Unix time. |
| non-ROS | Four H.264/H.265 RTSP streams, with optional ROS1 bag or H.264 MP4 recording | Bag and MP4 are mutually exclusive; MP4 requires all four cameras and H.264. |
| ROS2 | Raw/compressed Image, CameraInfo, exposure observations, IMU, temperature, and IMU timing metadata | No RTSP, TF, or calibration; successful publication does not guarantee subscriber receipt. |
| Exposure and timing | Camera exposure estimates and camera/IMU timestamps | Do not establish actual exposure time or physical synchronization accuracy. See [Data Contracts](development/data-contracts.md). |

IMU capture and camera `observer` mode require realtime scheduling permissions. Startup fails if permission is insufficient; see [Troubleshooting](troubleshooting.md).

(capability-verification-boundary)=
## Capability and Verification Boundaries

| Area | Current conclusion and user-facing limits |
|---|---|
| High frame rates and sustained recording | Sustained throughput depends on encoding, network, subscriptions, and storage. Results do not establish sustained `60fps` recording, every combination, or arbitrary recording duration. When recording to eMMC or TF, avoid concurrent heavy writes and check the actual output and completeness as described in [Saving Data](usage/save-data-guide.md). |
| Startup MP4 | For recordings started through CLI/YAML, exit the application normally to finalize; do not stop them early from the dashboard. To start and stop independently from the dashboard, create the session there. See {ref}`the recording limitation <startup-mp4-web-stop>`. |
| ROS2 | Default-combination tests do not cover cross-machine DDS, sustained high frame rates, or every encoding path. Check actual receipt at the subscriber. |
| Timestamps | Changing a setting requires restarting the application. Default-combination test results do not cover other combinations. System clock synchronization or the presence of timing fields does not prove physical synchronization. |
| USB/CAN | USB defaults to NCM; RNDIS/ECM can be selected manually without automatic fallback. The computer must support the selected protocol; Windows NCM compatibility has not been verified. See [USB Interface Modes and Switching](usage/usb-gadget-switch.md). Throughput and reliability of USB modes and CAN depend on the actual devices and conditions. |
| TF card | Do not remove the card or cut power during recording or writes. Finalize writes and unmount the card successfully before removal. See [TF Card Usage](getting-started/tf-card.md). |


## Known Limitations

- TF extrinsics, camera intrinsics, and distortion calibration are currently not provided.
- ROS2 does not provide RTSP; use non-ROS `/root/demo` when RTSP is needed.
- Run only one camera acquisition application at a time. Exit the previous application normally before switching, and keep `cam-service` running.
- non-ROS camera, RTSP, ROS1 bag, H.264 MP4, and the ROS2 image node publicly support `25/30/40/50/60fps`, default `30fps`; `--rotate 180` still supports only `30fps`.
- Cameras support hardware triggering only.
- CameraInfo only has width/height, and IMU orientation is unavailable.
- Camera ABI 3.0 `exposure` freezes the latest ISP observation per frame; `status=1` is only an estimate and `0` means unavailable. Applied-frame identity, an error bound, and actual exposure midpoint are not guaranteed.
- Independent FSYNC enable options exist without camera-frame association outputs; a common realtime epoch does not establish exposure/physical sampling synchronization.
- H.265 or four-channel high-frame-rate playback depends on the client's decode and render capability.
- UART1/UART7 use `3.3V` logic, DEBUG_UART uses `1.8V`; see the corresponding guides for camera mapping and FOV. UART1 uses CN1 4-pin and UART7 CN2 5-pin. Independent PPS input defaults on and uses `3.3V` logic; see [PPS Sync](time-sync/pps-sync.md) for wiring and input checks. UART power-pin load ratings and hot-plug conditions still await confirmation; wire with power off by default. See [Hardware and Safety](getting-started/hardware-and-safety.md) for pin numbers and signal order. A shared camera/IMU trigger wire does not automatically associate samples and exposures.

## License and Support

| Item | Current status |
|---|---|
| Documentation/source license | Documentation, non-ROS example source, and ROS2 example source use Apache-2.0; governed by each repository's `LICENSE`. |
| Precompiled vendor dynamic-library license | Not covered by Apache-2.0; the current product binary restrictions are retained; delivered with the RoboBaton 4P product and licensed to run only on RoboBaton 4P hardware and its matching system; see `LICENSE_SCOPE.md` in the demo repository. |
| Technical support entry | WeChat: 189-2619-5421 |

## Problem Feedback Checklist

When submitting a problem, include the version, usage path, executed command, error text, and a necessary log summary: non-ROS attach the `manifest.sha256` verification result, camera ID, RTSP URL, codec/fps, and `ffprobe` output; ROS2 attach the launch command, topic names, `robobaton_imu_rate_monitor` output, and the `abi_manifest.sha256` verification result; UART attach the device node, baud, mode, and wiring description. Do not submit real IPs, accounts, credentials, internal paths, internal log packages, or unpublicized verification material.
