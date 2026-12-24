# Using the Calibration Workbench

No recording yet? See the [overview](calibration-overview.md), [target setup](calibration-target.md) and [recording guide](calibration-capture.md). Already finished? [Check the results](calibration-results.md).

Record a **ROS1 bag (`.bag`)** on the device page. Then open the [4P Calibration Workbench](https://hessian-matrix.github.io/4P_Calibration/) on your computer to estimate camera intrinsics, relative camera poses, or camera-to-IMU extrinsics. You do not need to install ROS on the computer or extract images and CSV files.

Workbench address: `https://hessian-matrix.github.io/4P_Calibration/`. The first engine download requires Internet access. Your browser processes recordings and results locally without uploading them to the site. The workbench does not record directly from the device or write results back to it.

Already have a complete `.bag` file? Start with {ref}`Load the engine <calibration-engine>`. For recordings made with the V2.0.0 defaults, check {ref}`exposure and timing for each camera <calibration-timing>`.

(calibration-engine)=
## 1. Load the engine

Open the workbench on your computer. Under **引擎** (Engine), click **加载本地计算引擎** (Load Local Compute Engine). The page may reload once on first use. Wait for **计算组件已加载** (Components Loaded) before selecting a file. You do not need extensions or changes to browser security settings.

```{figure} ../../image/calibration-engine.png
:alt: Load Local Compute Engine button below the engine instructions

The engine uses your computer's CPU to process the recording.
```

## 2. Import and inspect the ROS bag

1. Under **数据** (Data), set **数据格式** (Data Format) at the top right to **ROS1 · .bag 文件**.
2. Click **选择文件** (Select File) or drag the complete `.bag` into the file area. Inspection starts automatically. No extraction is required.
3. Under **解析** (Inspection), check topic names, message counts, and time ranges. Expand **原始解析结果** (Raw Inspection Results) for details. If a stream has no messages or usable timestamps, check the recording before proceeding.

```{figure} ../../image/calibration-import.png
:alt: ROS1 format selector, file button, and drop area

Select ROS1 and import the original bag copied from the device.
```

## 3. Select cameras and IMU

Under **话题** (Topics), match each image stream to the physical camera. CAM1 through CAM4 correspond to `camera0` through `camera3`. The workbench may select all available images and the IMU by default. Adjust your selection for the task.

| Goal | Image topics | Select `/imu/data`? |
|---|---|---|
| Single-camera intrinsics and distortion | One | No |
| Multi-camera intrinsics and relative poses | At least two | No |
| Joint camera–IMU calibration | At least two | Yes |

Check the detected mode under **配置 → 求解器** (Configuration → Solver). For multiple cameras, confirm the reference camera. The other cameras' relative positions and orientations are expressed with respect to it.

## 4. Configure calibration

### Target and camera model

Under **配置 → 标定板** (Configuration → Target), enter the [measured dimensions](calibration-target.md). Check each row of IDs and the corner orientation against the front of the target. The on-screen layout is for checking IDs, not for printing.

```{figure} ../../image/calibration-board.png
:alt: AprilGrid dimensions on the left and front-view tag IDs on the right

The screenshot shows example values. Enter the actual tag size, gap, and IDs for your target.
```

Under **话题** (Topics), select a model for each lens that your application supports. Double Sphere and Kannala–Brandt 4 parameters are not interchangeable. For joint IMU calibration, choose continuous-time quartic B-splines or preintegration under **配置 → 求解器** (Configuration → Solver).

(calibration-timing)=
### V2.0.0 exposure and timing

**The default `official` image timestamp estimates trigger time, not exposure midpoint.** Under **话题 → 相机高级设置：像素噪声、曝光与时间戳** (Topics → Advanced Camera Settings), do the following for each selected camera:

1. In **编辑相机** (Edit Camera), select the image topic. Set **Header 时间含义** (Header Time) to **曝光开始 Trigger** (`trigger`). Do not keep the default Exposure Midpoint setting.
2. Set **曝光时长来源** (Duration Source) to **std_msgs/String 元数据话题** (Metadata Topic). Enter the exposure topic in the same row below. It is auxiliary data, not a camera to enable in the topic list.
3. Switch to the next camera and repeat. Check that each pair uses the same camera index.

| Image topic | Exposure metadata topic |
|---|---|
| `/camera0/image/compressed` | `/camera0/frame_metadata` |
| `/camera1/image/compressed` | `/camera1/frame_metadata` |
| `/camera2/image/compressed` | `/camera2/frame_metadata` |
| `/camera3/image/compressed` | `/camera3/frame_metadata` |

The workbench estimates the midpoint by adding half the exposure duration to the trigger time. This does not remove the hardware delay between trigger and exposure. Choose **固定时长** (Fixed Duration, seconds) only when the actual duration is known and constant. Under auto exposure, do not substitute a configured value for per-frame durations. Select `exposure_midpoint` only when the input timestamps already represent exposure midpoints.

## 5. Start calibration

In **计算监视器** (Compute Monitor), click **检查设置** (Check Settings). Resolve any issues, then click **开始标定** (Start Calibration). Watch the sample images, tag and corner counts for each camera, and solver progress. IMU readings come from the recording, not a live device. Do not refresh or close the page during a run.

```{figure} ../../image/calibration-monitor.png
:alt: Compute Monitor with Check Settings, Start Calibration, and progress indicators

This screenshot shows the monitor before a run. During calibration it displays the current stage and detection speed.
```

## 6. Review and download results

Under **结果与外参** (Results and Extrinsics), check the stopping reason and convergence status. Compare reprojection RMS, P95 (pixels), and used and rejected point counts for each camera. Even with low RMS, check image edge coverage and compare camera spacing and orientation against the physical rig. Single-camera mode has no relative extrinsics. For joint calibration, check the reference time, sign, and units of time offsets. A fitted offset does not measure hardware synchronization accuracy.

| File under **保存结果** (Save Results) | Purpose |
|---|---|
| `calibration.yaml` | Calibration parameters. Check camera IDs, image dimensions, model, and transform direction before loading them in your application. Translation is in meters and quaternion order is `[w, x, y, z]`. |
| `summary.json` | Errors, convergence status, and stopping reason. |
| `extrinsics_3d.html` | If generated, open in a browser to inspect the relative positions of cameras and IMU. |

Export the current configuration under **配置 → 高级** (Configuration → Advanced). Download diagnostics and logs as needed. **Save the files before refreshing or closing the page.** Keep the configuration and results with the recording. Recheck the parameters after changing a lens, mount, resolution, or crop, and recalibrate if needed.

For import, detection or solver errors, see [Calibration FAQ](calibration-faq.md).

Next: [Checking and Using Results](calibration-results.md)
