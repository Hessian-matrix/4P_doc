# Release, License, and Support

This page records the release status of public deliverables, the known limitations users will encounter, licensing, and problem-feedback information.

## Documentation Version Policy

This page defines the version policy for the entire public documentation set; [Changelog](changelog.md) records user-visible updates under this policy.

- Documentation versions use major.minor.revision. The final revision number identifies small bug fixes, build-script adjustments, or documentation corrections within the same release series, without automatically changing individual software versions.
- `4P_doc/VERSION` is the sole source of the documentation revision; both Sphinx language configurations read it directly. Each revision updates the latest versioned changelog entry and this page's version information in both languages.
- Software versions in the main, non-ROS, and ROS2 repositories remain identified by their own `VERSION`, ROS2 `package.xml`, package version, and `--version` output. Documentation revisions must not change these versions or require them to equal the documentation revision.
- SO SONAME/ABI versions are independent of documentation and software versions: `6` in `libicm42670.so.6` is the ABI major; real SO `6.0.0` and product `--version` are also distinct identifiers. Documentation revisions do not imply software re-release or a target-board update.


| Library | Real file | SONAME | Symbol nodes |
|---|---|---|---|
| ICM42670 | `libicm42670.so.6.0.0` | `libicm42670.so.6` | `ICM42670_X5_6.0` |
| SC132 | `libsc132.so.3.0.0` | `libsc132.so.3` | `LIBSC132_3.0` |
| PRRTSP | `libprrtsp.so.2.0.1` | `libprrtsp.so.2` | `LIBPRRTSP_2.0` |

Real-library revisions identify implementations; SONAME majors identify replaceable public contracts; symbol nodes distinguish compatible extensions from incompatible cutovers. They do not track product generations mechanically. SC132 currently uses ABI 3.0: rebuild consumers together against the current headers' time-domain, trigger-mode, and frame-info semantics; never add a `.so.2 -> .so.3` link. ROS2 includes only ICM42670 and SC132.

Current IMU capture uses kernel IIO public ABI 6.0, with nine exports in the table's symbol node. Rebuild all consumers with matching headers/libraries, removing old majors without shims. The matched **kernel IIO V4 capture module** must already bind the device; V2/V3 are incompatible even in host mode, and application packages do not upgrade it. Startup `camera_timestamp_path=observer|official` (default `official`) and `imu_timestamp_mode=host|tmst` (default `host`) provide four pairs in the same binary with the same IIO reads/owner. Stop/restart to change, without hot switching or runtime fallback. Host preserves MONOTONIC without a physical bound; tmst adds bounded-affine RAW mapping from kernel-owned FIFO/UI evidence while retaining native host/burst values. Saving/ROS2 bridge the selected native mode to realtime, with separate RAW/MONOTONIC bridge fields and timing schema v3. Independent FSYNC diagnostics are available; userspace SPI/spidev and automatic frame association are not provided. Default official camera time never uses the SIF MMIO observer and has unknown physical error (bounded timing validity `0`, uncertainty `UINT32_MAX`), meaning neither invalid imagery nor physical synchronization. Explicit observer retains strict `500µs` admission with fatal failures. See [Data Contracts](development/data-contracts.md), [non-ROS Usage](usage/non-ros-demo.md), and [ROS2 Usage](usage/ros2-demo.md).

## Version Set

| Item | Current version | Status |
|---|---|---|
| Documentation revision | `2.0.89` | This site updates continuously; see [Changelog](changelog.md) for revision details. This does not indicate a software version upgrade. |
| non-ROS demo/runtime package | `v2.0.0` | Default installation path: `/root/demo`; verify the whole package with `manifest.sha256`. This does not establish that the target board has artifacts matching current source installed. |
| ROS2 package/install | `v2.0.0` | Default installation path: `/root/ros2_demo/install`, package name `robobaton_4p_ros2_demo`. Source updates or local rebuilds do not establish the target board's installed revision or an official upgrade; check its actual manifests and loaded libraries. Before use, complete the corresponding path's actual checks per [ROS2 Demo Usage](usage/ros2-demo.md), [non-ROS Demo Usage](usage/non-ros-demo.md), and [Saving Data](usage/save-data-guide.md). |
| System image package | `V2.0.0` | [4P_V2.0.0_image.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/4P_V2.0.0_image.tar.gz); see [System Flashing](ops/system-flashing.md) for the procedure, checksums, and hardware-matching requirements. |

