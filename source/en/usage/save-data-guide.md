# Saving Data

## 1. Record and Save from Web (Recommended)

For everyday recording, use the Web workflow: **open the device homepage → select format and storage → start → stop and wait for finalization → check results and path → copy the data**. The preflashed system starts `sensor_demo` automatically at boot; there is no need to log in over SSH or start another instance. See [non-ROS Demo Usage](non-ros-demo.md) for Web access and manual startup.

Recording saves the device's four cameras and the same IMU. It is **not a screen recording and does not automatically download to your computer**. Only one ROS1 bag or H.264 MP4 session can run at a time.

### 1.1 Open the Recording Card

1. Connect the device as described in [First Boot](../getting-started/first-boot.md), then open `http://<device-ip>/` in your computer's browser.
2. Find the **Recording and Saving** card on the homepage. On wide screens it is beside the cameras, attitude, and telemetry; on narrow screens, scroll down without switching pages.
3. Wait for fresh device status. Before your first session it should be idle. If recording is already active, identify its purpose before stopping someone else's session.

```{figure} ../_static/images/recording-card.png
:alt: Web Recording and Saving card with format, storage, start/stop/query controls, duration, written size, and a collapsed details section
:width: 325px
:align: center

Recording card detail. Set format and storage first; after stopping, expand Recording details and guidance to check the outcome and device path.
```

Use only a trusted isolated LAN. This page has no authentication: anyone reaching the device can start or stop recording. Do not expose it to the Internet or an untrusted network. Before recording, confirm system time using [System Time Synchronization](../time-sync/system-time-sync.md); a common time axis does not establish physical synchronization.

### 1.2 Select Format and Storage

Choose **Format** according to your intended use:

| Format | Saved content | Intended use |
|---|---|---|
| ROS bag | One ROS1 bag v2.0 file with four JPEG image streams, camera info, frame metadata, and native IMU | ROS1 message tools or later extraction/analysis; recording itself does not require ROS installation |
| MP4 · Four-channel H.264 | One session directory with four `cameraN.mp4` files, timestamp indexes, camera parameters, native IMU CSV, and exposure/status/publication sidecars | Direct video playback with companion sensor data; requires four-channel H.264 encoding |

Prefer MP4 for directly playable video. If unavailable, check the page's capability message; working preview alone does not establish MP4 readiness. MP4 does not support frame skipping.

Choose device-side storage under **Storage location**:

| Option | Fixed save root | Notes |
|---|---|---|
| Runtime directory / eMMC | `/root/demo/save_data` | Fixed absolute path, independent of the executable location; not your computer's download directory |
| TF card | `/mnt/sdcard/recordings` | Confirm the actual mount using [TF Card Usage](../getting-started/tf-card.md); absent/unmounted TF fails without falling back to eMMC |

**Copy recordings off the device before reflashing**: `/root/demo/save_data` and the CLI/YAML default `/root/demo/save_mp4/` reside in the system partition. Retaining `/userdata` does not retain these directories. See [Configuration Backup, Migration, and Reset](../ops/backup-and-restore.md) for backup and restore scope.

With Runtime / eMMC selected, the device allocates a bag file at `/root/demo/save_data/session-<id>.bag` or an MP4 session directory at `/root/demo/save_data/session-<id>`. The device generates `<id>`; use the actual output path in the details. Existing data remains in its original directory, without automatic moves or deletion. Fixed directories retain the existing symlink security checks; symlinks cannot bypass path constraints.

At start, the device checks that the target storage has at least `64 MiB` free; this does not guarantee enough space for the whole session. Free space in the details belongs to an assigned session path. Before the first recording it may remain at the initial `0 B`, and changing the storage selector does not immediately query that disk. See {ref}`Recording Details Explained <web-recording-details>`. Web does not accept custom paths, and YAML `save_data.save_path` does not change its fixed paths. CLI/YAML save-path semantics and the default `/root/demo/save_mp4/` are unchanged; use the advanced CLI/YAML startup instructions below for custom paths.

### 1.3 Start and Observe Recording

1. Leave Advanced options at their defaults for ordinary recording. Click **Start Recording** once and wait for device confirmation.
2. Confirm the device reports recording, then observe **Duration (device clock)** and **Written**. Command acceptance, advancing duration, or increasing bytes does not establish final data completeness.
3. Expand the details for actual session, format/storage, output path, and drop counts. Avoid storage stress, large copies/downloads, archive extraction, or data conversion during recording; keep this as the only high-throughput disk-writing task where possible.

Written size uses decimal MB, switches to GB at `1 GB`, and keeps two decimal places (`1 MB = 1,000,000 B`, `1 GB = 1,000,000,000 B`). This is display conversion only; device byte counters are unchanged.

