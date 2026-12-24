# Saving Data

(web-recording-workflow)=
## 1. Record and Save from Web (Recommended)

For everyday recording, use the Web workflow: **open the device homepage → select format and storage → start → stop and wait for finalization → check results and path → copy the data**. The preflashed system starts `sensor_demo` automatically at boot; there is no need to log in over SSH or start another instance. See [non-ROS Demo Usage](non-ros-demo.md) for Web access and manual startup.

Recording saves the device's four cameras and the same IMU. It is **not a screen recording and does not automatically download to your computer**. Only one ROS1 bag or H.264 MP4 session can run at a time.

For [offline camera and IMU calibration](calibration-workbench.md), choose ROS1 bag, not MP4. Keep the entire file with each camera's exposure data. No image extraction is needed.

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

Check free space on the target before starting. For TF, use the panel's live capacity, not the {ref}`previous recording details <web-recording-details>`. Free up space when warned; do not rely on automatic stopping. See section 1.7 for thresholds and reserves. Even when TF shows as ready, wait for finalization and [safe ejection](../getting-started/tf-card.md) before removal.

Web does not accept custom paths, and YAML `save_data.save_path` does not change its fixed paths. CLI/YAML save-path semantics and the default `/root/demo/save_mp4/` are unchanged; use the advanced CLI/YAML startup instructions below for custom paths.

### 1.3 Start and Observe Recording

1. Leave Advanced options at their defaults for ordinary recording. Click **Start Recording** once and wait for device confirmation.
2. Confirm the device reports recording, then observe **Duration (device clock)** and **Written**. Command acceptance, advancing duration, or increasing bytes does not establish final data completeness.
3. Expand the details for actual session, format/storage, output path, and drop counts. Avoid storage stress, large copies/downloads, archive extraction, or data conversion during recording; keep this as the only high-throughput disk-writing task where possible.

Written size uses decimal MB, switches to GB at `1 GB`, and keeps two decimal places (`1 MB = 1,000,000 B`, `1 GB = 1,000,000,000 B`). This is display conversion only; device byte counters are unchanged.

Controls are disabled when status is missing/stale, a command is pending or uncertain, or the device cannot start. Use **Query Status** to inspect actual state. A timeout does not mean the command was not executed; do not blindly resend. Recording/storage faults report failed/partial results; source faults can still stop acquisition.

### 1.4 Stop, Wait for Finalization, and Check Results

1. For a session started from Web, click **Stop Recording** once. For CLI/YAML startup MP4, shut down the application normally; see {ref}`Startup MP4 <startup-mp4-web-stop>`. Wait for saving and MP4 finalization to complete. **Do not cut power, remove TF, or delete output files during finalization.**
2. Wait for the stopping/finalization message to finish, then expand **Recording details and guidance**.
3. Check that **Final outcome** is `published_complete` and **Completeness / cleanup** shows **Data complete: Yes · Cleanup complete: Yes** (`data_complete=true`, `cleanup_complete=true` in the API). Then check the recorded files as described below.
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
| Health scope | `callback_window` refers to a Web-created MP4 session and covers data within its recording window | For MP4 started with the application, check the sidecar's `imu_health_scope` and final outcome instead of inferring application-wide capture health from this field |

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
RECORDINGS="$HOME/recordings"
mkdir -p "$RECORDINGS"

# ROS bag: copy one file
REMOTE_PATH='/root/demo/save_data/session-123.bag'
scp "root@${DEVICE_IP}:${REMOTE_PATH}" "$RECORDINGS/"

