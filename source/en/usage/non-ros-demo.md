# non-ROS Demo Usage

[`RoboBaton_4p_demo`](https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main) is the public V2 non-ROS source repository. Its combined `sensor_demo` entry provides four-camera SC132 browser preview, ICM-42670-P six-axis data/temperature, attitude preview, and ROS1 bag / H.264 MP4 recording. Standalone camera RTSP, four-channel mosaic RTSP, IMU, UART, and SocketCAN CAN examples are also included.

Sustained frame rates depend on encoding, network, and storage load. Follow [Saving Data](save-data-guide.md) to check the result and files after recording.

## 1. Directory and Runtime Package

Common entries:

```text
<non-ros-demo-root>/
├── demo/                    # runtime package that can be deployed directly to X5 /root/demo
│   ├── cam_demo
│   ├── sensor_demo
│   ├── mosaic_rtsp_demo
│   ├── imu_reader_demo
│   ├── serial_port_demo
│   ├── can_demo
│   ├── start_sensor_demo.sh     # sensor_demo start, stop, restart, and boot-autostart management
│   ├── env.sh
│   ├── config/sensor_config.yaml
│   ├── bin/
│   └── lib/
├── config/sensor_config.yaml
├── include/
├── lib/
├── scripts/
└── src/
```

Deploy the full contents of `demo/`. The top-level `cam_demo`, `sensor_demo`, `mosaic_rtsp_demo`, `imu_reader_demo`, `serial_port_demo`, and `can_demo` are launcher scripts that set the required `LD_LIBRARY_PATH`; the real ELFs are under `bin/`.

Browser functionality starts with `sensor_demo`; it is not a standalone Demo. Deploy the complete matched runtime package, not an individual webpage, executable, or library.

The page provides four-camera video, six-axis telemetry, recording control, and application start/stop. Closing it does not stop cameras, native IMU, or device recording, and does not guarantee zero process memory usage. For updates, follow [Deployment](../development/deployment-and-upgrade.md) to verify and replace the complete matched runtime package, then restart the application normally. For custom builds, see [Source Builds](../development/open-source-build.md).

## 2. Run the Combined Entry `sensor_demo`

### Power-On Browser Entry

The release system pre-flashed on the supplied board starts `sensor_demo` automatically at boot. Normal preview and recording require no SSH login or duplicate application launch:

1. Complete power and networking per {ref}`First Power-On <first-boot-web>`, then open `http://192.168.1.12/` in a browser on the same trusted LAN. Use `http://<device-ip>/` if the address has changed.
2. Wait for the device connection and confirm CAM1–CAM4 keep updating and six-axis telemetry is valid before using attitude preview or recording. A connected page does not establish saved-data completeness or hardware synchronization.
3. Use Recording and Saving on the same homepage to record. Stopping recording leaves cameras, IMU, and the page running. Gracefully stop the whole application per {ref}`Stop, Restart, and Boot Autostart <non-ros-autostart>` only when switching applications or changing startup parameters.

```{figure} ../_static/4P_overview_en.png
:alt: RoboBaton 4P non-ROS browser workspace with four cameras, attitude, six-axis telemetry, and recording controls
:width: 100%
:align: center

The non-ROS combined-entry browser workspace (English interface example). Images, values, source parameters, and recording state depend on the current device.
```

The page works offline without Internet, plugins, or camera/microphone permission. Web defaults on and RTSP off; both outputs can be enabled together. Native IMU acquisition is unaffected by browser preview being on or off.

**Mobile preview**: connect a phone or tablet to the same LAN with access to the board, then open the device address above in its browser. No app or SSH login is required. See {ref}`First Power-On <first-boot-web>` for connection steps.

- In landscape on a phone, the four cameras appear in one row or a 2×2 grid depending on the window and video aspect ratios. The full image is shown by default. Tap “Fill” in the header to enlarge the previews and crop the edges around the center. Tap again to restore the full images. Recordings are unaffected.
- Tap any camera to see its full image enlarged and tap again to return to the grid. If autoplay is blocked, tap “Click to play” first.
- In portrait the grid stays 2×2. Scroll down for attitude and six-axis data. Tap “Record” in the header to jump to the recording panel and “Back to grid” to return. Navigation does not start or stop recording. Files are saved on the board, not the phone.
- Networking, WebRTC/H.264 decoding support, and mobile-device performance affect smoothness; smooth four-stream playback is not guaranteed on every phone.

**Choosing a preview network**: for USB, Ethernet, or Wi-Fi, open the board IPv4 address for that connection. After joining the board hotspot, run `ip -4 addr show wlan0` on the board to find its Wi-Fi address. The default limit is eight WebRTC video sessions, with up to two per camera. Preview requires TCP `80` and UDP/TCP `8189`; use only a trusted isolated network.

