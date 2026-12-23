# ROS2 Demo 使用

通过 ROS2 可在自己的应用中订阅四路图像、IMU 和温度。本页介绍启动、参数配置与数据检查；首次运行后，按“快速检查”确认所需话题、图像和接收速率。

```{important}
ROS2 与 non-ROS RTSP 是两条独立使用路径。ROS2 demo 不提供 RTSP；non-ROS `/root/demo` 运行包和 ROS2 `/root/ros2_demo` install 包不要混用目录、头文件或 `.so`。
```

## 功能边界

ROS2 包名为 `robobaton_4p_ros2_demo`；软件版本可查看包内 `VERSION`/`package.xml` 和程序 `--version`。常用程序与配置：

- 节点：`robobaton_sensors_node`
- IMU 频率检查工具：`robobaton_imu_rate_monitor`
- Launch：`launch/robobaton_sensors.launch.py`
- 默认配置：`config/robobaton_sensors.yaml`
- 安装环境脚本：install 根目录的 `robobaton_ros2_env.bash`，用于统一加载 ROS2 underlay、本包 overlay、FastDDS SHM profile 和日志缓冲设置。

可订阅的数据：

- 四路 raw 图像：`sensor_msgs/msg/Image`，编码 `nv12`。
- 四路 compressed 图像：`sensor_msgs/msg/CompressedImage`，JPEG payload；有 compressed 订阅者时才发布。
- 四路 `sensor_msgs/msg/CameraInfo`。
- IMU：`sensor_msgs/msg/Imu`。
- 温度：`sensor_msgs/msg/Temperature`。
- 逐帧 ISP 曝光观测，以及逐样本 IMU 时间信息 JSON，用于查看原始时钟时间及其转换为系统时间的记录。

节点不提供 RTSP，不发布标定参数或 TF。`CameraInfo` 仅含当前宽高，IMU 不提供姿态，FSYNC 不关联图像帧，时间戳不保证曝光与采样同步。

如需标定，请先正常退出 ROS2 节点，再按{ref}`启停说明 <non-ros-autostart>`恢复设备网页预览。按[《4P标定》](calibration-workbench.md)录制 ROS1 bag 并在电脑上处理。

