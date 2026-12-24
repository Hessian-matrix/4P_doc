# 4P标定

## 1. 标定工作台介绍

使用设备网页录制 **ROS1 bag（`.bag`）**，再在电脑浏览器中打开 [4P 标定工作台](https://hessian-matrix.github.io/4P_Calibration/)，计算相机内参、相机之间的外参或相机与 IMU 之间的外参。电脑无需安装 ROS，也无需将录包拆成图片和 CSV。

工作台地址：`https://hessian-matrix.github.io/4P_Calibration/`。首次加载计算引擎需要联网。录包和结果在本机浏览器中处理，不上传到网站。工作台不连接设备录制，也不会把结果自动写回设备。

已有完整 `.bag` 文件？从{ref}`加载引擎 <calibration-engine>`开始。使用 V2.0.0 默认设置录制的数据，请特别注意{ref}`逐路设置曝光与时间戳 <calibration-timing>`。

## 2. 准备标定板

- 将平整的 AprilGrid 固定在光照均匀、不反光的位置。拍摄期间不要移动标定板。
- 记录 Tag family、黑边宽度、行列数和正面 ID 排列。实测单个 Tag 的边长及相邻 Tag 边缘之间的间隙，换算成米。例如，实测 80 mm 应填 `0.080`。间隙填实际距离，不填比例。
- 固定好相机和 IMU，按实际使用的分辨率、裁剪和旋转设置采集。不要单独转动某颗相机来拍摄标定板。

## 3. 录制标定数据

### 在设备网页开始录制

1. 按[首次上电](../getting-started/first-boot.md)连接设备，在可信网络中打开设备预览页，确认四路画面和 IMU 数据持续更新。
2. 在 **录制与保存** 中选择 **ROS bag**，选择 eMMC 或已挂载的 TF 卡，确认剩余空间充足。**不要选择 MP4**，工作台需要同一录包中的图像、曝光信息和 IMU 数据。
3. 点击 **开始录制**。确认状态为录制中，时长和已写入量持续增加，再开始移动整机。

(calibration-capture-technique)=
### 拍摄标定板与移动整机

1. **覆盖画面**：从正对标定板开始，缓慢改变距离和倾角，让标定板依次出现在每路画面的中心、四角和边缘。避免运动模糊及长时间停留在同一姿势。
2. **建立相机间的联系**：让视场有重叠的相机同时拍到同一块标定板。逐对检查这些共同观测能否把所有参与标定的相机连起来，不要求四路同时看到整块板。
3. **联合 IMU 标定**：保持标定板静止，移动整机，绕不同轴旋转并向多个方向平移。只移动标定板、设备不动，无法获得所需的 IMU 运动数据。网页的静置零偏校准仅影响姿态预览，不能替代联合标定。

### 停止录制并复制到电脑

点击 **停止录制** 并等待保存完成。展开录制详情，确认最终结果为 `published_complete`，**数据完整**和**清理完成**均为“是”。根据设备显示的输出路径，用 SCP 或文件传输工具将整个 `.bag` 文件复制到电脑。不要使用 `.partial.bag` 或仍在写入的文件。

图示、存储路径和复制命令见{ref}`网页录制与保存 <web-recording-workflow>`。

(calibration-engine)=
## 4. 加载标定引擎

在电脑上打开工作台，在 **引擎** 页点击 **加载本地计算引擎**。首次加载时浏览器可能自动刷新一次。等待显示“计算组件已加载”，再选择文件。无需安装扩展或关闭浏览器安全防护。

```{figure} ../../image/calibration-engine.png
:alt: 引擎页下方的加载本地计算引擎按钮

加载引擎后，工作台使用电脑的 CPU 处理数据。
```

## 5. 导入与解析 ROS bag

1. 进入 **数据**，将右上角的 **数据格式** 设为 **ROS1 · .bag 文件**。
2. 点击 **选择文件**，或将完整的 `.bag` 拖到文件区。工作台自动解析，不用提前解包。
3. 在 **解析** 中核对话题名称、消息数量与时间范围。需要查看详细信息时，展开 **原始解析结果**。若某路没有消息或时间戳不可用，请先核对录制结果。

```{figure} ../../image/calibration-import.png
:alt: ROS1 数据格式、选择文件按钮和拖放区域

选择 ROS1 格式后，导入从设备复制的原始录包。
```

## 6. 选择相机与 IMU

在 **话题** 页核对每路图像与实物的对应关系。CAM1 至 CAM4 依次对应 `camera0` 至 `camera3`。工作台可能默认勾选所有可用图像和 IMU；请按本次任务调整选择。

| 目标 | 勾选的图像 | 是否勾选 `/imu/data` |
|---|---|---|
| 单相机内参及畸变参数 | 一路 | 否 |
| 多相机内参及相对外参 | 至少两路 | 否 |
| 相机与 IMU 联合标定 | 至少两路 | 是 |

在 **配置 → 求解器** 中核对自动识别的模式。多相机标定还要确认参考相机，其他相机的相对位置和朝向以它为基准。

## 7. 设置标定参数

### 标定板与相机模型

在 **配置 → 标定板** 中填写实测尺寸，按标定板正面逐行核对 ID 和角点方向。界面示意图只用于核对排列，不能作为打印模板。

```{figure} ../../image/calibration-board.png
:alt: 左侧填写 AprilGrid 几何尺寸，右侧核对正面 Tag ID 布局

截图数值是示例。请按实际标定板填写边长、间隙和编号。
```

在 **话题** 中为每路相机选择与镜头及下游软件匹配的模型。Double Sphere 和 Kannala–Brandt 4 的参数不能直接互换。联合 IMU 标定可在 **配置 → 求解器** 选择连续时间四次 B 样条或预积分。

(calibration-timing)=
### V2.0.0 曝光与时间戳设置

**默认的 `official` 图像时间戳估算的是触发时刻，不是曝光中点。** 在 **话题 → 相机高级设置：像素噪声、曝光与时间戳** 中，对每一路选中的相机执行以下操作：

1. 在 **编辑相机** 中选择图像话题，将 **Header 时间含义** 设为 **曝光开始 Trigger**（`trigger`）。不要保留默认的“曝光中点”。
2. 将 **曝光时长来源** 设为 **std_msgs/String 元数据话题**，填入下表同一行的曝光话题。曝光话题是辅助信息，不用作为相机勾选。
3. 切换到下一路相机，重复以上设置，检查编号是否一一对应。

| 图像话题 | 曝光元数据话题 |
|---|---|
| `/camera0/image/compressed` | `/camera0/frame_metadata` |
| `/camera1/image/compressed` | `/camera1/frame_metadata` |
| `/camera2/image/compressed` | `/camera2/frame_metadata` |
| `/camera3/image/compressed` | `/camera3/frame_metadata` |

工作台以触发时间加半个曝光时长估算曝光中点。该估算不能消除触发到实际曝光的硬件延迟。只有确知实际曝光时长固定时，才改选 **固定时长**（单位：秒）。自动曝光时不要用配置值代替每帧曝光时长。仅当输入时间戳本身已表示曝光中点时才选择 `exposure_midpoint`。

## 8. 开始标定

在 **计算监视器** 中点击 **检查设置**，处理提示后点击 **开始标定**。观察各路抽样图像、Tag 和角点数量及求解进度。IMU 数值来自当前录包，不是设备实时读数。计算期间不要刷新或关闭页面。

```{figure} ../../image/calibration-monitor.png
:alt: 计算监视器中的检查设置、开始标定按钮及运行状态区域

图中尚未开始计算。运行后可在此查看各阶段状态与检测速度。
```

## 9. 查看并下载标定结果

在 **结果与外参** 查看停止原因和收敛状态。逐路比较重投影 RMS、P95（像素）、有效点数和剔除点数。即使 RMS 很低，也要检查角点是否覆盖图像边缘，以及估算的相机间距和朝向是否符合实际安装。单相机模式没有相对外参。联合标定还要核对时间偏移的参考时刻、符号和单位，不能把拟合值当作硬件同步精度。

| 在“保存结果”中下载 | 用途 |
|---|---|
| `calibration.yaml` | 标定参数。导入自己的程序前核对相机 ID、图像尺寸、模型和变换方向。平移单位为米，四元数顺序为 `[w, x, y, z]`。 |
| `summary.json` | 查看误差、收敛状态和停止原因。 |
| `extrinsics_3d.html` | 若已生成，在浏览器中查看相机及 IMU 的三维相对位置。 |

在 **配置 → 高级** 中导出当前配置，按需下载诊断和日志。**刷新或关闭页面前请保存所需文件。** 建议将配置、结果与原始录包一起保留。更换镜头、调整安装位置、分辨率或裁剪区域后，重新核对参数，必要时重新标定。

### 在 Python 中读取并使用 `calibration.yaml`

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

## 10. 常见问题

- **导入后找不到图像或 IMU**：确认选择的是已保存完成的原始 `.bag`。导入配置只能恢复设置，仍需选择录包。
- **提示缺少曝光信息**：检查每路话题编号。元数据的 `camera_timestamp_ns` 应匹配该路图像的 `header.stamp`，不是写盘时间。`exposure.status=1` 表示 ISP 估计，`exposure.duration_ns` 应为正数。状态为 `0`、时长为零或缺少对应帧时，请核对录包，必要时重录。详见[时间与曝光字段](../development/data-contracts.md)。
- **检测不到标定板**：检查图像清晰度、Tag family、黑边宽度、ID 和朝向。不要把不同标定板的 ID 拼成一块平面板。
- **提示 `camera observation graph is disconnected`**：部分相机缺少共同观测。补拍能连接不同相机组的重叠区域；两组分别求解成功不能代替四路联合结果。
- **内存不足或求解未收敛**：内存不足时，在 **配置 → 计算** 减少 CPU 工作线程数或选择 **兼容模式 · CPU**。求解未收敛时，先检查标定板覆盖、时间戳和运动是否充分，不要靠放宽时间容差掩盖数据问题。
