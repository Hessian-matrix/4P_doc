# 数据合同

本页记录用户可以依赖的数据格式、字段和时间语义。未公开的物理方位、坐标系、外参和硬同步能力均明确列为限制，不在文档中伪造。

## 相机图像与 RTSP

| 项目 | 合同 |
|---|---|
| `libsc132.so` / camera callback 原始帧 | NV12；native `1280x1088` 或 VSE/Nano2D 整幅缩放 `640x480`/`720x480`/`1280x720`；旋转 `0/180` 宽高不变，`90/270` 宽高交换一次 |
| RTSP 对外流 | H.264 默认；支持 H.265 |
| FOV | A 形态：水平 `148.4°`、垂直 `126.6°`、对角 `193.8°`；B 形态：水平 `115.6°`、垂直 `96.8°`、对角 `157.2°` |
| camera FPS | 默认`30fps`，支持`25fps`、`30fps`、`40fps`、`50fps`和`60fps`；其他值在启动副作用前拒绝 |
| RTSP path | `/PRR` |
| 端口映射 | CAM1/CAM2/CAM3/CAM4 -> cam0/cam1/cam2/cam3 -> `554/555/556/557` |

`libsc132.so` 的 callback 暴露 NV12 原始帧；RTSP 客户端接收 H.264/H.265 编码流，RTSP 不直接承载 NV12 原始帧。帧信息包含 `width`、`height`、`stride`、`vstride`、Y/UV 虚拟地址、Y/UV 物理地址和 Y/UV size。旋转 `90/270` 会交换对外宽高，输出画布可为 `640x480`/`720x480`/`1280x720`，消费端必须读取每帧元数据，不能固定假设 `1280x1088`。NV12 消费端也不得假设 buffer 一定紧凑；应使用 `stride`、`vstride` 和 size 字段处理对齐。A/B 是仅 FOV 不同的产品形态版本，按产品标识选择对应 FOV。

缩放先使用 VSE channel 0 的合法降采样，再由 Nano2D 完成剩余缩放和旋转，不改变 FOV；原生 `90` 度输出不重复交换宽高。

## Frame Set 字段

| 字段 | 含义 |
|---|---|
| `camera_count` | 当前帧组内的相机数量，完整四目为 `4`。 |
| `group_id` | 帧组序号。 |
| `group_timestamp_ns` | 帧组时间戳，单位 `ns`。 |
| `max_skew_ns` | 当前帧组实际观测到的最大 timestamp skew，单位 `ns`。 |
| `items[i].camera_id` | 软件 camera ID，范围 `0..3`；物理丝印映射为 CAM1 -> cam0、CAM2 -> cam1、CAM3 -> cam2、CAM4 -> cam3。 |
| `items[i].frame_id` | 归一化后的帧 ID。 |
| `items[i].timestamp_ns` | 单路帧时间戳，单位 `ns`。 |

`sc132_frame_set_config_t.max_skew_ns` 才是配组放行上限；默认值为 `10000000 ns（10ms）`，用于覆盖四路曝光时间差。

## Trigger 模式

| 模式 | 支持状态 | 公开合同 |
|---|---|---|
| `software_gpio` | 唯一支持的模式 | 默认模式，使用 GPIO417 软件触发；其他值在访问硬件前被拒绝，无别名或回退。 |

不要放宽 `max_skew_ns` 或 timeout 来掩盖配组失败。出现 skew/timeout 或输出不足时，按 [故障排查](../troubleshooting.md) 检查配置与运行负载。

在 `software_gpio` 模式下，demo 对外诊断的 `camera_ts_ns` 和 RTSP PTS 会映射到启动时冻结 offset 对应的 `system_realtime` epoch。底层 C API 头文件中的 `timestamp_ns` 不保证与墙上时钟同域；不要把 demo 打印时间和底层原始时间域混写。

## IMU

| 项目 | 合同 |
|---|---|
| 设备路径 | `/dev/spidev2.0` |
| SPI mode/speed | mode `0`，`4 MHz` |
| DRDY | GPIO395 |
| 读取模式 | sensor timestamp FIFO |
| FIFO watermark | `1` |
| ODR | `25/50/100/200/500/1000/2000Hz`，默认`1000Hz` |
| 不使用 | GPIO397、FSYNC、`icm42688_pulse_fsync()` |