# MP4: copy the entire session directory (choose the matching format)
REMOTE_PATH='/root/demo/save_data/session-123'
scp -r "root@${DEVICE_IP}:${REMOTE_PATH}" "$RECORDINGS/"
```

For TF, use the actual `/mnt/sdcard/recordings/...` path from the details. Clean up only identified historical sessions after copying and checking the data. Never delete staging, markers, or output paths during recording. See section 6 for offline MP4-to-JPEG conversion and section 8 for bag inspection/extraction.

### 1.7 Advanced Options and Completeness Boundaries

**Frame skipping and drop spacing**: Advanced options is initially collapsed; ordinary recording does not require changes. For bag, frame skip defaults to `0` (save every group) and minimum drop interval to `10`. Explicit frame skip `1` (alternate groups) requires interval `2`. MP4 does not support frame skipping. The interval constrains drop policy, not sustained losslessness. Invalid hidden values automatically open the section for validation feedback.

**Capacity warnings and automatic stopping**: the TF panel warns below `256 MiB` free, and recording cannot start below `64 MiB` on the target. Web bag recording reserves `64 MiB`. Live fragmented MP4 additionally reserves space for queued video and the frame being written, without reserving the already-saved video size again. When space falls below the reserve, the device attempts to stop and finalize early. This guarantees neither successful writes nor complete data; check the final outcome.

Expanding or collapsing advanced options/details does not stop recording, reset current options or gyro bias, or interrupt video, telemetry, or attitude preview. Saved data uses native IMU; Web preview decimation, filtering, and attitude calibration do not change saved values.

Sections 2–5 and 7 below are **advanced deployment checks, custom parameters/paths, and CLI/YAML startup recording**, not prerequisites for everyday Web recording. They apply to complete packages whose `sensor_demo --help` includes both `--record-bag <absolute-path>` and `--record-mp4-dir <absolute-directory>`. Do not start a duplicate `sensor_demo` while the boot-started instance is active. Before manual operation, stop this package's instance normally using {ref}`Stop, Restart, and Boot Autostart <non-ros-autostart>`, keeping `cam-service` running.

(startup-mp4-web-stop)=
```{warning} Startup MP4 Requires Normal Application Shutdown
For MP4 started with CLI `--record-mp4-dir` or YAML `save_data.save: true`, check final IMU status after normal application shutdown. Even if the page shows a Stop Recording button, finalize the session by shutting down the application normally, not by stopping it early from the page.