The top-right language button shows the target language: `EN` on the Chinese page and `CH` on the English page. Chinese is the default, and the browser remembers the choice when local storage is available; switching still works within the current page when storage is blocked. It updates text, dynamic status, and accessibility labels without reloading, interrupting video or telemetry, or resetting recording options, device recording, or accepted gyro bias. Reloading still restores options and clears calibration as described below, but retains a storable language preference. “在线文档 / Online Docs” opens the matching [Chinese documentation](https://4p-docs.readthedocs.io/zh-cn/4pv2.main/) or [English documentation](https://4p-doc-en.readthedocs.io/en/4pv2.main/) in a new tab. Online documentation requires Internet access; the device page and language toggle do not. Session IDs, output paths, API status codes, and raw device errors retain their original values.

### Homepage Features and Operation

All functionality is on **one homepage**, without switching between camera, IMU, diagnostics, and recording pages.

| Homepage area | Features and operation |
| --- | --- |
| Live summary | Camera connection count, source capture state, native/preview rates, and sensor temperature; assess connection and capture states separately. |
| Cameras | CAM1–CAM4 use a 2×2 grid by default. On desktop, the heading shows source resolution, frame rate, and codec. Double-click with a mouse or tap on a phone to expand/restore an image. |
| Inertial Attitude | Coordinate-model illustration, Roll/Pitch/relative Yaw, and automatic stationary bias-estimation status; Calibrate Gyro Bias and Reset Relative Heading affect browser preview only. |
| Raw Six-Axis Telemetry | X/Y/Z acceleration (`m/s²`), angular rate (`rad/s`), and last-second trends; native/preview rates, sample sequence, and temperature below. |
| Recording and Saving | ROS bag or MP4, runtime/eMMC or TF; start/stop/query, device-timed duration, and written size. Expand details for the output path and final outcome. |
| Diagnostics | Expand below the workspace for source state, per-camera browser reception/decoding, fps, and packet loss. Browser fields not reported show `unknown`. |

At **≥1440px** wide (CSS pixels), cameras, attitude, six-axis telemetry, and recording form four equal-height columns. At **1100–1439px**, recording sits below the first three columns; at **768–1099px**, cameras/recording each span a row while attitude/telemetry sit side by side; below **768px**, all cards stack. Only viewports both **≥1440px** wide and **≥680px** high use a compact viewport-filling workspace with panel-internal scrolling; other windows use normal page scrolling.

Full images retain any bars in the source. Only “Fill” in the phone landscape grid crops the preview. Images are never stretched. Focus an image and press Enter/Space to expand/restore; `Esc` only returns to the grid, without stopping recording. If autoplay is blocked, use Click to Play on the image. CAM1–CAM4 correspond to `camera_id` 0–3; APIs, recording filenames, and indices use those IDs. Side-by-side images do not establish display synchronization or FSYNC accuracy.

Switching languages, expanding video, or expanding/collapsing advanced options, details, or diagnostics does not interrupt video, telemetry, or attitude preview, change device recording, or clear accepted bias in the current page. **Refreshing restores browser-local recording defaults and clears attitude bias, but does not stop device recording**; query actual state after reopening. The page does not control camera resolution, frame rate, exposure, or native IMU rate; configure these startup parameters through YAML/CLI and restart the application. Independent FSYNC diagnostics can be configured at startup without camera-frame association.

### Web Recording Control

Use the homepage's always-visible Recording and Saving card to record successive sessions without restarting the application:

1. **Choose format and storage**: ROS bag saves JPEG image messages, camera information, and native IMU. MP4 saves four H.264 videos, timestamp indices, native IMU CSV, and sidecars, not a screen capture. Runtime/eMMC and TF both write on the device, not to the browser download directory.
2. **Adjust advanced options if needed**: ordinary recording can retain defaults. Bag supports frame skipping and minimum drop interval; MP4 does not support frame skipping. See constraints below.
3. **Start and observe**: use Start Recording, wait for device confirmation, and monitor actual recording state, device-timed duration, and written size. The form checks fresh state and device capabilities; starting is disabled for missing/stale state, pending or uncertain commands, or when the device disallows a start.
4. **Stop and verify**: use Stop Recording, wait for draining/finalization, and expand Recording Details and Usage to check the output path, final outcome, and completeness. Accepting a stop request does not mean files are complete; do not power off during finalization.

The written-size counter uses decimal MB and automatically switches to GB at 1 GB, with two decimal places (1 MB = 1,000,000 B; 1 GB = 1,000,000,000 B). This only changes display units; device statistics and raw byte counts in the API remain unchanged.

The “高级选项” (Advanced Options) section is initially closed and contains frame skipping and minimum drop interval (defaults 0 and 10 respectively); expand it when adjustments are needed. A second, initially closed “录制详情与使用说明” (Recording Details and Usage) section contains free space, dropped groups/encoded frames, final outcome, session ID, actual format/storage, device output path, integrity/cleanup, health scope, and use boundaries. **Actual errors, uncertain-command messages, and stopping/drain/remux messages always remain outside the folds** and are visible without expanding them. Invalid hidden advanced values open Advanced Options and display validation feedback. Collapsing does not reset options. Choices remain local to the current page; **refresh resets them to page defaults, without persistence**.

To stop recording, use “停止录制” (Stop Recording) in the always-visible card, then wait for device drain and remux. Only the device's final `published_complete`, `data_complete=true`, and `cleanup_complete=true` establish complete publication for that session; expand Recording Details and Usage to inspect the final outcome and integrity fields. Cameras, IMU, and preview continue after recording stops, allowing another session.

The browser cannot supply arbitrary paths. Runtime / eMMC uses the fixed absolute root `/root/demo/save_data`, not a path derived from the executable location: bag files use `/root/demo/save_data/session-<id>.bag`, and MP4 sessions use `/root/demo/save_data/session-<id>`. TF storage remains `/mnt/sdcard/recordings` on a mounted card. The device allocates session names. MP4 requires four-camera H.264 encoding and does not support frame skipping. Bag retains strict drop spacing; skip 1 requires interval 2. Only one bag or MP4 session may run at a time.

The system mount service must mount TF at `/mnt/sdcard`. Recording to a missing or unmounted card is blocked **without falling back to eMMC**. Check readiness and free capacity in the TF panel; starting requires at least 64 MiB free. Stop, wait for finalization, then follow the [safe removal instructions](../getting-started/tf-card.md). YAML `save_data.save_path` does not override browser fixed paths. Use CLI or YAML startup recording for a custom path.

CLI/YAML `save_data.save_path` and its default `/root/demo/save_mp4/` are unchanged. Existing data stays in its original directory, without automatic moves or deletion. Fixed directories retain the existing symlink security checks; symlinks cannot bypass path constraints.

Closing the page or losing the connection does not stop recording; reopen the page to check its status. Do not blindly retry a command that timed out. Recording uses native IMU data, not browser-decimated or attitude-filtered data. To finalize an MP4 started through CLI/YAML, {ref}`shut down the application normally <startup-mp4-web-stop>`. To start and stop recording independently from the page, create the session there.

**There is no authentication.** LAN users who can reach the device can start disk writes or stop recording; Origin checks are not user authentication. Use only a trusted isolated LAN, never the Internet or an untrusted network. Updates require a matched runtime rebuild and normal application restart, not a standalone webpage or ELF replacement.

### Six-Axis Preview and Runtime Diagnostics

Observe cameras, IMU telemetry, and saving separately. If the page opens without video, check H.264, reachability of TCP `80` and UDP/TCP `8189`, and each camera's playback/connection state. Check device state when connection/telemetry becomes stale. Do not stop `cam-service` or launch duplicate applications to restore the page. For maintenance, inspect package status and logs per {ref}`Stop, Restart, and Boot Autostart <non-ros-autostart>`.

- Axes are device-frame X/Y/Z in `m/s²` and `rad/s`, not attitude angles. Preview is limited to `50Hz` without changing native sampling/saving; deliberate extraction is not source loss. No fresh telemetry for `500ms` marks stale; preview sequence gaps alone cannot establish source loss. Side-by-side playback does not establish display or camera/IMU synchronization; trends are not for spectra/calibration.
- Trends show a fixed **1-second** window without a window selector. Acceleration and angular rate have separate charts; X/Y/Z share the time axis and vertical scale within each chart. Vertical limits automatically follow all three axes in the current window, with labeled numeric ticks and absolute raw values in the title's acceleration `m/s²` / angular-rate `rad/s` units. Horizontal ticks show seconds relative to browser now. There is no averaging or gravity/bias subtraction. Receive gaps over `250ms` break the trace without extrapolation. Only the bounded preview changes, not sampling, saving, attitude, or connections. Compact desktop overflow scrolls inside the telemetry panel.
- Trend charts retain complete tick labels; when space is limited, scroll inside the telemetry panel without cropping video or traces.
- The attitude card uses filtered six-axis inputs at up to `50Hz`, showing Roll/Pitch/relative Yaw and positive device axes. Raw six-axis displays, native sampling, and saved data are unchanged. Unavailable attitude shows an explicit state while six-axis/video can continue. See below for stationary gyro-bias calibration and accuracy limits, and [Data Contracts](../development/data-contracts.md#web-attitude-preview-inputs) for preview input fields.
- Hardware decoding depends on the browser, operating system, drivers, and available decoder resources. `unknown` means the browser did not report the decoder type.
- There is no authentication; any reachable user may view video/IMU. Use only a trusted isolated LAN. HTTP assets, signaling, and telemetry lack transport authenticity, and SRTP does not protect HTTP signaling. Internet/untrusted-network use requires a separate HTTPS/authentication/access-control setup.

### Attitude Preview and Stationary Gyro-Bias Calibration

Attitude preview uses low-pass filtering to reduce high-frequency vibration aliasing. At the default `800→50Hz`, low-frequency delay is about `64ms`, so motion response is not the native sampling response. Raw values and traces are unchanged, stationary checks still reject strong vibration or invalid data, and missing samples are not extrapolated. See [Data Contracts](../development/data-contracts.md#web-attitude-preview-inputs) for fields and time-continuity semantics.

World +Z is up, and attitude initializes from current gravity. Tilt correction is limited when motion acceleration falls outside the gravity range. On first use, after a new source session, or after a page reload, keep the **actual device completely stationary**. The page automatically initializes three-axis gyro bias after about **3 seconds** of continuous stable telemetry, without requiring a button click. Detected motion, strong vibration, sparse data, or timestamp gaps restart the stationary wait; no learning occurs during detected motion.

Once bias is known, automatic updates require a complete approximately 3-second stationary window whose **mean residual angular-rate vector magnitude is ≤0.002 rad/s (about 0.11°/s)**, with the same quality checks. Exponential tracking with a **6-second time constant** follows gradual bias changes; accepting an automatic estimate does not re-zero heading or jump attitude. After temperature changes, stationary dwell allows tracking, or you can manually re-estimate bias.

Excessive noise defers automatic tracking updates rather than freezing heading. Invalid six-axis, attitude-input, or time fields interrupt unfinished automatic estimation and manual calibration while retaining accepted bias within the same session.

Attitude status text indicates waiting/collection progress for automatic stationary estimation and estimated/tracking states. These states describe the checks, not proof of actual stillness or absolute-heading accuracy. Yaw remains relative only; see the accuracy limits below.

The “静置校准零偏” (Calibrate gyro bias while stationary) button remains available for explicit manual re-estimation:

1. Keep the **actual device completely stationary**, without rotating or translating it. A stationary-looking model in the browser is not enough.
2. Click “静置校准零偏” (Calibrate gyro bias while stationary), then keep the device stationary for about **3 seconds**, until the page reports success or rejection.
3. If motion, instability, or sparse data rejects the attempt, keep the device still, wait for stable telemetry, and retry. Strong vibration can also cause rejection. Failure does not replace any previously accepted bias.

Manual re-estimation likewise requires continuous stable stationary data; a rejected attempt preserves known bias. **Attitude compensates for accepted three-axis bias, but does not freeze stationary Yaw or directly zero small angular rates.** Automatic tracking updates bias only after a complete qualifying stationary window.

“Reset relative heading” reinitializes attitude from current gravity without zeroing tilt and retains accepted bias in the same application session. After `500ms` without valid attitude, the model freezes; reconnection, non-increasing timestamps, or gaps over `250ms` realign it. Time discontinuities cancel incomplete candidate windows/manual calibration and reinitialize attitude, but preserve accepted bias within the same source session. A new source session or page reload clears bias, which is automatically re-estimated after another approximately 3-second stationary dwell.

Six-axis data cannot fully distinguish bias from steady slow rotation: automatic tracking may absorb slow residual rotation below the threshold above. Initial estimation and manual calibration likewise require actual stillness; quality checks alone cannot establish it, and neither perfect motion detection nor preservation of arbitrarily slow motion is guaranteed. After calibration, genuine rotation ≥0.005 rad/s (about 0.29°/s) must remain measurable rather than being removed as bias. Without an external heading reference such as a magnetometer, Yaw is unobservable and still drifts. No absolute or drift-free heading is provided. This is not for navigation or a replacement for full sensor calibration. Motion acceleration, vibration, residual bias, and telemetry extraction affect accuracy; this is preview only.

After modifying the dashboard or attitude preview source, rebuild and update the complete runtime package, then restart the application normally; see [Source Builds](../development/open-source-build.md).

After an application update, verify versions and configuration against the runtime inventory.


### Manual Runs and Network Outputs

These are SSH maintenance/parameter-override examples, not prerequisites for power-on browser use. Gracefully stop this package's background instance before a manual launch, keeping `cam-service` running:

```bash
cd /root/demo
./start_sensor_demo.sh stop
./sensor_demo
```

The following are independent startup examples. First exit the previous foreground instance with Ctrl-C, or stop a background instance with the script above:

```bash
./sensor_demo --sample-rate-hz 1600
./sensor_demo --print-rate-hz 50 --print-metrics
./sensor_demo --diagnostics
```

```bash
./sensor_demo --no-web --rtsp    # RTSP only, preserving ports/path
./sensor_demo --web --rtsp       # enable Web and RTSP together
./sensor_demo --no-web --no-rtsp  # no network outputs; saving remains independent
./sensor_demo --web-port 8080    # explicit alternate HTTP port, use IP:8080
```

- Default HTTP uses TCP `80`; WebRTC media uses UDP/TCP `8189`. Allowing HTTP alone does not establish media reachability. Enabled RTSP retains its ports/path. Defaults for `cam_demo`, mosaic demo, and ROS2 do not change.
- `rtsp.bps/codec` apply to both Web and RTSP. Web video supports H.264 only: H.265 shows unsupported without transcoding, while HTTP/IMU may continue. MP4, bag, and tee are independent of network switches. Camera and IMU acquisition remain active with both network outputs off.
- Port conflicts, Web exit, and slow clients degrade only Web without taking over services, using hidden RTSP fallbacks, or relaxing save integrity. Source failures retain the existing failure policy. Network recovery creates a new session and waits for a real keyframe; a frozen picture alone does not establish source failure.

On exit it prints an IMU summary:

```text
SENSOR_IMU_RESULT samples=... invalid=... timestamp_duplicates=... timestamp_regressions=... set_odr_hz=... timestamp_hz=... acquisition_hz=... acquisition_valid=...
```
Camera realtime and saving/ROS2 output times follow wall-clock steps; standalone IMU CLI statistics use native MONOTONIC. Do not mix these contracts. Inspect sequences, final health summaries, and actual payloads; assigned-timestamp frequency is not acquisition/integrity proof.

`--imu-sample-drop-policy allow-counted` counts and drops invalid six-axis payloads while acquisition continues; `strict` fails on invalid payloads. Inconsistent device, data-format, or timing diagnostics and hardware errors stop both policies. `--imu-start-order camera-first|imu-first` changes only startup order and defaults to `camera-first`.

(non-ros-yaml)=
## 3. YAML Configuration

At startup, `sensor_demo` reads `config/sensor_config.yaml` under `DEMO_DIR`, or the current directory when that environment variable is unset. Command-line arguments take precedence over YAML.

Default configuration structure:

```yaml
camera_timestamp_path: official
imu_timestamp_mode: host
camera:
  # width/height: 1280x1088 (default), 640x480, 720x480, or 1280x720, either axial orientation
  width: 1280
  height: 1088
  fps: 30
  rotate: 0
  auto_exposure: true
  exposure_time_us: 2000
rtsp:
  enabled: false
  bps: 4000
  codec: h264
  url: /PRR
web:
  enabled: true
  listen_address: 0.0.0.0
  port: 80
  imu_push_hz: 50
  max_video_sessions: 8
  max_imu_clients: 2
imu:
  sample_rate_hz: 800
  print_rate_hz: 10
  print_metrics: false
save_data:
  save: false
  format: mp4
  save_path: /root/demo/save_mp4/
  skip: false
  drop_min_interval: 10
```

Boundaries:

- The release supports only `official` camera timestamps and `host` IMU timestamps. When specifying these settings, use top-level `camera_timestamp_path: official` and `imu_timestamp_mode: host`. The corresponding CLI arguments take only those fixed values.

- `camera.width` / `camera.height` support `1280x1088` (default), `640x480`, `720x480`, `1280x720`, either axial orientation; other values are rejected before the camera starts.
- The full four-camera path is fixed to four channels; single-sensor diagnostics use `cam_demo --camera-id`.
- The non-ROS public frame-rate set is 25/30/40/50/60fps; default `30`, other values rejected before the camera starts.
- `camera.auto_exposure` is a boolean, default `true`: ignore the exposure duration and use automatic exposure. Set `false` to use `camera.exposure_time_us` (default `2000`), with gains fixed to `1x` on each camera for capture requiring fixed exposure settings.
- `camera.exposure_time_us` must be an integer in `1..4294967295` microseconds; zero, negatives, fractions, overflow, and trailing text are rejected. The matched system limits the usable range, and configuration failure fails startup without silently reverting to auto. Settings are startup-only: stop and restart after changes.
- `rtsp.codec` supports `h264` and `h265`.
- `web.enabled` and `rtsp.enabled` are independent; CLI `--web/--no-web` and `--rtsp/--no-rtsp` take precedence. Limits are 2 video readers per camera, 8 globally, and 2 SSE subscriptions. `imu_push_hz` is `1..50`, without inventing samples at low ODR. Settings apply at application restart; there are no browser hardware controls.
- IMU native sample rates are `25/50/100/200/400/800/1600Hz`, default `800Hz`; other values are rejected, not resampled.
- `save_data.format` defaults to `mp4` and also supports `rosbag`; the save path must be an absolute path.

`save_data.save: false` disables automatic startup recording, not browser recording. With `true`, a session starts using the YAML format and absolute path. Startup MP4 requires {ref}`normal application shutdown <startup-mp4-web-stop>`. YAML automatic recording and browser fixed-storage selection are separate entry points; browser choices do not write back to YAML.

### Manual Exposure Example

Change these two fields in the existing `camera` section, then restart `sensor_demo`. Set `auto_exposure: true` to restore automatic exposure:

```yaml
camera:
  auto_exposure: false
  exposure_time_us: 2000
```

Camera capture supports environment variables `SC132_AUTO_EXPOSURE=1|0` and decimal `SC132_EXPOSURE_TIME_US`. Explicit or default `sensor_demo` YAML values override the inherited environment. Requested exposure values do not establish sensor-applied exposure for each frame and should not be used to infer the physical exposure midpoint. See the {ref}`Manual Exposure Contract <manual-exposure>`.

### Default Timestamps and System Requirements

The camera defaults to `official` trigger-time estimates and the IMU defaults to `host` host-time estimates. Neither guarantees physical synchronization. See [Data Contracts](../development/data-contracts.md) for fields, clock domains, and diagnostic options.

**System requirement:** use a delivered system compatible with this runtime package. Updating the application does not upgrade the system. Check runtime versions and configuration before startup, then confirm that fresh IMU data continues to arrive. If startup reports system incompatibility, keep the full error and check system/application compatibility using [Product and Compatibility](../getting-started/product-and-compatibility.md).

(non-ros-save)=

## 4. Saving Four-Channel Images and IMU

For normal power-on use, prefer [Web Recording Control](#web-recording-control) above. See [Saving Data](save-data-guide.md) for whole-package verification, mutually-exclusive ROS1 bag/MP4 configuration, graceful exit, acceptance, offline conversion, and recovery. The CLI examples below are for custom paths or unattended startup; gracefully stop any existing `sensor_demo` first.

ROS bag saving is suitable for keeping JPEG image frames, camera parameters, and IMU data:

```bash
cd /root/demo
./start_sensor_demo.sh stop
./sensor_demo --record-bag /root/save_demo/record.bag
```

MP4 saves four H.264 videos and IMU CSV without requiring RTSP network output:

```bash
cd /root/demo
./start_sensor_demo.sh stop
./sensor_demo --record-mp4-dir /root/save_demo/mp4_session
```

MP4 mode requires `rtsp.codec: h264`, the full four-channel camera mask `0x0f`, and must not enable `--record-bag` or `record-frame-skip` at the same time. The configured final output directory must not end with `.partial`; if the target directory or a same-named `.partial` already exists, the program automatically writes to the sibling `<dirname>-YYYYMMDDTHHMMSSZ[-NNNN]`, and the exit summary `SENSOR_MP4_RESULT path=` gives the real directory.

Current MP4 sessions contain `camera0.mp4` through `camera3.mp4`, four `cameraN_timestamps.csv`, extended `imu.csv`, `exposure.jsonl`, `camera_params.yaml`, `session_status.json`, and `publication_receipt.json`, with FSYNC diagnostic columns in `imu.csv`, without a separate sidecar. Image CSV uses microsecond-quantized realtime group times; exposure sidecars retain per-camera input observations. IMU CSV `sample_realtime_ns` comes from the output bridge and retains MONOTONIC, RAW, burst/sequence/generation, origin, and bridge bases/half-width. See [Data Contracts](../development/data-contracts.md). `.partial` is recovery only.

To convert to a JPEG dataset offline, use the scripts in the public demo repository on the host:

```bash
python3 scripts/rosbag_extract.py /root/save_demo/record.bag /data/record_dataset
python3 scripts/mp4_extract.py /root/save_demo/mp4_session /data/mp4_dataset
```

## 5. Run Camera RTSP Alone

On an autostart system, gracefully stop the combined entry with `./start_sensor_demo.sh stop` before running the standalone camera Demo; do not stop `cam-service`.

```bash
cd /root/demo
pgrep -a cam-service
./cam_demo
```

Default behavior: four channels, `1280x1088`, `30fps`, H.264, RTSP path `/PRR`.

Common parameters:

```text
--fps <25|30|40|50|60>
--codec <h264|h265>
--rotate <0|90|180|270>
--bps <kbps>
--url <path>
--trigger-mode vin_lpwm
--camera-timestamp-path official
--diagnostics
--max-skew-ns <ns>
--frame-timeout-ms <ms>
```

Trigger mode status:

| Mode | Current status |
|---|---|
| `vin_lpwm` | The only supported mode, VIN LPWM hardware triggering; other values are rejected. |

Limits: `--width/--height` accepts `1280x1088` (default), `640x480`, `720x480`, `1280x720`, either axial orientation; other combinations are rejected. Scaling covers the full image without changing the FOV. `--rotate 180` supports only `30fps`, not `25fps`, `40fps`, `50fps`, or `60fps`. The external NV12/RTSP canvas keeps width/height unchanged under rotation `0/180` (e.g. `1280x1088`, `640x480`) and swaps them under `90/270` (e.g. `1088x1280`, `480x640`). Camera, RTSP, ROS1 bag, and H.264 MP4 share the same `25/30/40/50/60fps` public frame-rate set.

Default four-channel RTSP:

```text
CAM1 / cam0 -> rtsp://192.168.1.12:554/PRR
CAM2 / cam1 -> rtsp://192.168.1.12:555/PRR
CAM3 / cam2 -> rtsp://192.168.1.12:556/PRR
CAM4 / cam3 -> rtsp://192.168.1.12:557/PRR
```

CAM1/CAM2/CAM3/CAM4 are the physical silkscreen labels on the board, and cam0/cam1/cam2/cam3 are the software camera IDs.
The above uses the factory default IP; replace the address in the URLs when the board address has been changed.

Single-sensor diagnostics:

```bash
./cam_demo --camera-id 0 --diagnostics
./cam_demo --camera-id 1 --diagnostics
./cam_demo --camera-id 2 --diagnostics
./cam_demo --camera-id 3 --diagnostics
```

Run only one `cam_demo` at a time. This mode is for isolating a single sensor, FPC, power, I2C, and MIPI/VIN link; it does not represent a 2- or 3-channel combination capability.

`cam-service` is a dependency of camera operation; keep it running. Before switching between `sensor_demo`, `cam_demo`, or a custom camera application, exit the old camera application normally to avoid camera/VIO/encoding resource conflicts.

(non-ros-mosaic)=

## 6. Four-Channel Mosaic RTSP (mosaic_rtsp_demo)

`mosaic_rtsp_demo` combines four SC132 `1280x1088` images into one `2560x2176` image and outputs a fixed H.264 RTSP stream.

```bash
cd /root/demo
./mosaic_rtsp_demo
./mosaic_rtsp_demo --fps 40
./mosaic_rtsp_demo --fps 50
```

Fixed RTSP address:

```text
rtsp://<x5-ip>:558/PRR
```

This program is a fixed form and does not provide camera-resolution, bitrate, codec, or RTSP port/path configuration:

- Fixed four channels, H.264, 8000kbps, upright orientation, output `2560x2176`, RTSP port `558`, path `/PRR`.
- `--fps` supports `25|30|40|50|60`, default `30`.

On exit it prints run statistics:

```text
queue_full_drop=... invalid_group=... copy_failure=... send_failure=...
retain_release_balance=... copy_duration_avg_ms=... send_duration_avg_ms=...
```

- `retain_release_balance=0` means no frames remain unreturned at exit; retain logs for investigation if nonzero.
- `queue_full_drop`, `invalid_group`, `copy_failure`, `send_failure` equal to `0` means no queue drops, no invalid frame groups, and no compositing or send failures during the run.
- `copy_duration_avg_ms`, `send_duration_avg_ms` are the per-frame average times for compositing and RTSP sending, used to judge headroom at a given fps.

Like `cam_demo`/`sensor_demo`, `mosaic_rtsp_demo` exclusively holds the four-camera resources; exit other camera applications before running it and keep `cam-service` running.

## 7. Run IMU Alone

First gracefully stop `sensor_demo` or other applications holding the IMU. Stopping browser recording does not release the IMU device.

```bash
cd /root/demo
./imu_reader_demo
./imu_reader_demo --sample-rate-hz 1600 --count 10000
```

It prints sampled records at `10Hz` by default; the program still consumes all IMU samples. To view metrics use:

```bash
./imu_reader_demo --print-metrics
```

After normal stop, `imu_reader_demo` emits one `IMU_RUNTIME_HEALTH final=yes` record with session validity, acquired and application-received sample counts, output drops, and final acquisition diagnostics. Log output is best-effort; a missing summary does not establish healthy completion. `--print-rate-hz 0` disables sample printing, not the final record. See [Data Contracts](../development/data-contracts.md#imu) for field interpretation.

Key fields:

- `sample_monotonic_ns`: MONOTONIC host-time estimate, retained without Unix conversion by standalone CLI; `sample_seq` is the sequence. `TIME_BASE domain=monotonic` declares the native clock.
- `timestamp_mode` is `host`; `fifo_tmst` retains the raw FIFO field. `sample_raw_ns` is zero and `timestamp_uncertainty_ns` is `UINT32_MAX` (unknown).
- `accel_mps2`: acceleration in `m/s^2`.
- `gyro_rps`: angular velocity in `rad/s`.
- `--print-metrics` adds generation, evidence, source, packet/burst flags, MONOTONIC observation, independent RAW burst completion, estimated period, and same-domain MONOTONIC differences. Never directly subtract RAW and MONOTONIC.

V2 `accel_mps2` outputs `[X, Y, Z]`. No coordinate transform relative to the main board or cameras is provided.

The library, standalone demos, and checked-in default YAML all use `800Hz`; explicit CLI values can override YAML. Distinguish supported rates, defaults, and the actual configuration after site-specific changes.

The IMU buffer defaults to `4096` and accepts powers of two from `256..8192`; watermark is fixed at `1`. The seven native rates listed above and independent FSYNC diagnostics are supported. Use a delivered system compatible with the application, without mixing system components from other sources.


If startup fails on permissions or system configuration, keep the full error and check the matched system and runtime privileges rather than changing interrupt or system scheduling settings yourself. Timestamps do not guarantee physical accuracy or zero sample loss.

## 8. Serial Demo


UART1/UART7 use `3.3V` logic at `/dev/ttyS1` and `/dev/ttyS7`; DEBUG_UART uses `1.8V` and is not for `serial_port_demo`. UART1 uses CN1 GH1.25 4-pin and UART7 CN2 GH1.25 5-pin; UART7 pin 4 is the independent PPS input without RX/TX switching. See the {ref}`Interface Wiring Diagram <wiring-diagram>` for pin numbers and signal order. Power-pin load ratings and hot-plug conditions still await confirmation. Wire with power off by default, leave adapter VCC disconnected, and prevent reverse feed. See [Hardware Connection and Safety](../getting-started/hardware-and-safety.md#uart).

```bash
cd /root/demo
./serial_port_demo
```

The default configuration is `/dev/ttyS1`, `115200`, `txrx`. Common examples:

```bash
./serial_port_demo --port /dev/ttyS1 --mode tx --baud 115200 --text "hello-x5"
./serial_port_demo --port /dev/ttyS7 --mode rx --baud 115200
./serial_port_demo --port /dev/ttyS1 --mode txrx --baud 115200 --count 10 --text "ping"
./serial_port_demo --port /dev/ttyS7 --mode echo --baud 115200
```

While waiting to receive, `SIGINT` or `SIGTERM` exits normally and restores serial settings. I/O errors report failure.

## 9. Verification Suggestions


- Browser: check that all four images update, six-axis data is valid, and attitude is available. Expand diagnostics to inspect reception and decoding. `unknown` means the browser did not report the decoder type.
- RTSP: use `ffprobe`/a player to check all four codecs, resolutions, and frame rates only with RTSP explicitly enabled or `cam_demo` running; default browser mode does not require RTSP ports to exist.
- Recording: check device final outcome, completeness/cleanup fields, and actual files. Button acknowledgments or written size do not replace completeness criteria; see [Saving Data](save-data-guide.md).
- IMU: after graceful application shutdown, inspect final health counters, sample sequence, and actual payloads. Realtime regressions across system-clock corrections alone do not establish hardware timing failures.
- Runtime/resources: deploy matched whole packages without mixing same-named `.so` files; gracefully exit the old instance before switching camera/IMU applications, keeping `cam-service` running.

(non-ros-autostart)=

## 10. Stop, Restart, and Boot Autostart

The top-level runtime-package script `start_sensor_demo.sh` manages foreground startup, stop/restart, and boot autostart for `sensor_demo`:

The release system pre-flashed on the supplied board already enables autostart; normal power-on use does not require another `enable`. The commands below are for maintenance as needed. Gracefully stop any background instance before a manual foreground launch.

```bash
cd /root/demo
./start_sensor_demo.sh            # start sensor_demo in foreground (equivalent to ./sensor_demo)
./start_sensor_demo.sh stop       # gracefully stop this package and wait for recording/Web cleanup
./start_sensor_demo.sh restart    # start in the background using package config after a successful stop
./start_sensor_demo.sh enable     # install boot autostart (requires root)
./start_sensor_demo.sh disable    # cancel boot autostart (requires root)
./start_sensor_demo.sh status     # view autostart and running status
```

`enable`/`disable` manage boot autostart without affecting other applications. Normal reboot retains the choice; reflashing the system restores image defaults. Boot uses package `config/sensor_config.yaml`; edits apply at next startup. Wi-Fi has independent configuration. If damaged configuration or unsafe permissions prevent startup, retain the error and inspect the configuration rather than bypassing safety checks.

`stop`/`restart` manage only this runtime package's applications; same-named processes from other directories are outside their scope. `stop` shuts down normally and waits for recording finalization, resource release, and the Web service to exit. Stopping an already stopped program succeeds. The default wait is at most `1800` seconds; set `SENSOR_DEMO_STOP_TIMEOUT_S` to a positive number of seconds to adjust it. A timeout returns nonzero without force-killing; `restart` does not launch a replacement after stop failure. Use the matched delivered system and Python `3.10` or newer.

`restart` uses the package's `config/sensor_config.yaml`, not the previous command-line arguments. Background output defaults to `/userdata/sensor_demo_autostart.log`; override it with `SENSOR_DEMO_LOG_FILE`. Success requires all selected cameras and IMU data counters to advance continuously for at least `5` seconds. The startup health deadline defaults to `30` seconds; change it with `SENSOR_DEMO_START_TIMEOUT_S`. This does not certify WebRTC connectivity or long-term stability; still check the page and actual data. On startup failure the launcher requests a normal stop of its new process and waits for cleanup without force-killing it. `stop`/`restart` do not change autostart settings or stop/restart `cam-service`; do not run them concurrently with manually launched camera applications.

Boot autostart and `restart` override YAML with `--print-rate-hz 0`, disabling high-rate IMU sample blocks, including their metrics, while retaining startup information, errors, recording results, and final health summaries. Native IMU sampling, browser telemetry, and saved data are unchanged. Foreground `./sensor_demo` and argument-free `./start_sensor_demo.sh` still use YAML print settings. For detailed output, first stop the background instance gracefully, then run `./sensor_demo --print-rate-hz 10 --print-metrics` in the foreground. Logs remain append-only: existing logs are not cleared and no size limit is imposed.

(non-ros-can)=

## 11. CAN Demo

`can_demo` uses Linux SocketCAN on the interface registered by the TCAN4550. This section covers classical CAN (`0..8` payload bytes), with 11-bit standard and 29-bit extended IDs. The program does not change interface state or bitrate, and does not depend on `cam-service`.

### Prerequisites and Interface Setup

- Use a delivered system supporting CAN and confirm the CAN interface is available. If `can0` is absent, consult [Compatibility](../getting-started/product-and-compatibility.md) first; the application does not create the interface.
- With power off, connect CAN_H, CAN_L, and reference ground according to official V2 labels, not UART/TTL wiring. Use appropriate `120Ω` termination at both bus ends after checking existing terminators. Do not guess connector pin order or onboard termination state.
- The peer must use the same bitrate and be able to receive/ACK. `500000` below is an example, not a fixed board default. Use the interface name actually enumerated on your system.

The following commands require root or network-management privileges and interrupt that CAN interface. First ensure no other CAN application or control workload uses it, then execute manually:

```bash
ip -details -statistics link show can0
ip link set dev can0 down
ip link set dev can0 type can bitrate 500000 fd off
ip link set dev can0 up
ip -details -statistics link show can0
```

If CAN parameters are unsupported, install CAN-capable iproute2. For probe failures, absent interfaces, or BUS-OFF, check the BSP, wiring, terminators, peer, and bitrate first; do not stop or reconfigure `cam-service`. The program explicitly fails on absent, non-CAN, or non-UP interfaces.

### Receive and Transmit Examples

Receive in terminal A; wait indefinitely by default, and use Ctrl-C for normal shutdown:

```bash
cd /root/demo
./can_demo --interface can0 --mode rx
# Receive 10 frames, with a 5-second idle timeout for each wait.
./can_demo --interface can0 --mode rx --count 10 --timeout-ms 5000
```

Transmit examples (prepare the external receiver first):

```bash
cd /root/demo
./can_demo --interface can0 --mode tx --id 123 --data 0102030405060708 --count 10 --interval-ms 100
./can_demo --interface can0 --mode tx --extended --id 1ABCDE --data AABB
./can_demo --interface can0 --mode tx --id 123 --data ''
```

| Option | Meaning |
|---|---|
| `--interface <name>` | Default `can0`; operates only on an existing, UP CAN device |
| `--mode <rx\|tx>` | Default `rx`; no transmission by default |
| `--id <hex>` | TX ID, default `123`; optional `0x`, standard range `0..7FF`, extended range `0..1FFFFFFF` |
| `--extended` | Explicitly select the TX 29-bit format; numeric ID size does not select it automatically |
| `--data <hexbytes>` | TX defaults to `0102030405060708`; classical CAN accepts `0..8` bytes. Use an even number of hex digits without separators; an empty string means zero payload |
| `--count <n>` | RX default `0` (continuous), TX default `1`; explicit `0` runs until Ctrl-C |
| `--interval-ms <n>` | TX inter-frame wait, default `1000`, range `1..3600000` ms; not a realtime-period guarantee |
| `--timeout-ms <n>` | RX idle timeout per wait, default `0` (infinite), range `0..3600000` ms; not a whole-session timeout |
| `--help` / `--version` | Use alone; no CAN hardware access |

TX-only options require `--mode tx`. Invalid arguments exit `2`; interface, I/O, and receive-timeout errors exit `1`; completing the requested count or stopping normally exits `0`. Classical reception displays lines such as `rx 123#0102030405060708`, with 8-digit extended IDs and remote frames such as `rx 123#R8`.

### Verification and Limits

`tx_queued=N` means the kernel accepted N frames, not that the peer received them. Local SocketCAN loopback cannot check external wiring. Check the received ID, format, and payload on another node. If communication fails, use `ip -details -statistics link show can0` to check error counters and BUS-OFF status.

Use `scripts/build_can_demo.sh` for a standalone build and `scripts/package_runtime.sh` for a full package; see [Building the Public Demo Source](../development/open-source-build.md).

FSYNC startup configuration is `imu.fsync_diagnostics: true` by default; CLI `--imu-fsync-diagnostics off` disables it. It does not correct sample timestamps or associate camera frames; see the [FSYNC data contract](../development/data-contracts.md#independent-fsync-diagnostics) for fields and unresolved status.
