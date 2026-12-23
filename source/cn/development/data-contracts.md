# 数据合同

本页记录用户可以依赖的数据格式、字段和时间语义。物理方位、坐标系、外参和硬同步的使用限制分别在相关章节说明。

接口结构与所有权见[API 参考](api-reference.md)，配置和使用步骤见[non-ROS 使用](../usage/non-ros-demo.md)与[ROS2 使用](../usage/ros2-demo.md)。

## 相机图像与 RTSP

| 项目 | 合同 |
|---|---|
| `libsc132.so` / camera callback 原始帧 | NV12；原生 `1280x1088` 或缩放 `640x480`/`720x480`/`1280x720`；旋转 `0/180` 宽高不变，`90/270` 宽高交换 |
| RTSP 对外流 | H.264 默认；支持 H.265 |
| FOV | 相机 A/B 保持水平 `148.4°`/`115.6°`、垂直 `126.6°`/`96.8°`、对角 `193.8°`/`157.2°`。 |
| camera FPS | 默认`30fps`，支持`25fps`、`30fps`、`40fps`、`50fps`和`60fps`；其他值在启动副作用前拒绝 |
| RTSP path | `/PRR` |
| 端口映射 | CAM1..CAM4 依次对应软件 cam0..cam3 与 `554/555/556/557`。 |

`libsc132.so` callback 暴露 NV12 原始帧，RTSP 客户端接收 H.264/H.265 编码流。帧信息包含 `width`、`height`、`stride`、`vstride`、Y/UV 虚拟/物理地址及 size。旋转 `90/270` 会交换宽高；消费端须依每帧元数据与 stride/size 处理对齐，不要假设紧凑 `1280x1088`。

完整 C 结构声明、逐字段解释、NV12 行布局与引用有效期见 {ref}`API 图像输出结构参考 <camera-output-structures>`。

仅支持完整四路或单颗相机诊断，不支持 2/3 路组合；旋转 `180` 仅允许 `30fps`。缩放尺寸是上表的离散集合，不是任意缩放能力。

## Frame Set 字段

| 字段 | 含义 |
|---|---|
| `camera_count` | 当前帧组内的相机数量，完整四目为 `4`。 |
| `group_id` | 帧组序号。 |
| `group_timestamp_ns` | 帧组时间戳，单位 `ns`。 |
| `max_skew_ns` | 帧组内最早和最晚的触发时间估计之差，单位 `ns`。 |
| `items[i].camera_id` | 软件 ID `0..3`，依次对应物理 CAM1..CAM4。 |
| `items[i].frame_id` | 归一化后的帧 ID。 |
| `items[i].timestamp_ns` | 单路帧时间戳，单位 `ns`。 |

`sc132_frame_set_config_t.max_skew_ns` 设置同一帧组允许的最大触发捕获时间差，默认 `10000000 ns（10ms）`。超过此值的帧不会组成一个输出组；该阈值不代表曝光对齐精度。

## Trigger 模式

| 模式 | 当前状态 | 公开合同 |
|---|---|---|
| `vin_lpwm` | 所有相机入口唯一支持的触发 | 时间戳表示触发时刻估计；缺少有效捕获信息即停止，不以到帧时间兜底。 |

V2 相机只使用 `official` 时间戳路径，交付 `CLOCK_REALTIME` Unix 纳秒形式的 LPWM 触发时刻估计；它不是到帧时刻、回调时刻或曝光中点。捕获时间元数据无效或时间戳处理失败时停止采集，不用当前时间兜底。

`SC132_GROUP_TIMING_VALID=0` 与 `SC132_GROUP_UNCERTAINTY_NS=UINT32_MAX` 表示未知物理误差，不代表图像载荷无效，也不证明同步。默认每路先丢弃 30 帧 warmup，不向用户交付；包括关闭 warmup 后的首帧在内，每个交付帧都须有有效时间元数据。

组时间是各路交付时间的最小值；`max_skew_ns` 表示组内触发时间估计跨度，不代表曝光或相机/IMU 对齐精度。non-ROS 诊断、RTSP 输入、保存图像和 ROS2 图像时间戳沿用交付值。时间戳随运行中的系统校时变化并允许回拨。

采集仍按 `max_skew_ns` 和帧号组合帧组，并检查帧超时；录制还须满足所选格式的配置与队列容量要求。时间估计差异、处理错误或负载过高均可能导致丢组或停止，不会因时间戳使用 realtime 而绕过这些检查。