CAM1..CAM4 依次对应软件 cam0..cam3 与 `/robobaton/cam0..3`；见[硬件连接与安全](../getting-started/hardware-and-safety.md#相机接口)。

## Topics

| Topic | 消息类型 | 编码/用途 | QoS |
|---|---|---|---|
| `/robobaton/cam0/image_raw` | `sensor_msgs/msg/Image` | cam0 raw NV12 | Reliable，keep last 8 |
| `/robobaton/cam1/image_raw` | `sensor_msgs/msg/Image` | cam1 raw NV12 | Reliable，keep last 8 |
| `/robobaton/cam2/image_raw` | `sensor_msgs/msg/Image` | cam2 raw NV12 | Reliable，keep last 8 |
| `/robobaton/cam3/image_raw` | `sensor_msgs/msg/Image` | cam3 raw NV12 | Reliable，keep last 8 |
| `/robobaton/cam0/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | cam0 JPEG compressed transport | 跟随 raw QoS，Reliable，keep last 8 |
| `/robobaton/cam1/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | cam1 JPEG compressed transport | 跟随 raw QoS，Reliable，keep last 8 |
| `/robobaton/cam2/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | cam2 JPEG compressed transport | 跟随 raw QoS，Reliable，keep last 8 |
| `/robobaton/cam3/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | cam3 JPEG compressed transport | 跟随 raw QoS，Reliable，keep last 8 |
| `/robobaton/cam0/camera_info` | `sensor_msgs/msg/CameraInfo` | cam0 宽高信息，标定字段为空 | Reliable + Transient Local，keep last 1 |
| `/robobaton/cam1/camera_info` | `sensor_msgs/msg/CameraInfo` | cam1 宽高信息，标定字段为空 | Reliable + Transient Local，keep last 1 |
| `/robobaton/cam2/camera_info` | `sensor_msgs/msg/CameraInfo` | cam2 宽高信息，标定字段为空 | Reliable + Transient Local，keep last 1 |
| `/robobaton/cam3/camera_info` | `sensor_msgs/msg/CameraInfo` | cam3 宽高信息，标定字段为空 | Reliable + Transient Local，keep last 1 |
| `/robobaton/imu/data` | `sensor_msgs/msg/Imu` | ICM-42670-P gyro/accel | `SensorDataQoS`，keep last 100 |
| `/robobaton/imu/temperature` | `sensor_msgs/msg/Temperature` | ICM-42670-P 温度 | `SensorDataQoS`，keep last 10 |
| `/robobaton/cam0..3/exposure` | `std_msgs/msg/String` | `robobaton_exposure_v1` 逐帧 ISP 观测 JSON | Reliable，keep last 8 |
| `/robobaton/imu/timing` | `std_msgs/msg/String` | 每样本 `robobaton_imu_timing_v3` 时间信息 JSON，含原始时钟和系统时间转换记录 | Reliable，keep last 256 |

曝光消息中的 `timestamp_ns` 与该路 Image stamp 一致，默认表示触发时间估计。`exposure.status=1` 是估计，不证明该帧实际生效曝光；`0` 表示不可用。源帧号、源时间和 RAW 查询完成时间仅用于追溯。详见[逐帧曝光观测](../development/data-contracts.md#逐帧曝光观测)。

## 安全部署

ROS2 install 包部署到 `/root/ros2_demo/install`，不改动 non-ROS `/root/demo`。部署必须使用完整 archive checksum 校验传输内容，解包后再用 runtime `abi_manifest.sha256` 校验可执行文件、插件和相关动态库。checksum 或 `abi_manifest.sha256` 失败时不得切换，保留旧 `/root/ros2_demo`。

切换前确认旧 ROS2 节点已退出，保持 `cam-service` 运行；切换时备份旧 `/root/ros2_demo`，失败时按最近备份回滚。完整上传、校验、切换和回滚命令见 [部署、升级与回滚](../development/deployment-and-upgrade.md)。

## 运行

当前镜像开机已启动 non-ROS `sensor_demo`。启动 ROS2 前先等待录制会话完成收尾，再正常退出 non-ROS；IMU-only 节点也不能与其他 IMU 采集应用同时运行。执行：

```bash
cd /root/demo && ./start_sensor_demo.sh stop
```

等待停止命令成功且旧采集进程退出，再执行下文启动命令；停止超时或失败时不要启动 ROS2，不要用第二实例抢占资源。保持 `cam-service` 运行。

X5 板端推荐加载 install 根目录环境脚本。脚本默认加载 `/opt/ros/humble/setup.bash`，再加载本包 overlay，并设置 FastDDS SHM profile 和 `RCUTILS_LOGGING_BUFFERED_STREAM=0`：

```bash
source /root/ros2_demo/install/robobaton_ros2_env.bash
ros2 launch robobaton_4p_ros2_demo robobaton_sensors.launch.py
```

默认 FastDDS profile **仅启用 SHM、禁用内置传输，限同一主机**；下面的订阅检查也在 X5 板端执行，不提供跨电脑 UDP 发现或数据传输。加载 overlay 时会设置 `FASTDDS_DEFAULT_PROFILES_FILE` 与 `FASTRTPS_DEFAULT_PROFILES_FILE`，预先设置其他 profile 变量不会保留。跨机 DDS 需要明确适用的网络 profile 和独立验证，不能按本页默认配置推定可用。

只想运行一次命令时，可以直接执行脚本作为 wrapper：

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic list --no-daemon --include-hidden-topics
```

板端 ROS2 underlay 路径不同时，先设置 `ROBOBATON_ROS_UNDERLAY=/path/to/setup.bash`。确需 POSIX `sh` 时，必须显式提供 install 前缀：

```sh
. /opt/ros/humble/setup.sh
COLCON_CURRENT_PREFIX=/root/ros2_demo/install \
  . /root/ros2_demo/install/setup.sh
```

IMU-only：

```bash
ros2 run robobaton_4p_ros2_demo robobaton_sensors_node --ros-args \
  -p enable_camera:=false -p enable_imu:=true
```

单颗相机诊断：

```bash
ros2 run robobaton_4p_ros2_demo robobaton_sensors_node --ros-args \
  -p enable_camera:=true -p enable_imu:=false -p camera.camera_mask:=1
```

默认联合运行：

```bash
ros2 launch robobaton_4p_ros2_demo robobaton_sensors.launch.py
```

(启动时间戳-selector)=
### 启动时间戳设置

两个键放在 `ros__parameters` 顶层，不在 `camera` 或 `imu` 下：

```yaml
robobaton_sensors_node:
  ros__parameters:
    camera_timestamp_path: official
    imu_timestamp_mode: host
```

V2 仅支持 `camera_timestamp_path: official` 和 `imu_timestamp_mode: host`。两个顶层参数均为启动只读；即使禁用相应传感器，其他值也在硬件启动前拒绝。相机使用触发时间估计，IMU 使用 MONOTONIC 主机时间估计，两者均无已知物理误差上界。见[数据合同](../development/data-contracts.md)。

使用与本 install 包兼容的配套交付系统；升级应用不会升级系统。启动后检查 IMU 数据与最终健康摘要；如报告系统不兼容，保留完整错误并按[兼容性说明](../getting-started/product-and-compatibility.md)核对系统和应用。各时间戳字段见[数据合同](../development/data-contracts.md)。

## 快速检查

查看 graph 时优先绕过可能过期的 daemon：

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic list --no-daemon --include-hidden-topics
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 node list --no-daemon
```

如果必须使用普通 `ros2 topic list`，先在已加载环境下重启 daemon：

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash --restart-daemon
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic list --include-hidden-topics
```

IMU 频率优先用包内 monitor：

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 run robobaton_4p_ros2_demo robobaton_imu_rate_monitor
```

默认订阅 `/robobaton/imu/data`，每秒输出 `ROB2_IMU_RATE ... hz=...`。启动后的第一行可能包含 DDS 匹配和半个统计窗口，判断稳定频率时看后续连续多行。

常用覆盖参数：

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 run robobaton_4p_ros2_demo robobaton_imu_rate_monitor --ros-args \
  -p topic:=/robobaton/imu/data -p report_period_ms:=1000 -p qos_depth:=100
```

raw、compressed 和 CameraInfo 检查：

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic hz /robobaton/cam0/image_raw
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic hz /robobaton/cam0/image_raw/compressed
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic echo /robobaton/cam0/camera_info --once
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic echo /robobaton/imu/temperature --once
/root/ros2_demo/install/robobaton_ros2_env.bash ros2 topic echo /robobaton/cam0/exposure --once
```

FastDDS SHM 和环境变量检查：

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash --check
```

FastDDS SHM profile 为每个 participant 预留 `256 MiB`。节点、monitor 和独立订阅进程各占一份；三个 participant 至少需要 `768 MiB`，另需 DDS 元数据及端口资源。启动前检查 `/dev/shm` 和可用 RAM；订阅进程也须加载同一 SHM profile。

只有在已停止 launch、`ros2 daemon stop` 且确认没有 `robobaton_sensors_node`、`ros2 launch`、`ros2 run` 进程时，才允许清理遗留 FastDDS SHM 文件：

```bash
/root/ros2_demo/install/robobaton_ros2_env.bash --clean-shm
```

`ros2 topic hz` 可用于交互诊断；比较 IMU 频率时优先使用包内 monitor，并保持相同参数和连续统计窗口。

## YAML 参数

| 参数 | 默认值 | 边界/语义 |
|---|---:|---|
| `enable_camera` | `true` | 是否启动相机 publisher。 |
| `enable_imu` | `true` | 是否启动 IMU publisher。 |
| `camera_timestamp_path` | `official` | 唯一支持值，顶层只读启动参数。 |
| `imu_timestamp_mode` | `host` | 唯一支持值，顶层只读启动参数。 |
| `camera.camera_mask` | `15` | bit0..bit3 依次对应 CAM1..CAM4 / 软件 cam0..cam3；只支持单颗或完整四路，不支持 2/3 路。 |
| `camera.fps` | `30` | 支持`25/30/40/50/60fps`；其他值在启动相机前拒绝。 |
| `camera.rotate_degrees` | `0` | 支持 `0/90/180/270`；`180` 只允许 `30fps`，`25/40/50/60fps`拒绝；`0/180` 输出 `1280x1088`，`90/270` 输出 `1088x1280`。 |
| `camera.frame_set_max_skew_ns` | `10000000` | 同一帧组内，各相机触发信号捕获时间允许的最大差值（ns）。该值不表示曝光时长或同步精度。 |
| `camera.frame_set_timeout_ms` | `100` | 帧组等待超时，单位 ms。 |
| `camera.queue_capacity` | `4` | 每路 ROS 发布队列容量，必须大于 0。 |
| `camera.queue_policy` | `block` | 支持 `block`、`drop_newest`；`drop_newest` 不保证完整四帧组。 |
| `camera.publish_camera_info` | `true` | 是否发布 CameraInfo。 |
| `camera.image_encoding` | `nv12` | 当前只支持 `nv12`。 |
| `camera.publish_compressed_image` | `true` | 是否注册 raw 与 compressed image_transport 发布插件。 |
| `camera.compressed_jpeg_quality` | `80` | JPEG quality，范围 `1..100`。 |
| `camera.frame_id_prefix` | `robobaton_cam` | 生成 `robobaton_cam0_optical_frame` 等 frame_id。 |
| `camera.trigger_mode` | `vin_lpwm` | 仅支持 VIN LPWM 硬件触发；其他值拒绝。 |
| `imu.sample_rate_hz` | `800` | 只接受原生 `25/50/100/200/400/800/1600`；其他值明确拒绝。 |
| `imu.buffer_capacity` | `4096` | IMU 缓冲容量，接受 `256..8192` 的 2 次幂。 |
| `imu.fifo_watermark_samples` | `1` | 当前固定为 `1`。 |
| `imu.sample_drop_policy` | `allow_counted` | 无效六轴 payload 策略：`allow_counted` 或 `strict`，不是时间精度策略。 |
| `imu.frame_id` | `robobaton_imu_link` | 消息来源标识；V2 物理轴向尚待确认，见[数据合同](../development/data-contracts.md#imu)。 |
| `imu.publish_temperature` | `true` | 是否发布 `/robobaton/imu/temperature`。 |

默认 monitor 稳定窗口应接近配置的 `800Hz`，相机和 IMU 速率独立。旧 `imu.read_mode` 与旧 FSYNC 关联参数不再支持；当前独立诊断参数为 `imu.fsync_diagnostics`。

启动因权限或系统配置失败时，保留完整错误并核对配套系统与运行权限，不绕过检查或自行修改系统调度设置。正常退出后检查最终 `IMU_RUNTIME_HEALTH`；topic 存在或发送计数不证明 DDS 到达。

`diagnostics.rate_metrics_enabled` 默认关闭：最终 `IMU_RUNTIME_HEALTH` 显示 `imu_published_samples=unavailable imu_publish_count_valid=no`，不把未采集的发布计数当作零。开启时该字段为成功提交发布的 IMU 消息数，`imu_publish_count_valid=yes`；它不是 DDS 接收确认。`published_samples` 是独立的采集端健康计数，不能替代发布端或订阅端计数。

使用 `Ctrl+C`、`SIGINT` 或 `SIGTERM` 正常结束节点，并等待退出和最终健康摘要。正常收尾也不保证 best-effort DDS 送达；发生致命错误时，按失败状态、日志和实际接收载荷判读，不把发送计数当作完整性保证。

## 数据语义

raw `Image` 使用 NV12，允许对齐填充。`Image.step` 给出行跨度；`data.size()` 可能大于紧凑布局的 `width * height * 3 / 2`。订阅端必须按 `step` 和 `data.size()` 处理，不要假设紧凑布局。

compressed topic 是标准 `CompressedImage` JPEG payload，保留原始消息的 `header`。只有存在 `/image_raw/compressed` 订阅者时才发布，可用于不支持 raw NV12 的通用可视化工具。


`header.stamp` 不是消息发布时刻。相机使用系统 realtime 时钟上的触发时间估计；IMU 和 Temperature 将每批读取数据的 MONOTONIC 时间转换到 REALTIME，使输出可使用 Unix 系统时间。系统校时引起的时间回拨会如实保留，不转换为仿真 `/clock`；时间轴相同不代表相机曝光与 IMU 采样已物理同步。

需要分析时间戳时，订阅 `/robobaton/imu/timing`。每条 `robobaton_imu_timing_v3` JSON 包含样本序号、原生 `sample_monotonic_ns`、转换后的 `sample_realtime_ns`，以及转换时观测到的 `bridge_monotonic_ns` / `bridge_realtime_ns`。`bridge_uncertainty_ns` 是时钟观测窗口半宽向上取整，**不是传感器采样时间的物理误差上界**。独立的 RAW 时间不能与 MONOTONIC 直接相减。完整字段及读取注意事项见[数据合同](../development/data-contracts.md#imu)。

`CameraInfo` 只带当前帧宽高，畸变模型和标定矩阵为空。IMU orientation 不可用，消息设置 `orientation_covariance[0] = -1.0`；gyro/accel 协方差不提供已标定的噪声估计。`robobaton_imu_link` 只标识 IMU 消息来源，不能据此推断物理轴向；它不建立到相机、base、optical frame 或其他坐标系的变换。需要这些关系的应用须自行确定并配置适用于实际安装的标定与坐标变换，不能假定已提供 TF 或外参。

`imu.fsync_diagnostics` 为只读 bool 启动参数，默认 `true`，可用 `--ros-args -p imu.fsync_diagnostics:=false` 关闭。六个诊断字段复用 timing v3 topic，不增加帧关联或物理同步承诺。