Controls are disabled when status is missing/stale, a command is pending or uncertain, or the device cannot start. Use **Query Status** to inspect actual state. A timeout does not mean the command was not executed; do not blindly resend. Recording/storage faults report failed/partial results; source faults can still stop acquisition.

### 1.4 Stop, Wait for Finalization, and Check Results

1. Click **Stop Recording** once. The device must drain queues, close files, and finalize MP4 when selected. **Do not cut power, remove TF, or delete output files during finalization.**
2. Wait for the stopping/finalization message to finish, then expand **Recording details and guidance**.
3. Check **Final outcome** is `published_complete` and **Completeness / cleanup** shows both **Data complete: Yes · Cleanup complete: Yes** (`data_complete=true`, `cleanup_complete=true` in the API). Then cross-check actual payloads using the format-specific acceptance instructions below.
4. Note the **Session ID** and **Output path (on device)** for this session. The device allocates paths; use the final displayed value rather than guessing a session name. Complete MP4 output is a directory; bag output is one `.bag` file.

An accepted stop request, a stopped timer, playable MP4, or readable bag alone does not prove completeness. `partial`, `failed`, `aborted`, `.partial`, or incomplete cleanup is not complete data. Keep outputs and errors for recovery/diagnosis; incomplete cleanup blocks a new session.

Web-created dynamic sessions provide their final result without exiting the acquisition process and also log `SENSOR_RECORDING_RESULT`. Cameras, IMU, and Web preview continue after recording stops, so another session can be started. **Collapsing details, closing or refreshing the page, and network loss do not stop recording.** Reopen the page and query actual device state. Refresh resets browser-local options and clears preview gyro bias without changing device recording state. `Esc` only exits single-camera expansion; it does not stop recording.

(web-recording-details)=
### 1.5 Recording Details Explained

Click **Recording details and guidance** at the bottom of the recording card to expand it; click again to collapse. This only changes visibility and does not start or stop recording. The following idle-interface example has its session ID redacted; it does not indicate a successfully completed recording.

```{figure} ../_static/images/recording-details.png
:alt: Expanded recording details on the real device, with eight status fields and four guidance notes; session ID redacted
:width: 574px
:align: center

Real idle state with details expanded. Interpret `0 B`, empty format/outcome, the unassigned path, and Data complete: No in context; they do not establish a failed recording or a full disk.
```

#### Status Fields

| Field | Meaning and interpretation | Limits |
|---|---|---|
| Free space | Available bytes reported by the device, in `B`, queried on the filesystem containing the current/last session path | May remain at the initial `0 B` before a path is assigned. This is neither your computer's free space nor a preflight check of the currently selected storage. After selecting TF, do not use the previous eMMC session's value to judge TF capacity |
| Dropped groups | Image groups dropped in a bag session, counting groups rather than individual camera frames | Not browser preview drops or IMU sample loss. `0` does not prove end-to-end losslessness; check final outcomes and payloads |
| Dropped encoded frames | For an MP4 session, this replaces the previous label and counts dropped H.264 encoded frames across all four cameras | Not common four-camera groups or IMU samples; do not compare directly with bag groups. The idle screenshot has no MP4 session yet, so it shows Dropped groups |
| Final outcome | Publication result returned after stop/finalization; `—` when idle without a result, or No final result yet for an unfinished active session | Complete publication requires `published_complete`. `published_partial`, `aborted`, `cleanup_incomplete`, or bag's `published_durability_unproven` is not complete success. Also check completeness/cleanup below and actual payloads |
| Session ID | Identifies device recording sessions and correlates status with `SENSOR_RECORDING_RESULT` | An ID may appear in the initial idle state; a number alone does not mean recording was created. It is neither a timestamp nor the session UUID in bag data. Record the actual value; do not copy the screenshot or guess paths |
| Format / storage | Device-reported format and storage for the current/last session; format is `rosbag` or `mp4`, or may be `—` before a session | Not the selectors preparing the next recording; changing selectors does not move existing files. Runtime directory / eMMC in the initial idle state does not mean output has been created |
| Output path (on device) | Device-assigned bag file or MP4 session directory; The device has not assigned a path yet means none is available | Not a computer path or download link. Note the final value after stopping. Abnormal outputs are for recovery/diagnosis; an existing path does not prove completeness. Do not delete during recording or finalization |
| Completeness / cleanup | Data complete reports recording completeness; Cleanup complete means this recording has finished finalization | Cleanup complete: Yes does not mean files were deleted or data is complete. Initial idle No / Yes means there is no complete recording result yet; do not declare failure from this field during recording either. Both must be Yes at completion; incomplete cleanup blocks new sessions |
| Health scope | `callback_window` means checks cover only this dynamic recording window, not a health-pass indicator | Does not establish losslessness outside the window, across the whole application, or physical synchronization. The Web/API currently always displays this value; for startup-auto MP4, check sidecar `imu_health_scope` and final outcomes under {ref}`Startup-Auto MP4 Limits <startup-mp4-web-stop>` |