Create MP4 from Web when you need independent start and stop. For startup MP4 with a custom path, {ref}`stop the application normally <non-ros-autostart>`, then check `imu_health_scope=producer_session` in the sidecar, the final outcome, and actual payloads. Normal shutdown alone does not guarantee completeness; do not treat failed or partial results as complete.
```

Web-created dynamic MP4 uses `imu_health_scope=callback_window`, covering only that recording window, not losslessness outside it or throughout the application's lifetime. For startup MP4, check the final result with `imu_health_scope=producer_session` after application exit. Starting and stopping may take time; rely on device-confirmed state and the final outcome. Supported frame rates are a parameter range, not a zero-loss guarantee; see section 9 for load boundaries.

If storage backs up and the drop policy cannot be met, bag recording stops and retains partial data. After normal shutdown, still wait for saving to finish. Stopping a Web-created session does not shut down sensor capture.

| Mode | Entry | Main output | Complete-save criterion |
|---|---|---|---|
| H.264 MP4 | `--record-mp4-dir` | One session directory | `SENSOR_MP4_RESULT ... outcome=published_complete data_complete=yes cleanup_complete=yes ... success=yes` |
| ROS1 bag | `--record-bag` | One `.bag` file | `SENSOR_BAG_RESULT ... bag_outcome=published_complete data_complete=yes cleanup_complete=yes ... success=yes` |

For startup command-line recording, also check process exit code 0 and an explicitly complete corresponding `SENSOR_*_RESULT`. Dynamic Web sessions use the session final result described above. Partial, `data_complete=no`, or relevant errors are recovery/diagnostic data only.

`complete` means this recording's output was published, not that every physical sample or exposure observation was saved. `allow-counted` counts and skips invalid six-axis payloads; `strict` fails on them. Check session, drop, and write errors, and use MP4 `imu_health_scope` to distinguish a recording window from the full application session. Startup sessions also require comparison of final health with saved counts, sequence continuity, and error counters as described below. `transport_complete` covers only its reported data scope; it does not prove that every physical sample was saved.

**Timestamp meaning**: images and metadata default to trigger-time estimates converted to system realtime. The bag `/imu/data` Header and MP4 `imu.csv` field `sample_realtime_ns` are converted from native IMU MONOTONIC time; see [Data Contracts](../development/data-contracts.md#imu) for original clocks and conversion records. Image CSV uses group time quantized to microseconds, and exposure sidecars retain per-camera input times. Bag record time reads realtime independently; MP4 playback time is relative. Synchronize system time before recording; a common Unix epoch does not establish physical synchronization.

Bag and ROS2 use `robobaton_imu_timing_v3`. Bag `/robobaton/session_config` should report `official` for camera timing and `host` for IMU timing. FSYNC diagnostics appear in the timing topic or IMU CSV, not a separate file; see [Data Contracts](../development/data-contracts.md#imu).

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

Before starting, reserve enough capacity for the entire recording and finalization, including temporary files and partial data retained after faults; do not estimate from final video size alone.

For TF storage, follow [TF Card Usage](../getting-started/tf-card.md) to identify the SD device, partition, and exact mount backing first. Do not create the save directory or start recording when unmounted, to avoid writing into tmpfs or the system disk.

**Avoid concurrent large writes**: four-camera bag/MP4 recording continuously writes substantial data. Select only one recording format and, where possible, keep it as the only high-throughput writing task. In particular, avoid parallel recording, large copies/downloads, archive extraction, data conversion, or storage stress on the same medium. Copy, extract, or convert after normal stop and finalization.

Reducing parallel writes lowers contention and stall risk, but JPEG size, bit rate, sustained media throughput, free space, and filesystem state can still cause backlogs. After changing media or parameters, check the final outcome and actual saved data. Bag still uses whole-group drops; if minimum drop spacing cannot be maintained, it stops with partial output rather than relaxing the rule. See section 7.5.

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

The device needs a usable `python3` and matching `libstdc++`. The matched delivered system provides these runtime dependencies; application packages do not replace or upgrade the system. See [Image Contents](../ops/system-flashing.md).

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

Set the following parameters in `config/sensor_config.yaml`, then run `./sensor_demo`. Stop any existing instance normally first.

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

(53-normal-stop-and-acceptance)=
### 5.3 Stop Normally and Check Files

Stop the same way as ROS1 bag: prefer one `Ctrl+C`/`SIGINT` and wait for saving to finish.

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

(offline-recording-tools)=
## 6. Computer Setup and MP4 Extraction

### 6.1 Shared Setup: Host, Scripts, and Directories

This section and section 8 process the data copied in section 1.6 in a **terminal on your computer**, not on a device that is recording. Commands use Linux / WSL Bash; publishing the MP4 script's output requires host libc and filesystem support for `renameat2(RENAME_NOREPLACE)`. Obtain the [non-ROS Demo source](../development/open-source-build.md) matching the device runtime package and keep the complete `scripts/` directory: `rosbag_extract.py` imports its sibling `rosbag_info.py`.

| Operation | Host dependencies |
|---|---|
| Inspect/extract bags and export JSON metadata below | Python 3 standard library; no ROS installation, `rosbag` Python package, or PyYAML required |
| Convert MP4 to JPEG | Python 3 plus full `ffmpeg` and `ffprobe` on PATH, including H.264 decoding and JPEG encoding |

On Ubuntu / Debian, install the required host tools with:

```bash
sudo apt-get update
sudo apt-get install -y python3 ffmpeg
```

Set directories in the same terminal. `NON_ROS_ROOT` is the source repository on your computer; `RECORDINGS` is your computer's copied-data directory. Neither is the device's `/root/demo`:

```bash
NON_ROS_ROOT="$HOME/RoboBaton_4p_demo"  # change to your source repository directory
RECORDINGS="$HOME/recordings"          # change to your actual copy destination
cd "$NON_ROS_ROOT"
python3 --version
```

Replace every `session-123` below with the actual copied filename/directory name. Keep original data unchanged and extract into a different output directory that **does not yet exist**. Do not pre-create the dataset directory or overwrite a previous result. Check free space on the computer's destination drive first, allowing for originals, four-channel JPEGs, and conversion staging; JPEG output may be much larger than MP4.

### 6.2 Convert All Four MP4 Channels

```bash
SESSION="$RECORDINGS/session-123"
DATASET="$RECORDINGS/session-123_mp4_dataset"
command -v ffmpeg
command -v ffprobe
ffmpeg -version | sed -n '1p'
ffprobe -version | sed -n '1p'

python3 scripts/mp4_extract.py "$SESSION" "$DATASET"
python3 -m json.tool "$DATASET/conversion_summary.json"