### 逐帧曝光观测

`sc132_frame_info_t.exposure` 保存随帧固定的最新 ISP 曝光观测。`status=1`（ESTIMATED）是估计，不证明传感器在该帧实际应用了此曝光，也没有误差上界。自动曝光收敛或光照突变时，相邻值可能明显变化。观测不可用时，`status=0`（UNAVAILABLE），其余字段全零，不沿用旧值；默认配置下图像继续交付。

| 字段 | 语义 |
|---|---|
| `status` | `0` 不可用（其他曝光字段全零）；`1` 最新 ISP 估计，无精度或实际生效帧保证。 |
| `duration_ns` | SDK 返回的积分秒数转换为 ns，不是主机等待/到帧耗时。 |
| `source_frame_id` / `source_timestamp` | SDK 当前帧标识；timestamp 为 opaque 源值，不当作 RAW 或 realtime。可与 `raw_frame_id` 对照，但不等于已证明参数生效帧。 |
| `observed_raw_ns` | 查询完成时 `CLOCK_MONOTONIC_RAW`，不是曝光起点或终点。 |

bag `/cameraN/frame_metadata` 和 tee `camN/frames.jsonl` 保留 `exposure`。MP4 `exposure.jsonl` 记录相机、原始/归一化帧号、组号、组/逐路交付时间和曝光，也可能包含未编码保存的输入帧；按相机及 `group_timestamp_ns // 1000 * 1000` 对照该路 timestamp CSV，不把源帧号当文件帧索引。ROS2 `/robobaton/camN/exposure`（`std_msgs/msg/String`，Reliable KeepLast(8)）发布 `robobaton_exposure_v1` JSON，含 `camera_id/sequence/frame_id/raw_frame_id/timestamp_ns/exposure`；按相机与 `timestamp_ns` 对照 Image `header.stamp`。校时回拨可能产生相同时间戳，须保留序列与采集边界。JSON 整数须无损解析。

MP4 sidecar 的顶层键为 `camera_id/raw_frame_id/frame_id/group_id/group_timestamp_ns/camera_timestamp_ns/exposure`；逐路交付时间字段名是 `camera_timestamp_ns`，不同于 ROS2 JSON 的 `timestamp_ns`。读取时先判断 `exposure.status`，再取 `duration_ns`；`source_timestamp` 不用于对齐 Unix 时间。

(manual-exposure)=
### 启动时手动曝光配置

non-ROS `sensor_demo` 的 `camera.auto_exposure` 为布尔值、默认 `true`；`camera.exposure_time_us` 为整数微秒值、默认 `2000`，合法输入为 `1..4294967295`。零、负数、小数、溢出、尾随文本或非法布尔值在启动前拒绝。自动模式忽略时长并保持自动曝光策略；手动模式为每路启用相机请求指定曝光时长，并将模拟、sensor digital 和 ISP 增益均固定为 `1x`，用于可重复标定。实际可用范围受 SDK/profile 限制，设置被拒绝即启动失败，不静默回退自动曝光。

库每次 `sc132_start_frame_set()` 启动读取一次 `SC132_AUTO_EXPOSURE=1|0` 和十进制 `SC132_EXPOSURE_TIME_US`，未设置时默认为 `1` / `2000`。`sensor_demo` 始终将 YAML 显式值或默认值写入环境，覆盖继承环境；省略 YAML 键也不会保留环境控制。配置仅在启动时生效，改变后须停止并重启应用。YAML 示例见 {ref}`non-ROS 配置 <non-ros-yaml>`。

手动模式每路丢弃 `3` 帧过渡帧，即使普通 warmup 已关闭。bag `/robobaton/session_config` 的 `auto_exposure` / `exposure_time_us` 记录请求值，不是实测曝光。手动设置不改变时间戳语义、C ABI 或 SONAME。


## IMU

使用 IMU 前，请确保设备运行与当前应用配套的官方系统版本，并按[系统烧录说明](../ops/system-flashing.md)更新系统。仅重建或部署应用不会更新系统，也不能替代所需的系统升级。应用、公开头文件与运行库须成套使用；启动失败时按[故障排查与升级](../ops/fix-and-upgrade.rst)处理，不要混用不同版本的应用和库。

