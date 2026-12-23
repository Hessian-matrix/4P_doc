# Release, License, and Support

This guide covers RoboBaton 4P V2. For preview and recording, start with [First Power-On](getting-started/first-boot.md). No application installation is required.

## Versions

| Item | Current version | Status |
|---|---|---|
| Documentation version | `V2.0.0` | See the [Changelog](changelog.md) for first-version features. |
| non-ROS demo/runtime package | `V2.0.0` | Standard path: `/root/demo`. Verify the whole package with `manifest.sha256`. |
| ROS2 package/install | `V2.0.0` | Standard path: `/root/ros2_demo/install`; package name: `robobaton_4p_ros2_demo`. See [ROS2 Demo Usage](usage/ros2-demo.md). |
| System image package | `V2.0.0` | RoboBaton 4P V2 only. See [Download, Verification, and Flashing](ops/system-flashing.md). |

Documentation updates do not change the software on your device. [Check the installed versions](getting-started/first-boot.md) and [system compatibility](getting-started/product-and-compatibility.md) before upgrading. When building applications, use matching headers and libraries. See the [API Reference](development/api-reference.md) for interface and ABI versions.

- Online manuals: [中文](https://4p-docs.readthedocs.io/zh-cn/4pv2.main/) · [English](https://4p-doc-en.readthedocs.io/en/4pv2.main/).
- Source examples: Use the `V2_main` branch and follow [Build from Source](development/open-source-build.md).
- USB camera: The UVC tools are preinstalled. To change the video output or switching tools, follow the separate {ref}`USB build and installation instructions <usb-uvc-development>`.

(public-runtime-acceptance)=
## Runtime Package Verification

If you update the non-ROS application yourself, run `python3 scripts/verify_runtime_package.py demo --portable` on your development computer from the matching Demo source directory. It checks the source, files, symbolic links, ELF binaries, and ABI without requiring the original toolchain. If verification fails, do not replace the installed application. See [Deployment, Upgrade, and Rollback](development/deployment-and-upgrade.md). Updating an application does not upgrade the system.

The matching system defaults to public NTP servers and the `Asia/Shanghai` (UTC+08:00) display timezone. See [NTP Sync](time-sync/ntp-sync.md) for time-source configuration, timezone checks, and synchronization status.

## Features and Requirements

| Path | Current capability | Constraints |
|---|---|---|
| Camera | `25/30/40/50/60fps`, default `30fps`; native NV12 at `1280x1088`, with `640x480`, `720x480`, and `1280x720` also available | Full four-camera operation or single-camera diagnostics only, not 2/3 cameras; rotation `180` only at `30fps`. |
| IMU | `25/50/100/200/400/800/1600Hz`, default `800Hz` | Requires a matching system and runtime package. The standalone demo reports monotonic host time, not Unix time. |
| non-ROS | Four H.264/H.265 RTSP streams, with either ROS1 bag or H.264 MP4 recording | Bag and MP4 are mutually exclusive; MP4 requires four H.264 streams. |
| ROS2 | Raw/compressed Image, CameraInfo, exposure observations, IMU, temperature, and IMU timing metadata | No RTSP. The node does not publish TF or calibration parameters. |
| Exposure and timestamps | Camera exposure estimates and camera/IMU timestamps | Neither actual exposure time nor physical synchronization accuracy is guaranteed. See [Data Contracts](development/data-contracts.md) for field meanings. |

## Known Limitations

- The examples do not include device-specific intrinsics, distortion coefficients, or extrinsics. Load [offline calibration](usage/calibration-workbench.md) results in your application. The workbench does not write them back to the device.
- ROS2 does not provide RTSP; use non-ROS `/root/demo` when RTSP is needed.
- Run only one camera acquisition application at a time. Exit the previous application normally before switching, and keep `cam-service` running.
- The frame rates above apply to the non-ROS camera, RTSP, ROS1 bag, H.264 MP4, and the ROS2 image node. Select `30fps` when using `--rotate 180`.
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
| Precompiled libraries | Apache-2.0 does not cover the bundled vendor libraries. They are licensed only for use on RoboBaton 4P hardware with its matching system. See `LICENSE_SCOPE.md` in the Demo repository. |
| Technical support | WeChat: 189-2619-5421 |

## How to Report a Problem

Include your device and software versions, connection method, steps, expected result, and what happened instead. Include the error message or a screenshot if available. Depending on the problem, also provide:

- **Browser or recording**: Browser, storage location, recording format, and the result shown after stopping.
- **non-ROS or RTSP**: Command, camera ID, RTSP path with the address hidden, codec, frame rate, `ffprobe` output, and `manifest.sha256` verification result.
- **ROS2**: Launch command, relevant topics, `robobaton_imu_rate_monitor` output, and `abi_manifest.sha256` verification result.
- **Serial port**: Device node, baud rate, operating mode, and wiring.

Remove passwords, account names, network addresses, and other sensitive details from screenshots, commands, and logs before sharing them.
