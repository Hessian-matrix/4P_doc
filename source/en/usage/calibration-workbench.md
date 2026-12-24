# 4P Calibration

## 1. About the workbench

Record a **ROS1 bag (`.bag`)** on the device page. Then open the [4P Calibration Workbench](https://hessian-matrix.github.io/4P_Calibration/) on your computer to estimate camera intrinsics, relative camera poses, or camera-to-IMU extrinsics. You do not need to install ROS on the computer or extract images and CSV files.

Workbench address: `https://hessian-matrix.github.io/4P_Calibration/`. The first engine download requires Internet access. Your browser processes recordings and results locally without uploading them to the site. The workbench does not record directly from the device or write results back to it.

Already have a complete `.bag` file? Start with {ref}`Load the engine <calibration-engine>`. For recordings made with the V2.0.0 defaults, check {ref}`exposure and timing for each camera <calibration-timing>`.

## 2. Prepare the target

- Secure a flat AprilGrid in even lighting without glare. Keep the target stationary during recording.
- Note the tag family, black border width, row and column counts, and ID layout as viewed from the front. Measure one tag's side length and the edge-to-edge gap between adjacent tags. Convert both to meters. For example, enter `0.080` for a measured 80 mm. Enter the actual gap, not a ratio.
- Secure the cameras and IMU. Use the resolution, crop, and rotation settings intended for your application. Do not turn individual cameras toward the target.

## 3. Record calibration data

### Start recording on the device page

1. Follow [First Power-On](../getting-started/first-boot.md) to connect to the device. Open the preview page on a trusted network. Check that all four views and IMU readings keep updating.
2. Under **Recording and Saving**, select **ROS bag** and choose eMMC or a mounted TF card with enough free space. **Do not select MP4.** The workbench needs images, exposure data, and IMU readings in the same bag.
3. Click **Start Recording**. Wait for the recording state and check that elapsed time and bytes written increase before moving the rig.

(calibration-capture-technique)=
### Capture the target and move the rig

1. **Cover the image.** Start facing the target. Slowly vary distance and tilt so the target appears at the center, corners, and edges of each camera's view. Avoid motion blur and long pauses in one pose.
2. **Connect the views.** Cameras with overlapping views should see the same target at the same time. Check that these shared observations connect all selected cameras, pair by pair. All four do not need to see the entire target at once.
3. **For joint IMU calibration**, keep the target fixed and move the entire rig. Rotate it about multiple axes and translate it in different directions. Moving only the target provides no IMU motion. The device page's stationary gyro bias adjustment affects attitude preview only and does not replace joint calibration.

### Stop and copy the recording

Click **Stop Recording** and wait for saving to finish. Expand the recording details. Check that the final outcome is `published_complete` and both **Data complete** and **Cleanup complete** show Yes. Use the displayed device path to copy the entire `.bag` to your computer via SCP or a file transfer tool. Do not use a `.partial.bag` or a file still being written.

For screenshots, storage paths, and copy commands, see {ref}`Record and Save from Web <web-recording-workflow>`.

(calibration-engine)=
## 4. Load the engine

Open the workbench on your computer. Under **引擎** (Engine), click **加载本地计算引擎** (Load Local Compute Engine). The page may reload once on first use. Wait for **计算组件已加载** (Components Loaded) before selecting a file. You do not need extensions or changes to browser security settings.

```{figure} ../../image/calibration-engine.png
:alt: Load Local Compute Engine button below the engine instructions

The engine uses your computer's CPU to process the recording.
```

## 5. Import and inspect the ROS bag

1. Under **数据** (Data), set **数据格式** (Data Format) at the top right to **ROS1 · .bag 文件**.
2. Click **选择文件** (Select File) or drag the complete `.bag` into the file area. Inspection starts automatically. No extraction is required.
3. Under **解析** (Inspection), check topic names, message counts, and time ranges. Expand **原始解析结果** (Raw Inspection Results) for details. If a stream has no messages or usable timestamps, check the recording before proceeding.

```{figure} ../../image/calibration-import.png
:alt: ROS1 format selector, file button, and drop area

Select ROS1 and import the original bag copied from the device.
```

## 6. Select cameras and IMU

Under **话题** (Topics), match each image stream to the physical camera. CAM1 through CAM4 correspond to `camera0` through `camera3`. The workbench may select all available images and the IMU by default. Adjust your selection for the task.

| Goal | Image topics | Select `/imu/data`? |
|---|---|---|
| Single-camera intrinsics and distortion | One | No |
| Multi-camera intrinsics and relative poses | At least two | No |
| Joint camera–IMU calibration | At least two | Yes |

Check the detected mode under **配置 → 求解器** (Configuration → Solver). For multiple cameras, confirm the reference camera. The other cameras' relative positions and orientations are expressed with respect to it.

## 7. Configure calibration

### Target and camera model

Under **配置 → 标定板** (Configuration → Target), enter the measured dimensions. Check each row of IDs and the corner orientation against the front of the target. The on-screen layout is for checking IDs, not for printing.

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

## 8. Start calibration

In **计算监视器** (Compute Monitor), click **检查设置** (Check Settings). Resolve any issues, then click **开始标定** (Start Calibration). Watch the sample images, tag and corner counts for each camera, and solver progress. IMU readings come from the recording, not a live device. Do not refresh or close the page during a run.

```{figure} ../../image/calibration-monitor.png
:alt: Compute Monitor with Check Settings, Start Calibration, and progress indicators

This screenshot shows the monitor before a run. During calibration it displays the current stage and detection speed.
```

## 9. Review and download results

Under **结果与外参** (Results and Extrinsics), check the stopping reason and convergence status. Compare reprojection RMS, P95 (pixels), and used and rejected point counts for each camera. Even with low RMS, check image edge coverage and compare camera spacing and orientation against the physical rig. Single-camera mode has no relative extrinsics. For joint calibration, check the reference time, sign, and units of time offsets. A fitted offset does not measure hardware synchronization accuracy.

| File under **保存结果** (Save Results) | Purpose |
|---|---|
| `calibration.yaml` | Calibration parameters. Check camera IDs, image dimensions, model, and transform direction before loading them in your application. Translation is in meters and quaternion order is `[w, x, y, z]`. |
| `summary.json` | Errors, convergence status, and stopping reason. |
| `extrinsics_3d.html` | If generated, open in a browser to inspect the relative positions of cameras and IMU. |

Export the current configuration under **配置 → 高级** (Configuration → Advanced). Download diagnostics and logs as needed. **Save the files before refreshing or closing the page.** Keep the configuration and results with the recording. Recheck the parameters after changing a lens, mount, resolution, or crop, and recalibrate if needed.

### Read and use `calibration.yaml` in Python

The download contains **result parameters**, not the run configuration exported under **配置 → 高级** (Configuration → Advanced), and is not a ready-to-load OpenCV or ROS configuration. `cameras` is a list: select by `id`, not by list position. A result ID such as `cam0` is not necessarily the topic's `camera0`. First confirm its physical camera and image topic in the workbench.

The example below reads intrinsics and, when extrinsics are available, transforms a 3D test point. It does not read a bag, connect to the device, or modify the downloaded file. Install the dependencies in a Python 3 environment on your computer:

```bash
python3 -m pip install PyYAML numpy
```

Save this code as `read_calibration.py`:

```python
import sys

import numpy as np
import yaml

# File, result camera ID, actual width and height of input images
filename, camera_id, width, height = sys.argv[1:]
with open(filename, encoding="utf-8") as stream:
    result = yaml.safe_load(stream)

cameras = {item["id"]: item for item in result["cameras"]}
if camera_id not in cameras:
    raise SystemExit(f"Choose a camera ID from: {list(cameras)}")
camera = cameras[camera_id]
size = (camera["image_width"], camera["image_height"])
if size != (int(width), int(height)):
    raise SystemExit(f"Image size must match calibration: {size}")

model = camera["parameters"]["model"]
p = camera["parameters"]["parameters"]
K = np.array([
    [p["fx"], 0.0, p["cx"]],
    [0.0, p["fy"], p["cy"]],
    [0.0, 0.0, 1.0],
])
print("schema:", result["schema_version"])
print("acceptance:", result.get("acceptance", "not provided"))
print("camera, model, size:", camera_id, model, size)
print("model parameters:", p)
print("K (pixels):\n", K)

inertial = result.get("inertial")
if inertial is not None:
    source = "imu"
    poses = inertial["camera_from_imu"]
else:
    source = result.get("reference_camera")
    poses = result.get("camera_from_reference", [])
direction = f"T_{camera_id}_from_{source}"
entry = next(
    (item for item in poses if item["direction"] == direction),
    None,
)
if entry is None:
    print("No matching extrinsics; using intrinsics only.")
else:
    pose = entry["pose"]
    w, x, y, z = pose["quaternion_wxyz"]
    R = np.array([
        [1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
        [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
        [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)],
    ])
    t = np.array(pose["translation_m"])
    point_source = np.array([0.0, 0.0, 1.0])
    point_camera = R @ point_source + t
    print(direction, "test point in camera frame (m):")
    print(point_camera)
```

Run it in the download directory. Replace `cam0` with the desired ID in the file and the dimensions with the actual size of the images you will process. Do not enter the calibration size just to pass the check:

```bash
python3 read_calibration.py calibration.yaml cam0 1280 1088
```

When using the output:

- **There are two nested `parameters` fields.** The outer `model` is `double-sphere`, `kannala-brandt4`, `extended-unified`, or `pinhole`; the inner object contains the values. `fx`, `fy`, `cx`, and `cy` are in pixels. `K` is only their common matrix, not the full projection model. Double Sphere also needs `xi` and `alpha`; KB4 needs `k1` through `k4`; extended unified needs `alpha` and `beta`; pinhole needs the inner `model` distortion subtype and `coefficients`. Use a matching projection or undistortion implementation. Do not pass DS parameters to `cv2.fisheye` or use `K` alone to project onto distorted raw images.
- **Matching dimensions do not establish matching image processing.** The example checks size only. Resolution, crop, scaling, rotation, and pixel-coordinate conventions must match the calibration data. After changing them, correctly transform the intrinsics or recalibrate; do not reuse the original parameters unchanged.
- **Select extrinsics by direction.** Visual-only results use `camera_from_reference`, with the reference ID in `reference_camera`. Joint results use `inertial.camera_from_imu`. `T_A_from_B` means `p_A = R @ p_B + t`, not the inverse. The example transforms a test point at `[0, 0, 1]` meters in the source frame into the selected camera frame. It is not a pixel or a measured point and need not be visible through the lens. Translation is in meters and quaternions use `[w, x, y, z]`. Reorder them for a library expecting `[x, y, z, w]`. The inverse is `R.T @ (p_A - t)`; the camera center in the source frame is `-R.T @ t`, not `t`.
- **Readable does not mean ready for use.** `pending_human_review` still requires review; numerical convergence is not acceptance. This example is not a complete schema or quality validator. It does not apply IMU biases, axis matrices, or time offsets, or write parameters back to the device. Before integrating the results, check their quality and schema version against your application's frame, model, and timing conventions.

## 10. Troubleshooting

- **Missing images or IMU:** Select the complete original `.bag`. Importing a configuration restores only settings, not the recording.
- **Missing exposure data:** Check the topic indices. Each `camera_timestamp_ns` must match the corresponding image's `header.stamp`, not the write time. `exposure.status=1` indicates an ISP estimate and `exposure.duration_ns` must be positive. For status `0`, zero duration, or unmatched frames, inspect the bag and record again if needed. See [Timing and exposure fields](../development/data-contracts.md).
- **No target detected:** Check focus, tag family, black border, IDs, and orientation. Do not combine IDs from different boards into a single planar target.
- **`camera observation graph is disconnected`:** Some cameras lack shared observations. Record additional overlapping views that connect the camera groups. Two separate pairwise solutions are not a joint four-camera solution.
- **Low memory or no convergence:** For low memory, reduce CPU worker threads or select **兼容模式 · CPU** (Compatibility Mode) under **配置 → 计算** (Configuration → Compute). If the solver does not converge, check target coverage, timestamps, and motion before changing any tolerances.