# The converter does not copy exposure; preserve the original input observations separately
cp -n "$SESSION/exposure.jsonl" "$DATASET/exposure.jsonl"
```

Do not source the device runtime package's `env.sh` for offline processing; its `ffprobe` helper cannot replace the full tool required here. Each `ffmpeg` / `ffprobe` invocation has a default timeout of `1800` seconds. If necessary, append `--tool-timeout-seconds <seconds>` to the extraction command.

Successful output has the following structure; original MP4 files are not copied into the dataset:

```text
session-123_mp4_dataset/
├── camera0/ ... camera3/              # <timestamp_ns>.jpg in each directory
├── camera0_timestamps.csv ... camera3_timestamps.csv
├── imu.csv
├── camera_params.yaml
├── session_status.json
├── publication_receipt.json          # copied when a matching source receipt exists
├── conversion_summary.json
└── exposure.jsonl                    # copied separately by cp above
```

- JPEGs are decoded from H.264 and re-encoded, not the original JPEG payloads found in a bag. Filenames use the exact integer `timestamp_ns` in that camera's timestamp CSV: microsecond-quantized realtime group time, not original per-camera nanosecond timestamps.
- `cameraN_timestamps.csv` is copied unchanged, with columns `frame_index,timestamp_ns,key_frame,encoded_bytes` and contiguous `frame_index` values starting at `0`. The tool checks correspondence between the index, MP4 timestamp tags, and decoded frame counts; do not estimate counts as video duration multiplied by fps.
- `imu.csv` is copied unchanged, retaining `sample_realtime_ns`, native clocks, session/sample sequences, six-axis measurements, temperature, clock-bridge observations, and FSYNC diagnostics. It is neither resampled nor converted to the bag extractor's reduced CSV format.
- Join exposure to each camera's CSV using `camera_id` and `group_timestamp_ns // 1000 * 1000`; input exposure observations may outnumber encoded frames. Check `exposure.status` before using `duration_ns`: `status=0` does not mean zero exposure, and `status=1` does not certify exposure applied to that frame.

In the same terminal, use the integer CSV timestamps to locate the first image of each camera. Do not round-trip filenames through floating-point seconds. This checks four first frames, not the entire recording.

```bash
python3 - "$DATASET" <<'PY'
import csv
import sys
from pathlib import Path

root = Path(sys.argv[1])
for camera in range(4):
    with (root / f"camera{camera}_timestamps.csv").open(newline="") as f:
        row = next(csv.DictReader(f))
    timestamp = int(row["timestamp_ns"])
    image = root / f"camera{camera}" / f"{timestamp}.jpg"
    if not image.is_file():
        raise FileNotFoundError(image)
    print(camera, row["frame_index"], timestamp, image)
PY
```

### 6.3 Check Conversion Results and Recovery Limits

Compare `images_by_camera`, `total_images`, `video_streams` / `decoded_frames`, and per-camera first/last timestamps in `conversion_summary.json` with CSV data-row counts and the source recording result. All four channels `0,1,2,3` are extracted by default. Complete data also requires equal nonzero four-channel image counts and the recording criteria in sections 1.4 / 5.3. `source_outcome=published_complete`, `source_data_complete=true`, `source_inventory_complete=true`, and `source_publication_incomplete_marker=false` are the converter's checks of source publication state, not substitutes for IMU health, sequence, or payload checks.

You can also attempt conversion of finalized recovery directories with the required sidecars, video, and indexes, using a different output directory:

```bash
python3 scripts/mp4_extract.py \
  "$RECORDINGS/session-123.partial" \
  "$RECORDINGS/session-123_recovery_dataset"
```

A `.partial` source or one with a `.publication_incomplete` marker remains recovery-only, with `source_data_complete=false` in the summary, even if its status previously claimed complete. Missing files, invalid indexes, video/index mismatches, or conflicting receipts cause errors; the tool does not reconstruct missing data. A complete source requires an exact four-channel MP4/CSV inventory matching status/receipt. Do not use `--expected-cameras` to select a subset of a complete session: it may be rejected, and cannot turn partial data into complete data. Successful conversion is not proof of recording completeness; retain the original session and error information.

## 7. Advanced: CLI/YAML ROS1 Bag Recording

### 7.1 Foreground Start

This example uses the default `30fps`. Replace `--fps` for `25/40/50/60fps`; check the completeness of each recording regardless of the selected rate:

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

If saving one four-camera group and skipping the next is acceptable, use:

```bash
./sensor_demo \
  --fps 30 \
  --record-bag /root/data/robobaton/run_30fps_skip.bag \
  --record-frame-skip 1 --record-drop-min-interval 2
```

`record-frame-skip=1` saves one group and skips one group using consecutive complete frame-set arrival ordinals, with all four cameras sharing the decision; it does not change RTSP frame rate. Intentional alternate saving must explicitly use `--record-drop-min-interval 2`; the default interval of 10 conflicts with alternate saving and is rejected at startup.

### 7.2 Start with YAML Configuration

Set the following parameters in `config/sensor_config.yaml`, then use the startup command below. Stop any existing instance normally first.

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

(74-result-acceptance)=
### 7.4 Check Bag Files and Completeness

A complete bag must satisfy all of the following:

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

**What happens during a backlog**: bag drops complete four-camera groups, not individual camera frames. The default `--record-drop-min-interval 10` (YAML: `save_data.drop_min_interval`) requires at least 10 arrival ordinals between any two recording drops. If a backlog makes this impossible, recording stops, finishes saving accepted data, outputs `*.partial.bag`, records the reason, and exits nonzero. It does not relax the interval to continue dropping. Any drop or rejection means the recording is not complete. This rule does not cover acquisition-source, hardware, or IMU losses or guarantee sustained target frame rate under load.

**Inspecting backlog**: `SENSOR_BAG_RESULT` fields `frame_queue_*`, `encoded_queue_*`, and `imu_queue_*` report capacity, peaks, time at capacity, and rejections. `encoded_queue_oldest_evicted_*` counts older complete groups dropped to accept new groups.

`source_group_order` in each `/cameraN/frame_metadata` is the zero-based recording frame-set arrival ordinal used to compare retained groups across cameras and calculate drop spacing. Source `group_id` remains unchanged; its gaps must not inflate the interval. `/robobaton/session_config` records `drop_policy_min_group_interval`; `/robobaton/session_status` records `drop_policy_stopped`, `drop_policy_stop_group_order`, `drop_policy_dropped_groups`, `drop_policy_min_observed_interval` (0 for fewer than two drops), and `error`. On a policy stop, the terminal ordinal is the exclusive upper bound of recorded coverage, not a legal drop.

Drops apply to complete four-camera groups and set `data_complete=false`. Readable files or successful playback do not make a partial recording complete.

`chunk_*` and `record_*` latencies include application buffering and writes, not just storage-media latency. `dirty_kb`/`writeback_kb` come from system `/proc/meminfo`. `diskstats_*_delta` sums every `/proc/diskstats` row, potentially counting both disks and their partitions; it is not I/O attributable to this recording or one mount device. Do not derive disk busy percentage from aggregate `io_time`. Diagnose using the actual mounted device, final health summary, and payload readback.


## 8. View and Unpack a ROS1 Bag

### 8.1 Inspect the Bag and Message Counts First

Complete the {ref}`computer setup <offline-recording-tools>`, then run these commands in the same terminal at the source repository root:

```bash
BAG="$RECORDINGS/session-123.bag"
DATASET="$RECORDINGS/session-123_bag_dataset"
python3 scripts/rosbag_info.py "$BAG"
python3 scripts/rosbag_info.py --yaml --header-freq "$BAG"
```

Plain output reports the path, bag version, recording start/end times, duration, size, total messages, types, and per-topic counts; YAML is convenient for further processing. Check the following topics instead of relying on file size:

| Topic | Contents and checks |
|---|---|
| `/camera0/image/compressed` … `/camera3/image/compressed` | Four-channel JPEG; require equal nonzero counts and compare each camera with the recording result |
| `/cameraN/camera_info` | Camera information; require all four cameras, but do not treat its message count as frame count |
| `/cameraN/frame_metadata` | Per-frame source sequence, grouping, and exposure observations; compare with that camera's images |
| `/imu/data` | Native six-axis `sensor_msgs/Imu`; require nonzero count and compare recording-admitted/written counts |
| `/robobaton/imu/timing` | Per-sample native clocks, realtime conversion, and sequence/FSYNC diagnostics |
| `/robobaton/session_config`, `/robobaton/session_status` | Session configuration and recording end state; retain for completeness assessment |