#### The Four Guidance Notes

1. **Trusted LAN and permissions:** there is no login authentication; anyone reaching the device can control recording. Use a trusted isolated LAN only, without Internet port forwarding or exposure to untrusted networks.
2. **Device-allocated fixed paths:** Runtime / eMMC uses the fixed absolute directory `/root/demo/save_data`, not a path derived from the executable location; TF still uses `/mnt/sdcard/recordings`. Web accepts no custom path and has no download button. Unavailable TF does not fall back to eMMC. Existing data is not automatically moved or deleted, and symlink security constraints are unchanged.
3. **One session and native data:** only one bag or MP4 can record at a time. Native IMU and the corresponding camera data are saved; Web preview decimation, filtering, and attitude gyro-bias calibration affect preview only, not saved data. MP4 saves four H.264 files, not a Web screen capture.
4. **Network loss does not stop recording; stop still needs finalization:** closing the page or losing the network sends no stop command. After a command timeout, use Query Status instead of blindly resending. After stopping, wait for the device's final outcome without cutting power or removing TF. Then copy the data as described next.

### 1.6 Copy Saved Data to Your Computer

Wait until recording has stopped and finalization has completed, then copy data from the device using SSH/SCP file transfer. **The current Web page has no file-download button.** Connect a file-transfer tool to the device, open the final output path you noted, and copy the bag file or the entire MP4 session directory. Do not copy only the four MP4s and omit timestamps, IMU, camera parameters, or other sidecars.

Alternatively, run the following in a **terminal on your computer**. Set `DEVICE_IP` to the device address and `REMOTE_PATH` to the actual final path shown on the page. `session-123` is only an example, not a fixed session name:

```bash
DEVICE_IP='<device-ip>'
mkdir -p ./recordings

# ROS bag: copy one file
REMOTE_PATH='/root/demo/save_data/session-123.bag'
scp "root@${DEVICE_IP}:${REMOTE_PATH}" ./recordings/

# MP4: copy the entire session directory (choose the matching format)
REMOTE_PATH='/root/demo/save_data/session-123'
scp -r "root@${DEVICE_IP}:${REMOTE_PATH}" ./recordings/
```

For TF, use the actual `/mnt/sdcard/recordings/...` path from the details. Clean up only identified historical sessions after copying and checking the data. Never delete staging, markers, or output paths during recording. See section 6 for offline MP4-to-JPEG conversion and section 8 for bag inspection/extraction.

### 1.7 Advanced Options and Completeness Boundaries

Advanced options is initially collapsed; ordinary recording does not require changes. For bag, frame skip defaults to `0` (save every group) and minimum drop interval to `10`. Explicit frame skip `1` (alternate groups) requires interval `2`. MP4 does not support frame skipping. The interval constrains drop policy, not sustained losslessness. Invalid hidden values automatically open the section for validation feedback.

Expanding or collapsing advanced options/details does not stop recording, reset current options or gyro bias, or interrupt video, telemetry, or attitude preview. Saved data uses native IMU; Web preview decimation, filtering, and attitude calibration do not change saved values.

Sections 2–5 and 7 below are **advanced deployment checks, custom parameters/paths, and CLI/YAML startup recording**, not prerequisites for everyday Web recording. They apply to complete packages whose `sensor_demo --help` includes both `--record-bag <absolute-path>` and `--record-mp4-dir <absolute-directory>`. Do not start a duplicate `sensor_demo` while the boot-started instance is active. Before manual operation, stop this package's instance normally using {ref}`Stop, Restart, and Boot Autostart <non-ros-autostart>`, keeping `cam-service` running.

(startup-mp4-web-stop)=
```{warning} Early Web Stop of Startup-Auto MP4
MP4 started through CLI `--record-mp4-dir` or YAML `save_data.save: true` requires normal application shutdown before checking final IMU health. Even when the page offers Stop Recording, shut down the application normally to finalize this session. Do not stop it early through Web or treat successful remux alone as complete publication.

Create dynamic MP4 from Web for independently started/stopped sessions. For startup-auto MP4 with a custom path, stop the application normally per {ref}`Start/Stop Instructions <non-ros-autostart>`, then check sidecar `imu_health_scope=producer_session`, final outcome, and actual payloads. The Web/API's fixed `health_scope=callback_window` label does not identify this case's actual scope. Normal shutdown does not guarantee completeness; other errors still produce failed/partial results.
```