Feature additions, fixes, and compatibility changes are in [Changelog](changelog.md).

V2 source and documentation repositories use the `V2_main` main branch. Repository browsing, source links, and clone examples select it explicitly; the branch name does not replace version, manifest, or compatibility checks. Remote links require the branch and revision to be pushed; Read the Docs build configuration is managed separately.

The online documentation continues to update based on user feedback at the [Chinese](https://4p-docs.readthedocs.io/zh-cn/4pv2.main/) and [English](https://4p-doc-en.readthedocs.io/en/4pv2.main/) entry points; there is no separately pinned `stable` documentation version. Documentation revisions follow the policy above; Read the Docs `4pv2.main` is a deployment identifier, not a software version or immutable release snapshot. An official software release does not mean target-board runtime checks can be skipped. The public camera parameter set supports `25/30/40/50/60fps`, default `30fps`; the saving and ROS2 paths should be judged by actual results, exit codes, manifest, and target-board environment checks.

Current guides cover V2 software identified as `2.0.0` and source revisions explicitly listed in the changelog. An identical version string does not prove an identical artifact composition: check runtime manifests, actually linked libraries, and matching instructions. Match ICM-42670-P headers, libraries, consumers, and configuration as one set. Native rates are `25/50/100/200/400/800/1600Hz`, default `800Hz`; unsupported rates are explicitly rejected, not silently resampled. Documentation revisions do not establish board or system acceptance.

Current `sensor_web` source uses Rust/str0m with static musl `1.2.5` / mallocng, retaining the application-owned child process and WebRTC/SSE/recording entry points. Updating requires a complete matched runtime package and normal application restart, not a kernel, SO ABI, or published-image upgrade. It establishes neither arbitrary-duration leak freedom nor reconnect-free operation or closure of all capture failures. See [Source Builds](development/open-source-build.md), [non-ROS Usage](usage/non-ros-demo.md), and [Troubleshooting](troubleshooting.md) for requirements and limits.

Hardware identity, software `2.0.0`, documentation revision, and each SO ABI are independent dimensions, not substitutes for compatibility or acceptance. This update synchronizes the initial application runtime and documentation without changing software versions or existing image downloads.

UVC source, standalone build, USB management, and offline installation tools are under non-ROS Demo `scripts/env_setup/x5_usb/`. See {ref}`USB Development Entry Points <usb-uvc-development>` for commands and update boundaries. New online source links become accessible after the corresponding Demo revision is published. Moving sources and adjusting the installer CLI add no runtime functionality, software version, or ABI, and do not establish board deployment or acceptance.

(public-runtime-acceptance)=
## Initial Runtime Package and Verified Scope

The non-ROS `demo/` on `V2_main` now contains the complete ABI6 runtime payload matching the accepted composition, replacing the historical ABI5 package. Publication refreshes source provenance and the manifest only; executables, libraries, configuration, and launcher scripts match the accepted payload file by file. Software remains `2.0.0`; this is neither a new software version number nor stability certification for every combination.

SHA-256 of the public package's `demo/manifest.sha256`:

```text
ecb2a043e5d52ee4133b4ba9a018ec0af2c1b2ff1a271f3d2e5cab1ff9454b0f
```

Within the complete public Demo repository, run `python3 scripts/verify_runtime_package.py demo --portable` to check the source commit/inputs, payload, symbolic links, ELF, and ABI. `--portable` does not require the original build host's toolchain files, reproduce the build, or certify physical accuracy. Omitting it on the build host additionally checks the original toolchain. The matching **IIO V4 kernel module** must already be installed and bound; copying applications alone does not upgrade V2/V3 modules.

The accepted default is camera **official + IMU host**, four cameras at `1280×1088@30fps`, configured IMU `800Hz`, ABI6/IIO V4, and FSYNC enabled. Target-board results from 2026-11-16:

| Scope | Verified results |
|---|---|
| Capture and recovery | After flashing: three abnormal-owner recovery rounds, 3×30-second normal start/stop windows, and raw-only capture. Four cameras approximately 30fps, IMU approximately 796.5Hz, with normal STOP/ACK. |
| ROS2 | After flashing: 3×60-second windows passed four Image/CameraInfo streams, IMU/timing, rates, and start/stop; 4689 FSYNC tags were valid. This does not certify cross-machine DDS or every encoding path. |
| Recording readback | After flashing: short bag/MP4 passed actual four-camera decoding, continuous IMU sequences, and FSYNC. Before reflashing, the same frozen composition completed 30-minute MP4 readback: 54,003 decoded frames per camera, 1,433,821 IMU samples, and 54,006 valid FSYNC tags. This is same-composition component evidence, not a post-flash long recording. |
| USB and memory | After flashing: 600-second bidirectional NCM, 466.50Mbps host-to-board and 559.66Mbps board-to-host, followed by approximately 149 seconds of capture after unloading; 622,559 IMU samples without sequence gaps. Steady RSS approximately 9.6MiB; Slab approximately 84.3→92.8→86.7MiB, without sustained growth in this window. |
| Reboot, power loss, and time | Normal reboot and at least 10 seconds without any power while not recording passed autostart, network/USB enumeration, and persistent root/data-partition writes. Cold boot began in year 2000; the same application process later acquired time, with NTP `leap_none / clock_sync` confirmed around 336 seconds after boot. Network observation did not cover the first clock step itself. |

LPWM startup warnings remain. Host-to-board USB had 30,416 TCP retransmissions in this run (reverse direction: 0); both remain tracked initial-release issues. Acceptance does not establish eliminated scheduling tails, complete LPWM repair, physical synchronization within 1ms, arbitrary-duration leak freedom, 8-hour operation, every high-frame-rate/timestamp pair, or the full peripheral matrix. The `unknown_hardware_tail` physical-tail boundary remains; recording-time power-loss recovery and completeness when Web stops startup-auto MP4 early remain open.

**The existing official image download is unchanged.** Application-package and documentation updates do not establish that the existing image URL contains this composition or IIO V4. Confirm actual delivery inventories and checksums before flashing; see [System Flashing](ops/system-flashing.md).

## Current Implemented Capabilities

These are parameters and output contracts accepted by current public source, not acceptance of every mode, load, and duration combination.

| Path | Current capability | Constraints |
|---|---|---|
| Camera | `25/30/40/50/60fps`, default `30fps`; native NV12 `1280x1088`, discrete VSE `640x480`/`720x480`/`1280x720` | Full four-camera operation or single-sensor diagnostics only, not 2/3 cameras; rotation `180` only at `30fps`. Every entry uses only `vin_lpwm`. |
| IMU | Native `25/50/100/200/400/800/1600Hz`, default800Hz; host/tmst startup selector | Same IIO V4 capture; MONOTONIC host evidence retained in both modes, tmst adds RAW sample mapping. Watermark1, buffer4096 default, powers of two in256..8192. Library/standalone demos do not convert to realtime. |
| non-ROS | Four H.264/H.265 RTSP streams, with either ROS1 bag or H.264 MP4 saving | Bag and MP4 are mutually exclusive; MP4 requires H.264 and all four cameras. Standalone UART/CAN examples do not establish peripheral or combined-load acceptance. |
| ROS2 | raw/compressed Image, CameraInfo, exposure observations, IMU, temperature, IMU timing metadata | No RTSP, TF, or calibration; successful publication is not actual DDS reception. |
| Exposure/timing metadata | Latest ISP exposure estimates; IMU output retains native clocks and bridge observations | Exposure does not certify applied-frame identity; bridge half-width is not physical precision; no trigger-to-sample association. |

The camera `observer` thread uses `SCHED_FIFO/60` (not started in `official`), IMU owner `SCHED_FIFO/20`, and non-ROS consumers/ROS2 publication `SCHED_RR/3`; scheduling failure rejects startup without automatic IRQ/debug/realtime-quota changes. Observer retains `500µs` capture-window admission; official has unknown physical error. Host has no physical-error bound; tmst's `200µs` computational sample-mapping admission and the output bridge bracket are not physical accuracy. See [Data Contracts](development/data-contracts.md).

For per-group camera RAW-to-realtime projection, observer retains `200µs` bridge-bracket admission and fatal failure after three attempts; official uses the actual measured bracket even when wider, without stopping for that scheduling window, substituting current time for the trigger, or providing a finite-accuracy certificate. Actual clock-read failures, invalid clock values, and arithmetic errors still fail. IMU output bridges, TMST's `200µs` contract, `max_skew_ns`, grouping, and saving admission are unchanged; freedom from timing-related group drops is not established.

(capability-verification-boundary)=
## Capability and Verification Boundaries

| Area | Current conclusion and user-facing limits |
|---|---|
| High frame rate | Accepted settings do not promise sustained throughput for every saving, streaming, and ROS2 combination. Historical non-ROS `60fps` + `1600Hz` FSYNC console association for approximately `300s` under CPU/BPU load certifies only that composition's association observation, not saved-image decoding, ROS2 throughput, or losslessness of the new IIO composition. Current software provides independent FSYNC diagnostics only. |
| Bag pressure and group drops | Default minimum drop interval is `10`, measured by contiguous `source_group_order`, not producer `group_id`. Only fully encoded, unclaimed complete four-camera groups are eligible; writer-claimed groups stay protected. Without a legal old or incoming group, stop, drain to a readable partial bag, and exit nonzero. Intentional alternate saving requires explicit interval `2`. Historical high CPU/storage pressure exhausted the policy before `300s`; that failure retains its original scope. Keep bag or MP4 as the only high-throughput eMMC/TF writer where possible, without added storage write stress. This reduces contention risk, not a guarantee of sustained losslessness. Every dropped group means `data_complete=false`; see {ref}`Saving Data <persistence-fps-boundary>`. |
| Early stop of startup-auto MP4 | [INFERENCE] Current source lacks final producer health when Web stops CLI/YAML startup-auto MP4 early, preventing complete publication; the fixed Web `health_scope` label also does not establish an adopted session's health scope. Not fixed or reproduced on-device in this update. Judge Web-created dynamic sessions and startup-auto sessions retained until normal shutdown separately; see {ref}`Saving Limitation <startup-mp4-web-stop>`. |
| Sample completeness | Historical premature IMU admission closure and normal ROS2 exit ordering defects are fixed. Current STOP retains admission and drains; check final generation, fatal, scans, records/ACK, stop status, and actual payloads. `transport_complete` certifies only the stop cohort, not all physical tail data. Exact historical DDS loss identity/cause remains unrecoverable; equal short-smoke counts or continuous saved sequences do not prove every hardware sample was saved. `allow-counted` only counts invalid six-axis payloads; `strict` fails on them. Neither guarantees zero loss under arbitrary load. |
| ROS2 rate and SHM | The current default passed post-flash 3×60-second windows covering four Image/CameraInfo streams, IMU/timing, rates, and start/stop; see {ref}`Current Acceptance Scope <public-runtime-acceptance>`. Cross-machine DDS, sustained 60fps, and all paths remain unverified; the historical DDS difference remains unattributed. Per-participant `256 MiB` SHM is a capacity budget; metrics count normal sink publish returns only. |
| Long recording | The same frozen composition passed complete 30-minute four-camera/IMU MP4 readback before reflashing, with short bag/MP4 readback repeated after flashing; see {ref}`Current Acceptance Scope <public-runtime-acceptance>`. This does not certify 8-hour/arbitrary-duration operation or every pressure mode; older-composition results retain their historical scope. |
| Timestamp selectors and short smoke | Current official + host passed capture, recording readback, ROS2, USB stress, reboot, and non-recording power-loss recovery; see {ref}`Current Acceptance Scope <public-runtime-acceptance>`. The other three pairs remain selectable but are not certified by default-mode acceptance. Historical ABI5/IIO V3 results retain their original scope. |
| Capture availability and accuracy | Default official never starts the SIF MMIO observer, so scheduling tails exceeding that observer's `500µs` sampling window no longer cause default capture exits. This availability policy accepts unknown timing error; it is not improved accuracy or an arbitrary-load crash-free/loss-free guarantee. Explicit observer still stops on over-budget, missing, or unmatched observations without fallback. Actual invalid camera metadata, transport, ownership, and device failures still fail. IIO requires the matched V4 module (V2/V3 incompatible), a unique device, and valid scan/control identity. Overflow, push/evidence, I/O, quiesce, timing-evidence, and fatal errors must not be hidden by a successful prefix; TMST's `200µs` contract is unchanged. Old userspace FSYNC/Arm branches remain historical. |
| Encoding | Native bag JPEG strips private JPU APP9 without changing the ROS2 JPEG plugin. Clean bag JPEG decoding does not close H.264 RTSP `60fps` missing-reference/slice warnings. |
| USB/CAN | The matching new V2 Buildroot image candidate integrates USB3 Host/Device switching with CDC NCM, RNDIS, CDC ECM, four-camera UVC, ADB, and dedicated MSD, with factory-default NCM managed by system tool `switch_usb_gadget`. Older firmware may still default to RNDIS or lack NCM; installer updates preserve an existing boot choice. The computer must support CDC NCM; Windows compatibility is not certified. RNDIS/ECM remain manually selectable without automatic fallback; see [USB Interface Functions and Switching Limits](usage/usb-gadget-switch.md). It uses the image's existing `usb_f_ncm.ko` without kernel changes. Check enumeration, video reception, disk ejection, repeated switching, and reboot separately for each mode; one mode does not certify another. Default NCM passed 600-second bidirectional stress, unload recovery, and boot enumeration; see {ref}`Current Acceptance Scope <public-runtime-acceptance>`. Host-to-board retransmissions remain; all modes, repeated switching, and Windows compatibility are not certified. CAN application features do not establish matching-BSP payload integrity, sustained throughput, combined-load, latency, or error-recovery acceptance; no throughput is promised for the current system composition. |
| TF and single-sensor diagnostics | Do not remove the TF card or cut power during recording or writes. Finalize normally, sync, and successfully unmount before removal; see [TF Card Usage](getting-started/tf-card.md). Single-camera diagnostics are user-confirmed. |
| System image, time, and runtime dependencies | The accepted image passed flashing, normal reboot, non-recording power-loss recovery, autostart, network/USB, and persistent root/data-partition writes. Cold-boot NTP synchronization was confirmed around 336 seconds. The first clock-step instant, sustained lock, UTC accuracy, and recording-time power loss remain unverified; see {ref}`Current Acceptance Scope <public-runtime-acceptance>` and [NTP Sync](time-sync/ntp-sync.md). The existing official image URL is unchanged: confirm actual inventories instead of inferring composition from its name; see [System Flashing](ops/system-flashing.md). |

Judge functionality, actual saved/received payloads, exit status, and the target environment separately. Accepted parameters, association JSON, complete containers, and historical individual results do not substitute for current-composition acceptance.


## Known Limitations

- TF extrinsics, camera intrinsics, and distortion calibration are currently not provided.
- ROS2 does not provide RTSP; use non-ROS `/root/demo` when RTSP is needed.
- Camera applications exclusively hold camera/VIO/encoding resources; before switching, exit the old application and keep `cam-service` running.
- non-ROS camera, RTSP, ROS1 bag, H.264 MP4, and the ROS2 image node publicly support `25/30/40/50/60fps`, default `30fps`; `--rotate 180` still supports only `30fps`.
- Every camera acquisition entry supports only `vin_lpwm` (VIN LPWM hardware triggering); `none`, free-run, and `software_gpio` paths are no longer available.
- CameraInfo only has width/height, and IMU orientation is unavailable.
- Camera ABI 3.0 `exposure` freezes the latest ISP observation per frame; `status=1` is only an estimate and `0` means unavailable. Applied-frame identity, an error bound, and actual exposure midpoint are not guaranteed.
- Independent FSYNC enable options exist without camera-frame association outputs; a common realtime epoch does not establish exposure/physical sampling synchronization.
- Camera capture observers and IMU owner/consumer threads require realtime scheduling permission; configuration failure rejects startup. Saturated load can cause counted drops or acquisition failure; applications do not automatically change system IRQ, debug, or realtime quotas. Acceptance requires final health records and actual stored/received payloads; see [Data Contracts](development/data-contracts.md).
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
