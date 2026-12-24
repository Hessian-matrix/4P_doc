# Checking and Using Results

Download the files from the [workbench](calibration-workbench.md). Check why the solver stopped in `summary.json`. Compare `extrinsics_3d.html`, if generated, with the physical assembly. Single-camera intrinsics alone do not include relative poses.

## Are the parameters credible?

1. **Check each camera.** Reprojection error is the pixel distance between a predicted corner and its detected position. RMS is sensitive to large errors. About 95% of errors fall at or below P95. Review used and rejected points and coverage near the edges, not just one average.
2. **Compare positions and orientations.** Check viewing directions and distances between camera centers against your installation. If all distances are off by a common factor, remeasure the [active target width](calibration-target.md). Low pixel error does not establish correct physical scale.
3. **For joint results**, check the IMU orientation relative to the cameras. Before applying time offsets, verify the reference time, sign, units and {ref}`image timestamp convention <calibration-timing>`. A fitted offset does not establish hardware synchronization accuracy. Check repeatability with a separate recording.

## Read and use `calibration.yaml` in Python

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

Next: [Calibration FAQ](calibration-faq.md)