字段语义：

| 字段 | 单位/语义 |
|---|---|
| `sample_sequence` / demo `sample_seq` | IMU 样本序号。 |
| `temperature_c` / demo `temp_c` | 摄氏度。 |
| `accel_mps2` | `m/s^2`。 |
| `gyro_rps` | `rad/s`。 |
| `host_timestamp_ns` | GPIO395 DRDY 边沿锚点；底层为 `CLOCK_MONOTONIC_RAW` 域。 |
| `sample_timestamp_ns` | FIFO TMST 映射得到的逐 sample 时间戳；底层为 `CLOCK_MONOTONIC_RAW` 域。 |
| demo `ts_ns` | 由冻结 `CLOCK_REALTIME - CLOCK_MONOTONIC_RAW` offset 映射到 `system_realtime` epoch 的 sample 时间戳。 |

IMU 是独立连续采样路径。当前公开交付不提供相机/IMU 硬同步、公开 TF 外参或公开标定。

GPIO 的 `CLOCK_MONOTONIC` 事件通过前后夹取读时与不确定度检查桥接到 `CLOCK_MONOTONIC_RAW`；不满足时序或精度要求的样本不能作为有效结果。若报告丢样或样本序号断续，检查 `SENSOR_IMU_RESULT`、样本序号和成功停止后的 runtime health，保留配置与错误信息，见 [故障排查](../troubleshooting.md)；health 快照的读取条件见 [API 参考](api-reference.md)。

