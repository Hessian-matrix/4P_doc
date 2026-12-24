# 标定结果与应用

先在[工作台](calibration-workbench.md)下载结果。打开 `summary.json` 看停止原因，再对照实物查看 `extrinsics_3d.html`（若已生成）。只有单相机内参时没有相对外参。

## 参数是否可信？

1. **逐路看误差**：重投影误差是模型预测角点和图像中检测角点之间的像素距离。RMS 对较大误差敏感，P95 描述约 95% 的误差不超过的数值。结合有效点、剔除点和画面边缘覆盖一起看，不能只比较一个平均值。
2. **核对位置和朝向**：对照安装记录检查镜头方向和相机中心间距。若所有距离按相同比例偏大或偏小，先复测[标定板有效宽度](calibration-target.md)。低像素误差不能证明物理尺度正确。
3. **检查联合结果**：确认 IMU 相对相机的朝向与安装一致。应用时间偏移前，检查参考时刻、符号、单位和{ref}`图像时间戳含义 <calibration-timing>`。拟合偏移不代表硬件同步精度。用独立录包复核结果是否稳定。

## 在 Python 中读取并使用 `calibration.yaml`

下载的是**结果参数**，不是 **配置 → 高级** 导出的运行配置，也不是可直接交给 OpenCV 或 ROS 的配置文件。`cameras` 是列表，请按其中的 `id` 选择，不要依赖列表顺序。结果 ID（例如 `cam0`）不一定等于话题中的 `camera0`；先在工作台核对它与实物、图像话题的对应关系。

下面的示例读取内参，并在存在外参时变换一个三维测试点；不读取录包、不连接设备，也不修改下载文件。在电脑的 Python 3 环境安装依赖：

```bash
python3 -m pip install PyYAML numpy
```

将下面代码保存为 `read_calibration.py`：

```python
import sys

import numpy as np
import yaml

# 文件、结果中的相机 ID、待处理图像的实际宽高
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

在下载目录运行；将 `cam0` 换成文件中的目标 ID，将宽高换成待处理图像的实际尺寸，不要为了通过检查而填写标定尺寸：

```bash
python3 read_calibration.py calibration.yaml cam0 1280 1088
```

使用输出时注意：

- **内参包含两层 `parameters`。** 外层 `model` 是 `double-sphere`、`kannala-brandt4`、`extended-unified` 或 `pinhole`；内层保存数值。`fx`、`fy`、`cx`、`cy` 的单位是像素，`K` 只是其中的公共部分，不是完整投影模型。Double Sphere 还需 `xi`、`alpha`，KB4 还需 `k1` 至 `k4`，扩展统一模型还需 `alpha`、`beta`；针孔模型还需内层 `model` 指定的畸变类型及 `coefficients`。必须使用匹配模型的投影或去畸变实现，不能把 DS 参数传给 `cv2.fisheye`，也不能只用 `K` 投影有畸变的原始图像。
- **宽高相同不代表图像处理方式相同。** 示例只检查尺寸；分辨率、裁剪、缩放、旋转和像素坐标约定都必须与标定数据一致。改变它们后，应正确换算内参或重新标定，不能直接照用原参数。
- **外参按方向名选取。** 纯视觉结果位于 `camera_from_reference`，参考 ID 见 `reference_camera`；联合结果位于 `inertial.camera_from_imu`。`T_A_from_B` 表示 `p_A = R @ p_B + t`，不是反向变换。示例将源坐标系中 `[0, 0, 1]` 米处的测试点变换到目标相机坐标系；它不是像素或真实观测点，也不保证位于镜头可见范围。平移为米，四元数为 `[w, x, y, z]`。若库需要 `[x, y, z, w]`，必须重排；反向变换为 `R.T @ (p_A - t)`，相机中心在源坐标系中为 `-R.T @ t`。不要将 `t` 直接当作相机中心。
- **能读取不等于可投入使用。** `pending_human_review` 表示仍待人工核对；数值收敛也不等于验收通过。该示例不是完整的格式或质量校验器，不应用 IMU 零偏、轴矩阵或时间偏移，也不把参数写回设备。用于自己的程序前，仍需核对结果质量、格式版本和下游坐标系、模型及时间约定。

下一步：[标定常见问题](calibration-faq.md)