| 项目 | 合同 |
|---|---|
| ABI | 使用成套的公开头文件和运行库；版本与链接要求见[API 参考](api-reference.md)。 |
| 原生 ODR | `25/50/100/200/400/800/1600Hz`，默认 `800Hz`；其他值拒绝，不重采样 |
| FIFO watermark | 固定 `1` |
| 缓冲容量 | `buffer_capacity=4096` 默认；只接受 `256..8192` 的 2 次幂 |
| 无效六轴载荷策略 | `allow-counted` 默认计数后继续；`strict` 遇无效载荷失败；不是时间精度策略 |
| 时间戳 | 应用固定为 `host`，C 配置为 `ICM42670_TIMESTAMP_MODE_HOST=0` |

| 字段 | 单位与语义 |
|---|---|
| `session_generation` / `sample_sequence` | 会话身份及 FIFO 包序号；按序号核对顺序，跨会话不得混用 |
| `sample_monotonic_ns` | `CLOCK_MONOTONIC` 主机时间估计；非 Unix 时间、非物理采样沿实测 |
| `observation_monotonic_ns` | 同一 MONOTONIC 域的主机观测；可与 sample 作差，但不等于实际采样延迟 |
| `estimated_period_ns` | 主机估计周期，不是芯片实测时间戳 |
| `evidence_id` / `burst_flags` | 会话内 burst 身份；位 `1` 为普通成功 burst，位 `2` 为 STOP 尾部 |
| `burst_complete_raw_ns` | 独立 `CLOCK_MONOTONIC_RAW` burst 完成观测；同 burst 可重复，禁止直接与 MONOTONIC 相减 |
| `timestamp_source` | `1=IRQ`、`2=SERVICE`；SERVICE 表示无 IRQ 时的服务观测估计，不伪装为硬件采样沿 |
| `packet_flags` | 低三位分别为 accel/gyro/temperature valid（`1/2/4`） |
| `temperature_c` / `accel_mps2[3]` / `gyro_rps[3]` | 摄氏度、`m/s^2`、`rad/s`；`raw` 保存原始六轴/温度值 |
| `timestamp_mode` | C sample 中为 `0`，JSON/CSV 为 `host` |
| `fifo_tmst` | 普通包为 FIFO 原始低 16 位，FSYNC 标记包为 delta（µs）；零扩展为 u32，不是 Unix 时间 |
| `sample_raw_ns` | `0` |
| `timestamp_uncertainty_ns` | `UINT32_MAX`（未知物理误差） |

### FSYNC 独立诊断

`fsync_diagnostics` 只接受 `0/1`，默认 `1`；non-ROS 在 `imu.fsync_diagnostics: true|false` 或 `--imu-fsync-diagnostics on|off` 配置，ROS2 为启动时只读 bool 参数 `imu_fsync_diagnostics`。切换需正常停止并重启。独立 reader 使用 `--fsync-diagnostics on|off`，`imu_reader_demo` 使用 `--imu-fsync-diagnostics on|off`。

sample 提供六个诊断字段：`fifo_header`、`fsync_flags`、`fsync_sequence`、`fsync_raw_ns`、`fsync_uncertainty_ns`、`fsync_delta_us`。`fifo_header` 保留原始包头；应用应按 `fsync_flags` 判断诊断状态，位值为 `1=ENABLED`、`2=TAGGED`、`4=TIME_VALID`、`8=UNRESOLVED`。FSYNC 标记样本的 `fifo_tmst` 和 `fsync_delta_us` 表示微秒差值，不是绝对采样时间；普通样本的事件序号为零，标记事件的 `fsync_sequence` 在会话内递增。没有有效边沿时间时，`fsync_raw_ns=0`、`fsync_uncertainty_ns=UINT32_MAX`，不得解释为零误差。

`fsync_raw_ns` 是独立 RAW 域边沿诊断，不改写 IMU 时间戳，也不自动关联相机帧。`UNRESOLVED` 表示该事件没有可用的边沿时间，不影响普通采集继续进行。bag／ROS2 timing topic 与 MP4 `imu.csv` 保留六字段，无独立 FSYNC 文件。此诊断不保证逐帧延迟上界、波形修正或 ≤1 ms 物理同步。

### Web 姿态预览输入

`GET /api/v1/info` 返回软件版本 `version` 和当前应用会话标识 `application_session_id`。