Web-created dynamic MP4 uses `imu_health_scope=callback_window`, covering only that recording window, not losslessness outside it or throughout the application's lifetime. For startup MP4, check the final result with `imu_health_scope=producer_session` after application exit. Starting and stopping may take time; rely on device-confirmed state and the final outcome. Supported frame rates are a parameter range, not a zero-loss guarantee; see section 9 for load boundaries.

When storage backlog prevents the drop policy from being met, bag recording stops and retains partial data. Wait for saving to finish after normal shutdown; stopping a dynamic Web session does not stop sensor acquisition. See {ref}`Initial Runtime Package and Verified Scope <public-runtime-acceptance>` for verified scope, without a guarantee of complete saving at every duration or load.

| Mode | Entry | Main output | Complete-save criterion |
|---|---|---|---|
| H.264 MP4 | `--record-mp4-dir` | One session directory | `SENSOR_MP4_RESULT ... outcome=published_complete data_complete=yes cleanup_complete=yes ... success=yes` |
| ROS1 bag | `--record-bag` | One `.bag` file | `SENSOR_BAG_RESULT ... bag_outcome=published_complete data_complete=yes cleanup_complete=yes ... success=yes` |

For startup command-line recording, also check process exit code 0 and an explicitly complete corresponding `SENSOR_*_RESULT`. Dynamic Web sessions use the session final result described above. Partial, `data_complete=no`, or relevant errors are recovery/diagnostic data only.

`complete` means this recording's outputs were completely published, not that every physical sample or exposure observation was saved. Default `allow-counted` counts invalid six-axis payloads and continues; `strict` fails on them. Inspect session, drop, and write errors. For MP4, use `imu_health_scope` to distinguish the recording window (`callback_window`) from the whole application session (`producer_session`). Startup-auto sessions also require the final health summary, recording counts, sequence continuity, and error counters described below. `transport_complete` covers only its reported data range, not every physical sample. Tmst's `200µs` time-mapping admission limit is not a physical-accuracy guarantee.

Camera images/metadata use the selected observer/official realtime trigger estimate or opt-in exposure-midpoint estimate. Saving bridges IMU host MONOTONIC→REALTIME or tmst RAW→REALTIME per burst, according to startup `imu_timestamp_mode`; it never overwrites the original MONOTONIC host estimate in tmst mode. Bag `/imu/data` Header and MP4 `imu.csv` `sample_realtime_ns` are output values. Bag `/robobaton/imu/timing` JSON and CSV retain mode, raw FIFO low16 `fifo_tmst`, `sample_raw_ns`, `timestamp_uncertainty_ns`, native host/burst evidence, identity/origin, and correctly labeled separate MONOTONIC/RAW bridge bases/half-width. Host RAW sample is zero and sample uncertainty is `UINT32_MAX`; bridge uncertainty and tmst `200µs` computational admission are not physical precision. Image CSV remains microsecond-quantized group time; exposure sidecars retain per-camera input times. Bag record time reads realtime independently and preserves backward steps; MP4 playback remains relative/nominal. A common epoch is not physical synchronization; synchronize before recording.

Bag timing schema `robobaton_imu_timing_v3` matches ROS2 `/robobaton/imu/timing`; bag `/robobaton/session_config` records `camera_timestamp_path` and `imu_timestamp_mode`. The current default is camera official + IMU host. Choose any observer/official and host/tmst pair through [non-ROS YAML/CLI](non-ros-demo.md); stop/restart to change, without hot switching or failure fallback. Every pair requires a compatible delivered system; updating the application does not upgrade the system. FSYNC diagnostics are saved in the timing topic/IMU CSV, without a separate sidecar. Timestamp choices do not remove `max_skew_ns`, frame-group, or saving-integrity limits, or provide a physical-synchronization guarantee. See [Data Contracts](../development/data-contracts.md) for mode differences, `500µs`/`200µs` admission limits, and fields; see {ref}`Initial Runtime Package and Verified Scope <public-runtime-acceptance>` for verified scope.