`--header-freq` implies `--freq` and reads the entire bag. YAML `frequency` is the inverse median interval of bag-index **record times**, identified by `frequency_basis`; batched writes can make it much higher than sampling rate without implying an over-speed or damaged IMU. `header_frequency` separately uses `Header.stamp` from `sensor_msgs/Imu`, `CompressedImage`, and `CameraInfo`; all connections for a topic must share the same type and MD5. Other types, mixed schemas, fewer than two messages, or a nonpositive median period have no such value. Frequencies are calculated after sorting timestamps: they cannot check original publication order or prove losslessness or physical synchronization. Recording start/end times are not sampling boundaries either.

For inspection **on the device** only, the runtime package includes a pure-Python tool. After saving has finished, use it without copying source to the device:

```bash
DEMO_DIR=/root/demo  # change to the actual full runtime package directory
cd "$DEMO_DIR"
python3 bin/rosbag_info.py /root/demo/save_data/session-123.bag
```

Replace the bag path with the actual final path; do not mix this device terminal with the computer terminal. The tool requires usable `/usr/bin/python3`, not ROS.

### 8.2 Extract Four-Camera JPEGs, IMU, and Camera Information

Back at the **source repository root on your computer**, reuse `BAG` and `DATASET` from 8.1:

```bash
python3 scripts/rosbag_extract.py "$BAG" "$DATASET"
python3 -m json.tool "$DATASET/conversion_summary.json"
head -n 3 "$DATASET/imu.csv"
```

```text
session-123_bag_dataset/
├── camera0/ ... camera3/       # <Header.stamp as integer nanoseconds>.jpg
├── imu.csv
├── camera_params.yaml
└── conversion_summary.json
```

- Existing compressed JPEG payloads are written directly without re-encoding. Filenames use message `Header.stamp`, not bag record time. A repeated timestamp within one camera gets a `_<sequence>` suffix; repeated timestamp and sequence cause failure rather than overwriting images. Check sequence and original order against the bag/metadata; filename sorting alone cannot establish continuity.
- `imu.csv` starts with `timestamp_ns,sequence,frame_id` from the `/imu/data` Header, followed by orientation, angular velocity, linear acceleration, and their covariances. Angular velocity is in `rad/s`, acceleration in `m/s²`. Orientation is unavailable: these columns are not an estimated attitude. The CSV **does not contain** extended timing, temperature, or FSYNC columns; export `/robobaton/imu/timing` separately for timing diagnostics. This is not the same format as native MP4 `imu.csv`.
- `camera_params.yaml` comes from each `CameraInfo`, retaining the supplied dimensions and matrices. Its presence does not establish valid calibration or estimate intrinsics/extrinsics automatically.
- `image_messages_by_camera` and `imu_messages` in `conversion_summary.json` should equal their corresponding topic counts from info; four-channel image counts should also be equal and nonzero. Check `duplicate_image_timestamps`. `ignored_messages` includes unextracted metadata/timing/session messages, not evidence that they were lost or damaged.

By default the extractor requires images and CameraInfo for all four cameras, but **does not prove source recording completeness, require nonzero IMU count, or check final session state automatically**. It produces no image timestamp CSV, exposure, or timing sidecar. Continue below if you need that metadata, and retain the original bag.

### 8.3 Export Timestamp, Exposure, and Session JSON Metadata

Run this directly in the same computer terminal. It reuses the official script's bag reader without requiring ROS, writing JSON from `std_msgs/String` messages to a new `metadata/` directory. Each row retains independent bag `record_time_ns` outside `data`; `data` preserves the original message fields and integer precision:

```bash
python3 - "$BAG" "$DATASET/metadata" <<'PY'
import json
import struct
import sys
from contextlib import ExitStack
from pathlib import Path

sys.path.insert(0, str(Path("scripts").resolve()))
from rosbag_info import iter_bag_messages

bag, destination = sys.argv[1:]
output = Path(destination)
output.mkdir()  # Stop if it exists; do not overwrite
names = {
    f"/camera{camera}/frame_metadata": f"camera{camera}_frame_metadata.jsonl"
    for camera in range(4)
}
names.update({
    "/robobaton/imu/timing": "imu_timing.jsonl",
    "/robobaton/session_config": "session_config.jsonl",
    "/robobaton/session_status": "session_status.jsonl",
})
with ExitStack() as stack:
    streams = {
        topic: stack.enter_context((output / name).open("x", encoding="utf-8"))
        for topic, name in names.items()
    }
    for message in iter_bag_messages(bag):
        if message.connection.topic not in streams:
            continue
        payload = message.payload
        if message.connection.datatype != "std_msgs/String" or len(payload) < 4:
            raise ValueError("expected a serialized std_msgs/String")
        length, = struct.unpack_from("<I", payload)
        if length != len(payload) - 4:
            raise ValueError("invalid std_msgs/String length")
        row = {
            "record_time_ns": message.timestamp_ns,
            "data": json.loads(payload[4:].decode("utf-8")),
        }
        streams[message.connection.topic].write(json.dumps(row, ensure_ascii=False) + "\n")
print(output)
PY

head -n 1 "$DATASET/metadata/camera0_frame_metadata.jsonl"
head -n 1 "$DATASET/metadata/imu_timing.jsonl"
cat "$DATASET/metadata/session_status.jsonl"
```

Output contains four `cameraN_frame_metadata.jsonl` files plus `imu_timing.jsonl`, `session_config.jsonl`, and `session_status.jsonl`. An empty file means no messages were exported for that topic, not that metadata is complete. A failed command may leave partial exports; do not treat them as successful, and choose a new metadata directory when retrying.

In bag metadata, `data.camera_id` identifies the camera, `data.camera_timestamp_ns` matches the image Header timestamp/filename, and `data.sequence` matches the image Header sequence and filename suffix used for repeated timestamps. Use `data.source_group_order` to compare retained groups and drop spacing across cameras, not source `frame_id` as a file index; do not substitute outer `record_time_ns` for acquisition time. Check `data.exposure.status` before interpreting exposure. IMU timing `data.generation/data.sample_sequence` distinguishes sessions and order; compare `data.sample_realtime_ns` with the `/imu/data` Header (`timestamp_ns` in the extracted IMU CSV). Retain native MONOTONIC, independent RAW, and bridge observations, without subtracting across clock domains. See [Data Contracts](../development/data-contracts.md) for fields and association limits.

### 8.4 Completeness and Recovery Limits

These tools support only **uncompressed ROS1 bag v2.0 with a finalized index**. Unindexed or truncated files cannot be extracted directly. A finalized, readable `.partial.bag` can be analyzed for recovery using a new dataset directory, but readability, successful extraction, or equal four-channel counts cannot upgrade it to complete data. The extraction summary makes no source-completeness claim. Combine the final result, session status, IMU health, and actual message/sequence checks in sections 1.4 / 7.4. Do not merely rename a suffix or remove missing channels/error information to make checks pass.

(persistence-fps-boundary)=

(9-frame-rate-and-stress-boundaries)=
## 9. Frame Rate, Load, and Recording Completeness

Both modes accept `25/30/40/50/60fps`. When choosing a rate, also consider encoding, preview, and storage load; accepting a parameter does not guarantee complete recording under every workload:

- H.264 MP4 completeness depends on encoding, storage, and final IMU health; high load or source errors can produce `published_partial` even when all four MP4s play.
- ROS1 bag saves JPEG images. CPU, encoder throughput, storage, and RTSP preview load affect losses; no frame-rate threshold guarantees complete saving or only a small loss at higher rates.
- After changing fps, IMU ODR, dimensions, media, or runtime load, separately check sustained four-channel rates, final health, IMU timing/clock metadata, and actual payloads. Exposure coverage and container completeness are separate.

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

Recovery data was retained, but completeness checks failed. Keep the logs, session status, receipt/marker, and data; renaming does not restore completeness.

### RTSP Handle Fails to Close Three Times

The program terminates with exit code `1`; that run's data is recovery-only. Keep the complete error and check `cam-service` and camera-application state. Confirm the old acquisition application has exited and the service is healthy before starting another task. Do not stop `cam-service` or repeatedly launch new instances to bypass the error.

### Insufficient Storage Space or Inodes

Stop new save tasks, keep the current partial/quarantine, and expand or clean up confirmed historical data. Do not delete staging, markers, or target paths while the recorder is running.

### No Final Result Line After Exit

Treat that run as failed or not proven complete. Keep the full stdout/stderr, exit code, and process/service state.