`sensor_demo` 的 IMU SSE 使用 **`schema_version: 2`**，不提供 `sample_timestamp_ns` / `host_timestamp_ns` 别名。SSE `session_id` 与 `/api/v1/info.application_session_id` 标识同一应用会话，`source_generation` 标识 IMU 采集会话，`sample_sequence` 为原生样本序号；没有名为 `sequence` 的 SSE 字段。所有 u64 字段用十进制字符串传输，避免 JavaScript 精度损失。

SSE 保留 `sample_realtime_ns`、`sample_monotonic_ns`、`sample_raw_ns`、`observation_monotonic_ns`、`burst_complete_raw_ns`、`estimated_period_ns`、`source_generation`、`evidence_id`、`burst_flags`、`packet_flags`、`timestamp_source`、`fifo_tmst` 和下文列出的时钟转换观测字段。`timestamp_mode` 为 `host`，`timestamp_uncertainty_ns` 为 JSON `null`，表示没有已知的物理时间误差上界；不能跨 RAW/MONOTONIC 直接作差。

三元数组 `attitude_accel_mps2` 和 `attitude_gyro_rps` 只供姿态预览，不改变原始六轴数据、采样率或保存内容。

姿态预览数组经过低通滤波，不代表单次原始样本；默认 800→50Hz 配置下低频群延迟约 64ms。时间戳表示当前输入样本，不补偿滤波延迟。无效输入的姿态数组元素为 JSON `null`；时间不递增、序号重置或大于 100ms 原生样本缺口后，预览重新开始，不合成缺失样本。预览不提供零偏校准、绝对航向或振动整流误差消除保证。

库与独立 reader 不转换 Unix 时间。`IMU_TIMING_SUMMARY` 区分 MONOTONIC 时间戳速率 `timestamp_hz` 和独立采集速率 `acquisition_hz`；后者需 `acquisition_valid=yes` 且至少两个普通 burst。频率不能单独证明精度或完整性。

### 输出侧 realtime 桥接与时间元数据

保存与 ROS2 使用 MONOTONIC 和 REALTIME 的配对观测，将 `sample_monotonic_ns` 转换为 realtime，原生字段不改写；时钟转换失败会导致输出失败。`bridge_uncertainty_ns` 为时钟观测窗口半宽向上取整，不是物理误差上界。输出如实保留墙钟回拨。

bag `/imu/data` 与 ROS2 IMU/Temperature 的 `Header.stamp` 使用显式转换的 realtime。bag `/robobaton/imu/timing`（`std_msgs/String`）及 ROS2 同名 topic（`std_msgs/msg/String`，Reliable KeepLast(256)）逐样本保存 `robobaton_imu_timing_v3` JSON：

- 时钟声明：`sample_clock` 和 `bridge_clock` 为 `CLOCK_MONOTONIC`，`output_clock=CLOCK_REALTIME`，`burst_complete_clock=CLOCK_MONOTONIC_RAW`；
- 身份：`generation`、`sample_sequence`、`evidence_id`、`burst_flags`；
- 时间与来源：`sample_monotonic_ns`、`sample_realtime_ns`、`burst_complete_raw_ns`、`observation_monotonic_ns`、`estimated_period_ns`、`timestamp_source`、`packet_flags`、`timestamp_mode`、`fifo_tmst`、`sample_raw_ns`、`timestamp_uncertainty_ns`；
- 时钟转换观测：`bridge_monotonic_ns`、`bridge_raw_ns`（零）、`bridge_realtime_ns`、`bridge_uncertainty_ns`，记录转换使用的配对时钟值及观测窗口。

MP4 `imu.csv` 同样保留 realtime、原生时间、身份（`session_generation`）、burst、来源、时钟转换观测、温度与原始六轴。FSYNC 诊断不提供触发到相机帧的关联。共同 Unix epoch 不代表物理同步。

JSON 时间戳和序号必须无损读取为整数；epoch 纳秒超过 IEEE-754 安全整数范围，普通 JavaScript `JSON.parse` 会舍入，应使用无损整数解析器。

### STOP、ACK 与最终健康

回调串行调用，sample 借用至返回；不得抛异常或在回调调用 stop/destroy，`user_data` 须存活到 stop 返回。停止期间仍可能收到回调，异步处理线程必须继续接收并排空队列，不能在 stop 返回前关闭队列。`--count N` 只是请求停止的阈值，最终样本数可以超过 N；重复 stop 保留最终诊断。