IMU 加速度 `accel_mps2` 按 `[X, Y, Z]` 顺序输出，符号以 [硬件连接与安全](../getting-started/hardware-and-safety.md#uart) 中当前板卡顶视图为物理参考：设备静止且水平放置时，`accel_mps2` 约为 `[0, 0, -9.8] m/s^2`；向图片左侧加速时 X 为负；向图片顶部/产品前方加速时 Y 为负。该说明不定义 IMU 到相机、base、optical frame 或其他坐标系的关系，也不提供 TF 或外参。

## non-ROS 保存输出

| 输出 | 合同 |
|---|---|
| ROS bag | `sensor_demo --record-bag <absolute .bag>` 保存四路 JPEG 图像、相机参数和 IMU 数据；不完整压力/异常运行使用显式 `.partial.bag` recovery 文件。 |
| MP4 session | `sensor_demo --record-mp4-dir <absolute directory>` 保存四路 H.264 MP4、四路 timestamp CSV、`imu.csv`、`camera_params.yaml`、`session_status.json` 和 `publication_receipt.json`。 |
| MP4 路径冲突 | 配置的 final 目录或同名 `.partial` 已存在时，实际输出自动切到同级 `<name>-YYYYMMDDTHHMMSSZ[-NNNN]`；以 `SENSOR_MP4_RESULT path=` 为准。 |
| `.partial` | 保留 recovery namespace；`.partial` MP4 session 可提取排查，但不声明为 complete。 |

MP4 模式只支持 H.264 和完整四路 camera mask `0x0f`，不能与 bag 保存或 frame-skip 同时启用。MP4 文件的帧时序是容器名义 timing；精确纳秒相机时间戳以同 session 的 `cameraN_timestamps.csv` 为准，按 `frame_index` 与 MP4 metadata 对齐。`published_complete` 源必须带有匹配的 `publication_receipt.json`，并且四路 MP4/index inventory 完整。

## ROS2 topics

| Topic | 消息类型 | 合同 |
|---|---|---|
| `/robobaton/cam0..3/image_raw` | `sensor_msgs/msg/Image` | 四路 raw NV12 图像，`encoding="nv12"`。 |
| `/robobaton/cam0..3/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | 标准 compressed transport JPEG；当前插件使用 X5 media codec 硬件 JPEG 编码。 |
| `/robobaton/cam0..3/camera_info` | `sensor_msgs/msg/CameraInfo` | 只包含当前帧宽高；标定字段为空。 |
| `/robobaton/imu/data` | `sensor_msgs/msg/Imu` | ICM-42688 gyro/accel；orientation 不可用。 |
| `/robobaton/imu/temperature` | `sensor_msgs/msg/Temperature` | ICM-42688 温度，复用 IMU sample stamp。 |

ROS2 QoS：

| 数据 | QoS |
|---|---|
| raw Image | Reliable + KeepLast(8) |
| compressed Image | 跟随 raw publisher，同为 Reliable + KeepLast(8) |
| CameraInfo | Reliable + Transient Local + KeepLast(1) |
| IMU | `SensorDataQoS`，keep last 100 |
| Temperature | `SensorDataQoS`，keep last 10 |

ROS2 raw `Image.step` 使用底层 DMA buffer 的 stride；`data.size()` 使用底层 Y/UV buffer size，可能大于紧凑 `width * height * 3 / 2`。订阅端不得按紧凑 NV12 假设直接索引 UV 平面。

ROS2 `header.stamp` 不是发布时刻。节点启动时冻结 `CLOCK_REALTIME - CLOCK_MONOTONIC_RAW` offset，并把 `software_gpio` 相机 SC132 raw timestamp 映射到 system realtime/ROS stamp。IMU `sample_timestamp_ns` 会通过同一个冻结 offset 映射到 system realtime/ROS 时间戳；IMU 不使用 `host_timestamp_ns` 作为消息时间。

`system_realtime`/墙上时钟映射不证明真实 UTC 准确度；采集前应确认同步源和状态，见 [时间同步](../time-sync/system-time-sync.md)。

ROS2 当前不发布 RTSP、TF 外参或标定；相机/IMU 硬同步仍不提供。需要通用可视化时优先订阅 `/image_raw/compressed`，不要假设 raw NV12 可被普通 RGB/BGR 工具直接显示。

## UART

| 项目 | 合同 |
|---|---|
| 默认设备 | `/dev/ttyS1` |
| 可示例切换 | `/dev/ttyS7` 或其他现场设备 |
| 波特率 | `serial_port_demo` 默认 `115200`；DEBUG_UART 控制台使用 `921600` |
| serial_port_demo 数据格式 | 8N1、raw、无 flow control |
| demo 模式 | `tx`、`rx`、`txrx`、`echo` |
| UART1/UART7 TX/RX 信号逻辑电平 | `3.3V` |
| UART1/UART7 3.3V 供电脚 | 两个供电脚共享 `VCC3V3_SYS`；支持输入/输出和外设供电；正式产品限制为合计 `500 mA`，支持热插拔 |
| V1 交付边界 | UART1/UART7 普通 3.3V 硬件通信已通过 V1 验收；`serial_port_demo` 是公开用户示例；DEBUG_UART 为 1.8V；PPS 模式另占用 UART7 RX 并释放 UART7 TX GPIO/IO |

UART1/UART7 为 `3.3V` 用户可编程 UART，分别对应 `/dev/ttyS1` 和 `/dev/ttyS7`，连接器为 GH1.25-4P；`serial_port_demo` 只适用于普通 UART 模式。PPS 模式通过 [PPS 同步](../time-sync/pps-sync.md) 占用 UART7 RX，固定注册 `/dev/pps2`，并把 UART7 TX 释放为 GPIO/IO；PPS 模式下不要运行 `serial_port_demo`。DEBUG_UART 是 `1.8V` 系统调试 UART，连接器为 GH1.25-3P，不支持 `serial_port_demo`。接口位置、电平和供电边界见 [硬件连接与安全](../getting-started/hardware-and-safety.md#uart)。

连接时板端 TX 接对端 RX，板端 RX 接对端 TX，并始终共地。DEBUG_UART 只能接 `1.8V` 逻辑；UART1/UART7 使用 `3.3V` 逻辑。UART1/UART7 的 `3V3` 脚支持输入/输出并可为外设供电，两个接口共享合计 `500 mA` 限制并支持热插拔；超过合计限制时使用独立电源并保持共地，且不得反向灌入板端 3.3V 电源轨。