Bag `/cameraN/frame_metadata`, tee `camN/frames.jsonl`, and MP4 `exposure.jsonl` save per-frame `exposure`. `status=1` is a latest-ISP observation estimate, not certified applied exposure; `0` is unavailable, without carrying earlier values forward. The MP4 sidecar describes input frames and may outnumber encoded frames; join by camera and microsecond-quantized group-trigger time against timestamp CSV. See [Exposure Observations](../development/data-contracts.md#per-frame-exposure-observations) for fields, join keys, and limits.

## 2. Advanced: Version and Runtime Package Consistency

Every deployment must copy the complete `demo/` runtime package, not just replace `sensor_demo` or a single `.so`.

On the development host, verify the public prebuilt package against its matching source as described in {ref}`Release and Support <public-runtime-acceptance>`. For a package you built, see [Source Builds](../development/open-source-build.md).

After entering this deployment's directory on-device, verify:

```bash
DEMO_DIR=/root/demo  # change to the actual full runtime package directory
cd ${DEMO_DIR}
sha256sum -c manifest.sha256
cat VERSION
./sensor_demo --version
```

`VERSION`, program `--version`, and loaded `libsc132`, `libprrtsp`, `libicm42670` product versions and ABI information must belong to the same V2 package. Do not mix same-named dynamic libraries from system directories, old deployments, or other projects.

The runtime package's AArch64 ELFs, `runtime-provenance.json`, and `manifest.sha256` must be consistent. Follow the actual `VERSION` inside the deployment package, not a version inferred from the document title.

## 3. Pre-Run On-Device Checks

### 3.1 Hardware and Processes

The current four-camera saving path requires:

- All four cameras connected;
- Fresh IMU data continuing to arrive, using a delivered system compatible with the application; updating the application does not upgrade the system;
- `cam-service` running normally;
- No other `cam_demo` or `sensor_demo` occupying the cameras at the same time;
- Trigger mode is only `vin_lpwm`.

Check:

```bash
pgrep -a cam-service
pgrep -a -f '(^|/)(cam_demo|sensor_demo)( |$)' || true
```

Do not use a fuzzy `killall` or `pkill -f` to clean up unknown processes. If another camera application is found, first confirm its identity and purpose, then stop it per that application's own exit protocol.

### 3.2 Storage Directory

The save path must be an absolute path. The program tries to create missing parent directories, but the final path and its parent must be writable; for ROS1 bag the parent directory also cannot bypass path constraints through symlinks:

```bash
mkdir -p /root/data/robobaton
findmnt -T /root/data/robobaton
df -h /root/data/robobaton
df -i /root/data/robobaton
```

Before starting, reserve enough capacity for video, temporary staging, final publication, and failure recovery.

For TF storage, follow [TF Card Usage](../getting-started/tf-card.md) to identify the SD device, partition, and exact mount backing first. Do not create the save directory or start recording when unmounted, to avoid writing into tmpfs or the system disk.

**eMMC/TF write-pressure warning:** Four-camera bag/MP4 recording is itself a sustained high-volume write workload. Keep it as the only high-throughput disk-writing task where possible, choosing either bag or MP4. Avoid concurrent recording, storage stress tools, large file copies/downloads, archive extraction, or dataset extraction/conversion, especially writes to the same target medium. Copy, extract, and convert data after recording has stopped normally and finalization has completed.

Reducing concurrent writes lowers bandwidth contention and write-stall risk, but does not guarantee that a single recording cannot build a backlog. Actual JPEG size, bit rate, sustained media throughput, free space, and filesystem state still affect the result. After changing eMMC/TF storage or recording parameters, check final status and actual payloads. Existing whole-group drops, partial output, and explicit-stop semantics remain; this advice is not a zero-loss guarantee.

### 3.3 Environment and External Tools

Prefer the runtime package's top-level launcher; it sets `LD_LIBRARY_PATH` and `PATH`:

```bash
DEMO_DIR=/root/demo  # change to the actual full runtime package directory
cd ${DEMO_DIR}
. ./env.sh
```

ROS1 bag saving does not depend on a ROS installation.

MP4 saving requires an executable `ffmpeg` on the device PATH and the package's matching `bin/ffprobe`. The latter meets device-recording needs only; it is not a full offline `ffprobe`:

```bash
command -v ffmpeg
command -v ffprobe
ffmpeg -version | sed -n '1p'
```

If any check fails, do not start MP4 recording.

The device also needs Python `3.10` or newer and matching C++/SDK runtime libraries. Use a delivered system compatible with the application; application packages do not replace these system dependencies. Available tools or passing manifests do not guarantee complete operation of every saving path; see [Current Image Contents](../ops/system-flashing.md).

## 4. Parameters and YAML Precedence

`sensor_demo` first reads:

```text
${DEMO_DIR:-current directory}/config/sensor_config.yaml
```

then parses the CLI; the CLI only overrides explicitly provided fields. The default configuration is `save_data.save: false`, so nothing is saved automatically.

Save configuration structure:

```yaml
save_data:
  save: false
  format: mp4
  save_path: /root/demo/save_mp4/
  skip: false
```

Constraints:

- `format` can only be `rosbag` or `mp4`;
- `save_path` must be an absolute path;
- `rosbag` uses a `.bag` file path;
- `mp4` uses a session directory path;
- `skip: true` applies only to ROS1 bag;
- CLI `--record-bag` and `--record-mp4-dir` are mutually exclusive;
- MP4 only supports H.264, the full four-channel camera mask `0x0f`, and no frame skip;
- The MP4 final directory name cannot end with the reserved suffix `.partial`.

If the CLI is used to manage save tasks long-term, it is recommended to keep in YAML:

```yaml
save_data:
  save: false
```

This avoids accidental data from forgetting that YAML already enabled saving.

## 5. Advanced: CLI/YAML H.264 MP4 Recording

### 5.1 Foreground Start

```bash
DEMO_DIR=/root/demo  # change to the actual full runtime package directory
cd ${DEMO_DIR}
./sensor_demo \
  --fps 30 \
  --codec h264 \
  --sample-rate-hz 800 \
  --print-rate-hz 0 \
  --record-mp4-dir /root/data/robobaton/run_30fps_mp4
```

Do not add `--record-bag` or `--record-frame-skip` at the same time.

If the configured final directory or its corresponding `.partial` already exists, the program selects a sibling directory with a UTC timestamp. Follow the final log:

```text
SENSOR_MP4_RESULT path=<actual path> configured_path=<configured path>
```

### 5.2 Start with YAML Configuration

Configure the parameters in the YAML file, then run `sensor_demo` directly.

```yaml
camera:
  width: 1280
  height: 1088
  fps: 30
  rotate: 0
rtsp:
  bps: 4000
  codec: h264
  url: /PRR
imu:
  sample_rate_hz: 800

  print_rate_hz: 0
  print_metrics: false
save_data:
  save: true
  format: mp4
  save_path: /root/data/robobaton/run_30fps_mp4
  skip: false
```

### 5.3 Normal Stop and Acceptance

Stop the same way as ROS1 bag: prefer one `Ctrl+C`/`SIGINT` and wait for finalize.

A complete MP4 session must satisfy:

```text
process exit code = 0
SENSOR_MP4_RESULT ...
outcome=published_complete
data_complete=yes
cleanup_complete=yes
success=yes
```

Also check:

- The four channels' selected/admitted/written counts are each equal, and the four written counts are equal and nonzero;
- `encoded_frames_dropped=0`;
- `imu_samples_admitted == imu_samples_written > 0`;
- The final health summary is valid, and acquisition-side `published_samples` equals the application's observed count;
- Final `transport_complete=1`, reported record/ACK counts match, fatal/overflow/invalid/push/evidence/quiesce error counters are zero, and sample sequences are continuous. These diagnostics do not prove that every physical sample was saved;
- A matching `publication_receipt.json` exists in the session;
- No `.publication_incomplete` marker exists in the session directory.

Typical complete directory:

```text
run_30fps_mp4/
├── camera0.mp4 ... camera3.mp4
├── camera0_timestamps.csv ... camera3_timestamps.csv
├── imu.csv
├── exposure.jsonl
├── camera_params.yaml
├── session_status.json
└── publication_receipt.json
```

MP4 uses nominal playback timing; `cameraN_timestamps.csv` joins encoded `frame_index` to microsecond-quantized realtime group time, not original per-camera nanosecond stamps. Match input observations in `exposure.jsonl` by camera/group time; do not use source frame_id directly as file index.

`exposure.jsonl` always saves input observations including status=0 and may outnumber saved encoded frames. FSYNC diagnostics are columns in `imu.csv`, without a separate sidecar. Unavailable exposure alone does not stop default-mode images or make output partial; check status and input/encoded joins separately if every frame needs an estimate.

Exit code 2, `published_partial`, a `.partial` directory, a marker, or a receipt mismatch is not a complete session.

## 6. Convert MP4 to Timestamp-Named JPEG

Offline conversion should run on a Host with a full `ffmpeg` and `ffprobe`. The ffprobe helper in the runtime package cannot replace the offline tools.

```bash
NON_ROS_ROOT="$HOME/RoboBaton_4p_demo"  # change to the actual repository directory
cd ${NON_ROS_ROOT}
command -v ffmpeg
command -v ffprobe

python3 scripts/mp4_extract.py \
  /root/data/robobaton/run_30fps_mp4 \
  /root/data/robobaton/run_30fps_mp4_dataset
```

Recovery data can also be converted:

```bash
python3 scripts/mp4_extract.py \
  /root/data/robobaton/run_30fps_mp4.partial \
  /root/data/robobaton/run_30fps_mp4_recovery_dataset
```

But `conversion_summary.json` keeps the source outcome, with `source_data_complete=false`; successful conversion does not equal complete source data.

The default requires all four channels `0,1,2,3`. Do not use `--expected-cameras` to select a subset to disguise an incomplete source as complete; a complete source must exactly match the four-channel MP4s and timestamp inventory in status/receipt.

The output directory must not exist; a same-named directory created by another program during conversion is not overwritten either.

## 7. Advanced: CLI/YAML ROS1 Bag Recording

### 7.1 Foreground Start

The following is a default `30fps` startup example, not an advance guarantee of complete saving. For `25/40/50/60fps`, replace `--fps` and check completeness in the actual target environment:

```bash
DEMO_DIR=/root/demo  # change to the actual full runtime package directory
cd ${DEMO_DIR}
./sensor_demo \
  --fps 30 \
  --sample-rate-hz 800 \
  --print-rate-hz 0 \
  --record-bag /root/data/robobaton/run_30fps.bag \
  --record-frame-skip 0
```

If the business explicitly allows saving once every other complete synchronized frame-set:

```bash
./sensor_demo \
  --fps 30 \
  --record-bag /root/data/robobaton/run_30fps_skip.bag \
  --record-frame-skip 1 --record-drop-min-interval 2
```

`record-frame-skip=1` saves one group and skips one group using consecutive complete frame-set arrival ordinals, with all four cameras sharing the decision; it does not change RTSP frame rate. Intentional alternate saving must explicitly use `--record-drop-min-interval 2`; the default interval of 10 conflicts with alternate saving and is rejected at startup.

### 7.2 Start with YAML Configuration

Configure the parameters in the YAML file, then start directly.

```yaml
camera:
  width: 1280
  height: 1088
  fps: 30
  rotate: 0
rtsp:
  bps: 4000
  codec: h264
  url: /PRR
imu:
  sample_rate_hz: 800

  print_rate_hz: 0
  print_metrics: false
save_data:
  save: true
  format: rosbag
  save_path: /root/data/robobaton/run_30fps.bag
  skip: false
  drop_min_interval: 10
```

Then run:

```bash
./sensor_demo
```

### 7.3 Normal Stop

In the foreground press `Ctrl+C` once, or send `SIGINT`/`SIGTERM` to the exact PID from a confirmed control terminal:

```bash
SENSOR_DEMO_PID="$(pgrep -xo sensor_demo)"
test -n "$SENSOR_DEMO_PID"
kill -INT "${SENSOR_DEMO_PID}"
```

After sending the signal, wait for the program to finish saving and report its final outcome. Do not send `SIGKILL` immediately, and do not cut power before seeing the final result.

### 7.4 Result Acceptance

Accepting a complete bag requires simultaneously:

```text
process exit code = 0
SENSOR_BAG_RESULT ...
bag_outcome=published_complete
data_complete=yes
cleanup_complete=yes
success=yes
```

And check:

- `image_frames_by_camera=cam0:N,cam1:N,cam2:N,cam3:N` all equal and `N > 0`;
- Retain final `IMU_RUNTIME_HEALTH` after normal exit, including any failure diagnostics. Check status, nonzero `generation`, acquisition/observed/recording-admitted/written counts, and actual message counts;
- Check sequence continuity, invalid payloads, overflow, fatal/push/evidence/quiesce errors, `transport_complete`, and reported record/ACK counts. Health summaries do not replace payload checks. Never directly subtract MONOTONIC and RAW; realtime permits clock corrections and must not be artificially made increasing.
- The final path comes from `SENSOR_BAG_RESULT path=`, not from guessing the configured path.

A nonzero exit, `published_partial`, `.partial.bag`, or quarantine is not formally complete data, but should be kept for diagnostics — do not auto-overwrite or delete it.

### 7.5 Queue and Storage Diagnostics

`SENSOR_BAG_RESULT` fields `frame_queue_*`, `encoded_queue_*`, and `imu_queue_*` report capacity, peaks, time at capacity, and rejections. `encoded_queue_oldest_evicted_*` counts older complete groups dropped to accept new groups. The default `--record-drop-min-interval 10` (YAML: `save_data.drop_min_interval`) requires at least 10 arrival ordinals between any two recording drops. If backlog makes that interval impossible, recording stops, finishes saving accepted data, outputs `*.partial.bag`, records a reason, and exits nonzero rather than relaxing the interval. This does not cover acquisition-source, hardware, or IMU losses or guarantee sustained target frame rate under load. Any drop or rejection precludes complete-data acceptance.

`source_group_order` in each `/cameraN/frame_metadata` is the zero-based recording frame-set arrival ordinal used to compare retained groups across cameras and calculate drop spacing. Source `group_id` remains unchanged; its gaps must not inflate the interval. `/robobaton/session_config` records `drop_policy_min_group_interval`; `/robobaton/session_status` records `drop_policy_stopped`, `drop_policy_stop_group_order`, `drop_policy_dropped_groups`, `drop_policy_min_observed_interval` (0 for fewer than two drops), and `error`. On a policy stop, the terminal ordinal is the exclusive upper bound of recorded coverage, not a legal drop.

Drops must apply the same decision to the complete four-camera group and report `data_complete=false`. Legal spacing proves policy compliance only; an early stop, partial bag, or readable playback is not sustained-pressure or all-sensor acceptance.

`chunk_*` and `record_*` latencies include application buffering and writes, not just storage-media latency. `dirty_kb`/`writeback_kb` come from system `/proc/meminfo`. `diskstats_*_delta` sums every `/proc/diskstats` row, potentially counting both disks and their partitions; it is not I/O attributable to this recording or one mount device. Do not derive disk busy percentage from aggregate `io_time`. Diagnose using the actual mounted device, final health summary, and payload readback.


## 8. View and Unpack a ROS1 Bag

The runtime package includes `bin/rosbag_info.py`, requiring usable `/usr/bin/python3` on-device. After saving, view the bag status directly on-device:

```bash
DEMO_DIR=/root/demo  # change to the actual full runtime package directory
cd ${DEMO_DIR}
python3 bin/rosbag_info.py /root/data/robobaton/run_30fps.bag
python3 bin/rosbag_info.py --yaml --freq /root/data/robobaton/run_30fps.bag
```

With `--freq`, `frequency` is the inverse median interval of bag-index **record times**, explicitly identified by `frequency_basis`. Batched writes can make it much higher than the sensor sampling rate; this does not mean the IMU ran too fast or the payload is damaged. `--header-freq` (implies `--freq`) reads `Header.stamp` from `sensor_msgs/Imu`, `CompressedImage`, and `CameraInfo`, reporting its frequency separately as `header_frequency`. All connections of a topic must share the same type and MD5. Other types, mixed schemas, fewer than two messages, or a nonpositive median period have no such value. Intervals are computed after sorting timestamps; this cannot check publication order or prove losslessness or hardware synchronization. Scanning reads the complete bag; original record-time statistics retain their meaning.

```bash
python3 bin/rosbag_info.py --yaml --header-freq /root/data/robobaton/run_30fps.bag
```

Using the host repository script on the Host:

```bash
NON_ROS_ROOT="$HOME/RoboBaton_4p_demo"  # change to the actual repository directory
cd ${NON_ROS_ROOT}
python3 scripts/rosbag_info.py /root/data/robobaton/run_30fps.bag
```

Unpack into IMU CSV, camera parameters, and four-channel JPEG (run on the Host using the public source-repo script):

```bash
python3 scripts/rosbag_extract.py \
  /root/data/robobaton/run_30fps.bag \
  /root/data/robobaton/run_30fps_dataset
```

The output directory must not exist. The current tool supports uncompressed, fully-indexed ROS1 bag v2.0; `.partial.bag` can be used for recovery analysis but cannot be upgraded to complete data.

(persistence-fps-boundary)=

## 9. Frame Rate and Stress Boundaries

Both modes accept `25/30/40/50/60fps`, but frame rate alone cannot guarantee complete saving:

- H.264 MP4 completeness depends on encoding, storage, and final IMU health; high load or source errors can produce `published_partial` even when all four MP4s play.
- ROS1 bag saves JPEG images. CPU, encoder throughput, storage, and RTSP preview load affect losses; no frame-rate threshold guarantees complete saving or only a small loss at higher rates.
- After changing fps, IMU ODR, dimensions, media, or runtime load, separately check sustained four-channel rates, final health, IMU timing/clock metadata, and actual payloads. Exposure coverage and container completeness are separate.

After changing the system or runtime package, recheck the required decoding, DDS, and sustained-saving paths. One working encoding or saving path does not guarantee another.

## 10. Common Issues

### Bag and MP4 Configured Simultaneously

The program rejects this before starting hardware:

```text
--record-bag and --record-mp4-dir are mutually exclusive
```

Retry after choosing one mode.

### ffmpeg/ffprobe Error at MP4 Start

Confirm you started from the complete runtime package's top-level launcher, or run `. ./env.sh` first. The device must have a full `ffmpeg`; the package only provides the ffprobe helper required for recording.

### Output Becomes `.partial` or Exit Code 2

Recording retained recovery data, but completeness checks failed. Keep the logs, session status, receipt/marker, and data; do not rename them to disguise them as complete.

### RTSP Handle Fails to Close Three Times

The program terminates with exit code `1`; that run's data is recovery-only. Keep the complete error and check `cam-service` and camera-application state. Confirm the old acquisition application has exited and the service is healthy before starting another task. Do not stop `cam-service` or repeatedly launch new instances to bypass the error.

### Insufficient Storage Space or Inodes

Stop new save tasks, keep the current partial/quarantine, and expand or clean up confirmed historical data. Do not delete staging, markers, or target paths while the recorder is running.

### No Final Result Line After Exit

Treat that run as failed or not proven complete. Keep the full stdout/stderr, exit code, and process/service state.