`icm42670_get_runtime_health` 在 stop 返回错误后仍可查询已取得的终态诊断，不能把失败 stop 的字段清零当健康。接口、字段及集成要求见[API 参考](api-reference.md)。

判断采集是否正常结束时，需同时检查 stop/health 返回值、非零 generation、最终错误、计数和序号，以及实际接收与保存的样本数量。`transport_complete=1` 仅表示停止范围内的数据已完整交付，不能抵消 fatal，也不证明所有物理采样均交付；`unknown_hardware_tail` 表示停止边界处仍有无法核对完整性的物理采样尾部。`allow-counted` 允许计数后继续，不等于零丢样；strict 遇无效载荷失败，不保证物理时间精度。CLI 缺少最终摘要时，无法据此判断是否正常结束。

`accel_mps2` 为 `[X,Y,Z]`。本接口不定义这些轴相对主板或相机的方向与符号，也不提供相应的坐标变换、TF 或外参。

## non-ROS 保存输出

| 输出 | 合同 |
|---|---|
| ROS bag | `sensor_demo --record-bag <absolute .bag>` 保存四路 JPEG 图像、相机参数和 IMU 数据；未完成或异常退出的录制使用显式 `.partial.bag` recovery 文件。 |
| MP4 session | 四路 H.264 MP4、四路 timestamp CSV、扩展 `imu.csv`、输入 `exposure.jsonl`、`camera_params.yaml`、`session_status.json`、`publication_receipt.json`；无 FSYNC 文件。 |
| MP4 路径冲突 | 配置的 final 目录或同名 `.partial` 已存在时，实际输出自动切到同级 `<name>-YYYYMMDDTHHMMSSZ[-NNNN]`；以 `SENSOR_MP4_RESULT path=` 为准。 |
| `.partial` | 保留 recovery namespace；`.partial` MP4 session 可提取排查，但不声明为 complete。 |

MP4 只支持 H.264 与完整四路 mask `0x0f`，不与 bag/frame-skip 同时启用。`cameraN_timestamps.csv` 按 `frame_index` 关联编码帧，保存微秒量化的 realtime 组时间；按相机与组时间对照 exposure 输入观测，不把源 `frame_id` 当编码索引。判断会话文件是否完整，还须核对 `publication_receipt.json` 与四路 MP4/CSV 是否匹配。

bag 消息的 payload 与记录时刻分开：图像及首帧 CameraInfo 的 `header.stamp` 保留相机 realtime 捕获时间；IMU payload 保留 realtime sample stamp。bag record time 是写入时的 `CLOCK_REALTIME`，不是采样时刻；系统回拨时保留真实回拨，不强制非递减。session config 的 `camera_timestamp_domain`、`imu_timestamp_domain`、`record_timestamp_domain` 均为 `"realtime"`。

bag `/robobaton/session_config` 另记录 `camera_timestamp_path: official` 与 `imu_timestamp_mode: host`。

MP4 CSV 索引属于 realtime 系统时间轴，但其精度与逐路原始值的区别如上；容器播放时间仍是相对/名义时间，不是 Unix epoch。编码/容器不能接受的时间回拨会报错并保留不完整文件，不伪造递增时间；持续录制前应先完成系统校时。

bag 与 MP4 分别判断保存完整性；bag complete 不单独证明采集端没有无效 payload。动态 MP4 的 `imu_health_scope=callback_window` 仅覆盖本次录制回调窗口，不能用于判断窗口外的数据是否完整；启动自动会话的 `imu_health_scope=producer_session` 须在应用正常退出后结合最终健康结果判断。应核对有效健康结果、连续序号、接收与保存数量及错误计数，不能只看文件是否可读。停止范围内完整不代表所有物理样本完整，曝光覆盖率另查；见[数据保存](../usage/save-data-guide.md)。

bag 过载只对完整四路组统一保留/丢弃。默认最小间隔 `10` 使用连续 `source_group_order` 而不是 `group_id`；没有满足丢组规则的候选时停止并排空为可读 partial，非零退出。任何丢组均为 `data_complete=false`，丢组策略不能恢复被丢弃的源数据。主动隔组保存要求显式最小间隔 `2`，详见[保存队列说明](../usage/save-data-guide.md)。

`rosbag_info.py --freq` 统计 record time，`--header-freq` 单列已保存消息的 `Header.stamp`；都不能单独证明采集无丢失。采集、接收、保存与回读计数必须分别核对；保存序列连续仍可能遗漏源数据头尾。

## ROS2 topics

| Topic | 消息类型 | 合同 |
|---|---|---|
| `/robobaton/cam0..3/image_raw` | `sensor_msgs/msg/Image` | 四路 raw NV12 图像，`encoding="nv12"`。 |
| `/robobaton/cam0..3/image_raw/compressed` | `sensor_msgs/msg/CompressedImage` | 标准 compressed transport JPEG。 |
| `/robobaton/cam0..3/camera_info` | `sensor_msgs/msg/CameraInfo` | 只包含当前帧宽高；标定字段为空。 |
| `/robobaton/cam0..3/exposure` | `std_msgs/msg/String` | `robobaton_exposure_v1` 随帧冻结的 ISP 曝光观测；`status=1` 是估计，不保证实际生效帧。 |
| `/robobaton/imu/data` | `sensor_msgs/msg/Imu` | ICM-42670-P gyro/accel；orientation 不可用。 |
| `/robobaton/imu/temperature` | `sensor_msgs/msg/Temperature` | ICM-42670-P 温度，复用 IMU sample stamp。 |
| `/robobaton/imu/timing` | `std_msgs/msg/String` | 逐样本 `robobaton_imu_timing_v3`，保留原生时间戳及转换到 realtime 所用的时钟观测。 |

ROS2 QoS：

| 数据 | QoS |
|---|---|
| raw Image | Reliable + KeepLast(8) |
| compressed Image | 跟随 raw publisher，同为 Reliable + KeepLast(8) |
| CameraInfo | Reliable + Transient Local + KeepLast(1) |
| Exposure | Reliable + KeepLast(8) |
| IMU timing | Reliable + KeepLast(256)，随 IMU 开启 |
| IMU | `SensorDataQoS`，keep last 100 |
| Temperature | `SensorDataQoS`，keep last 10 |

ROS2 raw `Image.step` 表示行 stride；`data.size()` 包含 Y/UV buffer 的对齐空间，可能大于紧凑 `width * height * 3 / 2`。订阅端不得按紧凑 NV12 假设直接索引 UV 平面。

ROS2 Header 不是发布时刻。相机使用 realtime 触发时间估计；IMU/Temperature 使用由原生 MONOTONIC 时间转换的 realtime。timing JSON 保留原生 MONOTONIC、独立 RAW、模式、身份及时钟转换观测。时钟回拨如实保留，不转换为仿真 `/clock`；共同 epoch 不代表物理同步。

ROS2不发布RTSP、TF外参、标定或触发—样本关联。一般可视化优先compressed，普通RGB/BGR工具未必直接支持NV12。

## UART

| 项目 | 合同 |
|---|---|
| 默认设备 | `/dev/ttyS1` |
| 可示例切换 | `/dev/ttyS7` 或其他现场设备 |
| 波特率 | `serial_port_demo` 默认 `115200`；DEBUG_UART `921600`。 |
| serial_port_demo 数据格式 | 8N1、raw、无 flow control |
| demo 模式 | `tx`、`rx`、`txrx`、`echo` |
| UART1/UART7 TX/RX 信号逻辑电平 | `3.3V`；DEBUG_UART 为 `1.8V`。 |
| UART1/UART7 供电脚 | 1 号针为 3V3 供电脚，默认不接；未提供额定负载及热插拔规格，不要将其用于外设供电或带电插拔。断电接线，不接适配器 VCC，不反灌。 |

UART1 对应 CN1 GH1.25 4pin 与 `/dev/ttyS1`，UART7 对应 CN2 GH1.25 5pin 与 `/dev/ttyS7`。UART7 的 4 号针为独立 PPS 输入，系统默认启用，不需要复用或切换 RX/TX；PPS 设备节点按系统枚举识别。针号与线序见{ref}`接口接线示意图 <wiring-diagram>`，压接前按实物标识核对方向。DEBUG_UART 非用户串口；默认断电接线，核实 TX/RX/GND、对端电平及共地，不接适配器 VCC，不反灌。见[硬件连接与安全](../getting-started/hardware-and-safety.md#uart)。
