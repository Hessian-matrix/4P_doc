# 数据保存

(web-recording-workflow)=
## 1. 使用网页录制与保存（推荐）

日常录制直接在网页完成：**打开设备首页 → 选择格式和存储 → 开始录制 → 停止并等待收尾 → 核对结果和路径 → 取回数据**。随板预烧录系统已配置 `sensor_demo` 开机自启，不需要先 SSH 登录或重复启动程序。网页与手动启动说明见 [non-ROS Demo 使用](non-ros-demo.md)。

保存的是设备采集的四路相机与同一 IMU 数据，**不是网页屏幕录像，也不会自动下载到电脑**。同一时间只能运行一个 ROS1 bag 或 H.264 MP4 会话。

用于[相机与 IMU 离线标定](calibration-workbench.md)时，选择 ROS1 bag，保留完整文件和各路曝光信息。无需提取图片，也不要选择 MP4。

### 1.1 打开录制卡片

1. 按[首次上电](../getting-started/first-boot.md)连接设备，在电脑浏览器打开 `http://<设备IP>/`。
2. 找到首页的 **“录制与保存”** 卡片。宽屏在四路相机、姿态和遥测旁；窄屏向下滚动即可看到，不需要切换页面。
3. 等待设备实时状态可用。首次录制应为空闲；若已经在录制，先确认当前会话用途，不要直接停止他人的会话。

```{figure} ../_static/images/recording-card.png
:alt: 网页录制与保存卡片：格式、固定保存位置、开始停止查询按钮、时长与已写入量，以及默认折叠的详情入口
:width: 325px
:align: center

录制卡片局部。先设置格式与存储；停止后展开底部“录制详情与使用说明”查看结果和设备路径。
```

仅在可信隔离局域网使用：此页面没有身份认证，能访问设备的人都可以开始或停止录制，不要暴露到公网或不可信网络。录制前先按[系统时间同步](../time-sync/system-time-sync.md)确认系统时间；共同时间轴不等于已证明物理同步。

### 1.2 选择格式和保存位置

在 **“保存格式”** 中按用途选择：

| 格式 | 保存内容 | 适合用途 |
|---|---|---|
| ROS bag | 一个 ROS1 bag v2.0 文件，包含四路 JPEG 图像消息、相机信息、帧元数据和原生 IMU | ROS1 消息工具、后续解包分析；录制本身不依赖安装 ROS |
| MP4 · 四路 H.264 | 一个 session 目录，包含四路 `cameraN.mp4`、时间戳索引、相机参数、原生 IMU CSV、曝光及状态/发布 sidecar | 直接播放四路视频，同时保留配套传感器数据；要求四路 H.264 编码 |

需要直接播放视频时优先选 MP4；选项不可用时先检查页面能力提示，不要把预览正常当成 MP4 条件已满足。MP4 不支持图像隔帧。

在 **“固定保存位置”** 中选择设备端存储：

| 选项 | 固定保存根目录 | 注意事项 |
|---|---|---|
| 运行目录 / eMMC | `/root/demo/save_data` | 固定绝对路径，不随可执行文件位置变化；不是电脑下载目录 |
| TF 卡 | `/mnt/sdcard/recordings` | 必须先按 [TF 卡使用](../getting-started/tf-card.md)确认实际挂载；缺卡或未挂载会失败，不会退回 eMMC |

**重刷前先取回录制文件**：`/root/demo/save_data` 和 CLI/YAML 默认 `/root/demo/save_mp4/` 位于系统分区；保留 `/userdata` 不会保留这两个目录。备份与恢复范围见[配置备份、迁移与恢复默认设置](../ops/backup-and-restore.md)。

选择“运行目录 / eMMC”时，设备分配 bag 文件 `/root/demo/save_data/session-<id>.bag` 或 MP4 会话目录 `/root/demo/save_data/session-<id>`，其中 `<id>` 由设备生成，以详情中的实际输出路径为准。已有数据仍在原目录，不会自动移动或删除。固定目录沿用既有符号链接安全检查，不能用符号链接绕过路径约束。

开始前查看目标盘可用空间。使用 TF 时看网页 TF 卡区域的实时容量，不要用{ref}`上次录制详情 <web-recording-details>`判断；出现容量不足提示时先腾出空间，不要依赖设备自动停录。容量门限和预留规则见第 1.7 节。即使 TF 显示可用，也要等封装完成并[安全弹出](../getting-started/tf-card.md)后再拔卡。

网页不接受自定义路径，YAML `save_data.save_path` 不改写网页固定路径；CLI/YAML 保存路径语义及默认 `/root/demo/save_mp4/` 不变，自定义路径用下文进阶的 CLI/YAML 启动方式。

### 1.3 开始录制并观察

1. 普通录制保持“高级选项”默认值，点击一次 **“开始录制”**，等待设备确认。
2. 确认设备状态进入录制中，观察 **“时长（设备计时）”** 和 **“已写入”**。命令被接受、计时增加或字节增加都不等于最终数据完整。
3. 需要查实际会话、格式/存储、输出路径或丢弃计数时，展开底部详情。录制期间避免同时进行存储压测、大文件复制/下载、解压或数据转换，尽量只保留这一项大吞吐写盘任务。

“已写入”按十进制 MB 显示，达到 `1 GB` 后自动切换为 GB，保留两位小数（`1 MB = 1,000,000 B`，`1 GB = 1,000,000,000 B`）；仅换算显示单位，不改变设备原始字节统计。

状态缺失/过期、命令待确认、结果不确定或设备不允许开始时，控制会禁用。点击 **“查询状态”** 查看实际状态；超时不表示命令未执行，不要盲目重复发送。录制/存储故障报告失败或 partial，源故障仍可能停止采集。

### 1.4 停止、等待收尾并核对结果

1. 对网页创建的会话点击一次 **“停止录制”**。CLI/YAML 启动自动 MP4 则须正常退出应用，见{ref}`启动自动 MP4 <startup-mp4-web-stop>`。等待设备完成保存及 MP4 封装；**不要在收尾期间断电、拔卡或删除输出文件**。
2. 等待停止/封装提示结束，展开 **“录制详情与使用说明”**。
3. 核对 **“最终结果”** 为 `published_complete`，且 **“完整性 / 清理”** 显示 **“数据完整：是 · 清理完成：是”**（API 为 `data_complete=true`、`cleanup_complete=true`）。再按下文核对录制文件。
4. 记下本次 **“会话 ID”** 和 **“输出路径（设备端）”**。路径由设备分配，以最终显示值为准，不要猜测会话名。完整 MP4 是一个目录，bag 是一个 `.bag` 文件。

停止请求被接受、界面不再计时、MP4 可播放或 bag 可读取，均不能单独证明完整。`partial`、`failed`、`aborted`、`.partial` 或清理未完成不能当作完整数据；保留输出与错误信息用于恢复/诊断，未清理完成时不能开始新会话。

网页创建的动态会话无需退出采集进程即可判断最终结果，也会记录 `SENSOR_RECORDING_RESULT`。停录后相机、IMU 和网页预览继续运行，可再开始另一会话。**收起详情、关闭网页、刷新或断网不会停止录制**；重新打开后查询设备状态。刷新会恢复浏览器本地选项默认值并清除姿态预览零偏，不改变设备录制状态。`Esc` 仅退出单路视频放大，不用于停录。

(web-recording-details)=
### 1.5 展开“录制详情与使用说明”后怎么看

点击录制卡片底部的 **“录制详情与使用说明”** 展开；再次点击可收起。这只改变显示，不会开始或停止录制。以下为空闲界面示例，会话 ID 已遮盖；不表示一次录制已成功完成。

```{figure} ../_static/images/recording-details.png
:alt: 设备网页展开后的录制详情，包含八项状态字段和底部四条使用说明；会话 ID 已遮盖
:width: 574px
:align: center

录制详情展开后的真实空闲状态。`0 B`、格式与结果为空、尚未分配路径，以及“数据完整：否”均需结合当前状态理解，不能当作录制失败或磁盘已满的结论。
```

#### 状态字段逐项说明

| 界面字段 | 含义与读法 | 判断边界 |
|---|---|---|
| 可用空间 | 设备返回的可用字节数，单位 `B`；按当前/上一次会话路径所在文件系统查询 | 首次分配路径前可显示初始 `0 B`；不是电脑剩余空间，也不是当前下拉框所选存储的预检结果。切换到 TF 后不能拿上一会话的 eMMC 数值判断 TF 容量 |
| 已丢弃组数 | bag 会话丢弃的图像组数；按组而非单路帧计 | 不是浏览器预览丢帧或 IMU 丢样计数；`0` 不证明整个采集链路无损，仍须核对最终结果与载荷 |
| 已丢弃编码帧数 | MP4 会话时，上一个字段改用此名称，显示四路 H.264 编码帧的合计丢弃数 | 不是四路共同组数，也不是 IMU 计数；不要与 bag 的“组”直接比较。空闲截图尚无 MP4 会话，因此显示“已丢弃组数” |
| 最终结果 | 停录收尾后返回的发布结果；空闲且无结果时为 `—`，活动会话未结束时为“尚未产生最终结果” | 完整发布应为 `published_complete`；`published_partial`、`aborted`、`cleanup_incomplete` 或 bag 的 `published_durability_unproven` 均不能当作完整成功。还须同时检查下方完整性/清理与实际载荷 |
| 会话 ID | 用于区分设备录制会话，并关联状态与 `SENSOR_RECORDING_RESULT` | 初始空闲状态也可能显示 ID，单有数字不表示录制已创建；它不是时间戳，也不同于 bag 数据中的 session UUID。按本次实际值记录，不照抄截图或猜路径 |
| 格式 / 存储 | 设备报告的当前/上一次会话格式与存储；格式值为 `rosbag` 或 `mp4`，无会话时可为 `—` | 不是上方下拉框中准备下一次录制的选项；改下拉框不会迁移已有文件。首次空闲显示“运行目录 / eMMC”不表示已创建输出 |
| 输出路径（设备端） | 设备分配并返回的 bag 文件或 MP4 会话目录；尚无路径时显示“设备尚未分配路径” | 不是电脑路径或下载链接；结束后记下最终值。异常路径/产物只用于恢复诊断，路径存在不证明完整，不要在录制或收尾时删除 |
| 完整性 / 清理 | “数据完整”是录制完整性结果；“清理完成”表示本次录制已完成收尾 | “清理完成：是”不是文件已删除，也不等于数据完整。首次空闲的“否 / 是”表示还没有完整录制结果；录制中也不能据此提前判失败。最终应同时为“是”，清理未完成会阻止新会话 |
| 健康状态范围 | `callback_window` 指网页创建的 MP4 会话，只检查录制窗口内的数据 | 录制由应用启动时，以 MP4 sidecar 的 `imu_health_scope` 和最终结果为准，不用网页字段推断整个应用的采集状态 |

#### 底部四条使用说明

1. **可信局域网与权限**：页面没有登录鉴权，能访问设备的人可控制录制。仅在可信隔离局域网使用，不做公网端口映射或暴露到不可信网络。
2. **固定路径由设备分配**：“运行目录 / eMMC”使用固定绝对目录 `/root/demo/save_data`，不从可执行文件位置推导；TF 仍使用 `/mnt/sdcard/recordings`。网页不能输入自定义路径，也不提供下载按钮；TF 不可用不会退回 eMMC。已有数据不自动迁移或删除，符号链接安全约束不变。
3. **单会话与原生数据**：同一时刻只能录制一个 bag 或 MP4。保存的是原生 IMU 和对应相机数据；网页预览降频、滤波及姿态零偏校准只影响预览，不改变保存数据。MP4 是四路 H.264 文件，不是网页屏幕录像。
4. **断网不停录，停止还需收尾**：关闭网页或断网不会发出停录命令。命令超时先点“查询状态”，不要盲目重发；点击停止后继续等待设备的最终结果，期间不要断电或拔卡。最终完成后再按下一节复制数据。

### 1.6 取回保存的数据

确认会话已停止并完成收尾后，再使用 SSH/SCP 文件传输从设备复制数据；**当前网页没有文件下载按钮**。在文件传输工具中连接设备，打开刚才记录的最终输出路径，将 bag 文件或完整 MP4 session 目录复制到电脑。不要只复制四个 MP4 而丢掉时间戳、IMU、相机参数及其他 sidecar。

也可以在**电脑终端**执行以下示例。先把 `DEVICE_IP` 改为设备地址，并把 `REMOTE_PATH` 改为网页显示的真实最终路径；示例 `session-123` 不是固定会话名：

```bash
DEVICE_IP='<设备IP>'
RECORDINGS="$HOME/recordings"
mkdir -p "$RECORDINGS"

# ROS bag：复制一个文件
REMOTE_PATH='/root/demo/save_data/session-123.bag'
scp "root@${DEVICE_IP}:${REMOTE_PATH}" "$RECORDINGS/"

# MP4：复制整个 session 目录（按实际格式二选一）
REMOTE_PATH='/root/demo/save_data/session-123'
scp -r "root@${DEVICE_IP}:${REMOTE_PATH}" "$RECORDINGS/"
```

TF 录制同样使用详情中的 `/mnt/sdcard/recordings/...` 实际路径。仅在复制并核对数据后再清理已确认的历史会话；录制中不要删除 staging、marker 或目标路径。MP4 离线转 JPEG 见第 6 节，bag 查看与解包见第 8 节。

### 1.7 高级选项与完整性边界

**图像隔帧与丢组间隔**：“高级选项”默认折叠，普通录制无需修改。bag 的图像隔帧默认 `0`（保存每组），最小丢组间隔默认 `10`；显式选择隔帧 `1`（交替保存）时，间隔必须为 `2`。MP4 不支持隔帧。间隔是丢组策略约束，不是持续无丢失保证。隐藏值无效时会自动展开并提示校验错误。

**容量提醒与自动停录**：TF 卡区域在可用空间低于 `256 MiB` 时提醒；目标盘低于 `64 MiB` 不能开始。网页 bag 录制预留 `64 MiB`；实时分片 MP4 在此基础上另计排队和正在写入的码流，不重复预留已封装的视频大小。剩余空间低于预留值时，设备会尝试提前停止并收尾，但这不保证写入成功或数据完整，仍须检查最终结果。

展开或收起高级选项/详情不会停止录制、重置当前选项或零偏，也不打断视频、遥测或姿态预览。保存使用原生 IMU，网页预览降频、滤波和姿态校准不改变保存值。

下面第 2–5、7 节是**部署检查、自定义参数/路径和 CLI/YAML 启动录制的进阶用法**，不是日常网页录制的前置步骤。适用于 `sensor_demo --help` 同时提供 `--record-bag <absolute-path>` 和 `--record-mp4-dir <absolute-directory>` 的完整包。已有开机自启实例时，不要重复启动另一份 `sensor_demo`；需要手动运行时按{ref}`启停与开机自启动 <non-ros-autostart>`正常停止本包实例，保持 `cam-service` 运行。

(startup-mp4-web-stop)=
```{warning} 启动自动 MP4 必须正常退出应用
CLI `--record-mp4-dir` 或 YAML `save_data.save: true` 启动的 MP4 必须在应用正常退出后检查最终 IMU 状态。即使网页显示“停止录制”按钮，也请正常退出应用收尾，不要在网页提前停止这个会话。

需要独立起停时，从网页创建动态 MP4。使用自定义路径的启动自动 MP4，按{ref}`启停操作 <non-ros-autostart>`正常停止应用后，检查 sidecar 的 `imu_health_scope=producer_session`、最终结果和实际载荷。正常退出不保证完整；失败或 partial 不得当作完整数据。
```

网页动态 MP4 的 `imu_health_scope=callback_window` 只覆盖本次录制窗口，不证明窗口外或整个应用运行期间无丢失。启动自动 MP4 在应用退出后检查 `imu_health_scope=producer_session` 的最终结果。开始和停止都可能需要等待，请以设备确认的状态和最终结果为准。支持的帧率是参数范围，不是零丢失保证，负载边界见第 9 节。

写盘积压且无法满足丢组策略时，bag 会停止并保留部分数据。正常退出后仍须等待保存完成；网页动态会话停止时不会关闭传感器采集。

| 模式 | 入口 | 主要输出 | 完整保存判据 |
|---|---|---|---|
| H.264 MP4 | `--record-mp4-dir` | 一个 session 目录 | `SENSOR_MP4_RESULT ... outcome=published_complete data_complete=yes cleanup_complete=yes ... success=yes` |
| ROS1 bag | `--record-bag` | 一个 `.bag` 文件 | `SENSOR_BAG_RESULT ... bag_outcome=published_complete data_complete=yes cleanup_complete=yes ... success=yes` |

启动命令行录制在进程退出时，还须检查退出码为 0 且对应 `SENSOR_*_RESULT` 明确完整。网页动态会话按上面的会话最终结果判断；`.partial`、`data_complete=no` 或相关错误只能作为恢复或诊断数据。

`complete` 表示本次录制产出已发布，不证明所有物理样本或曝光观测均被保存。`allow-counted` 对无效六轴载荷计数后继续；`strict` 遇到即失败。检查会话、丢弃和写入错误；MP4 按 `imu_health_scope` 判断本次窗口或完整应用会话。启动自动会话还须核对最终健康摘要与保存计数、序号连续性及错误计数，具体见下文。`transport_complete` 只反映其报告的数据范围，不证明所有物理采样均已保存。

**时间戳含义**：图像和 metadata 默认使用转换到 realtime 系统时间的触发时间估计。bag `/imu/data` 的 Header 与 MP4 `imu.csv` 的 `sample_realtime_ns` 由 IMU 原生 MONOTONIC 时间转换而来；原生时钟和转换记录见[数据合同](../development/data-contracts.md#imu)。图像 CSV 使用微秒量化的组时间，exposure sidecar 保留逐路输入时间。bag record time 独立读取 realtime；MP4 播放时间为相对时间。录制前先校时；共同 Unix 时间起点不表示物理同步。

bag 和 ROS2 使用 `robobaton_imu_timing_v3`。bag `/robobaton/session_config` 中相机与 IMU 赋时应分别为 `official` 和 `host`。FSYNC 诊断记录在 timing topic 或 IMU CSV，不是独立文件；见[数据合同](../development/data-contracts.md#imu)。

bag `/cameraN/frame_metadata`、tee `camN/frames.jsonl` 和 MP4 `exposure.jsonl` 保存逐帧 `exposure`。`status=1` 是最新 ISP 观测估计，不是已证实的该帧实际曝光；`0` 是不可用，不沿用上一帧。MP4 sidecar 描述输入帧，可能多于实际编码帧，按相机及微秒量化的组触发时间对照 timestamp CSV。字段、关联键与误差边界见[逐帧曝光观测](../development/data-contracts.md#逐帧曝光观测)。

## 2. 进阶：版本与运行包一致性

每次部署都必须复制完整 `demo/` 运行包，不能只替换 `sensor_demo` 或某一个 `.so`。

在开发机上，按{ref}`发布说明 <public-runtime-acceptance>`从配套源码校验公开预编译包；自行构建的包见[源码编译](../development/open-source-build.md)。

在板端进入本次部署目录后验证：

```bash
DEMO_DIR=/root/demo  # 改成实际完整运行包目录
cd ${DEMO_DIR}
sha256sum -c manifest.sha256
cat VERSION
./sensor_demo --version
```

`VERSION`、程序 `--version`、实际加载的 `libsc132`、`libprrtsp`、`libicm42670` 产品版本及 ABI 信息必须属于同一份 V2 包。不要混用系统目录、旧部署或其他工程中的同名动态库。

运行包内的 AArch64 ELF、`runtime-provenance.json` 和 `manifest.sha256` 必须一致；使用时以部署包内实际 `VERSION` 为准，不以文档标题推断版本。

## 3. 板端运行前检查

### 3.1 硬件与进程

当前四路保存路径要求：

- 四颗相机全部连接；
- IMU 数据持续更新，使用与应用兼容的配套交付系统；升级应用不会升级系统；
- `cam-service` 正常运行；
- 同一时刻没有另一个 `cam_demo` 或 `sensor_demo` 占用相机；
- trigger 模式仅为 `vin_lpwm`。

检查：

```bash
pgrep -a cam-service
pgrep -a -f '(^|/)(cam_demo|sensor_demo)( |$)' || true
```

不要用模糊 `killall` 或 `pkill -f` 清理未知进程。若发现另一个相机应用，应先确认其身份和用途，再按该应用自己的退出协议停止。

### 3.2 存储目录

保存路径必须是绝对路径。程序会尝试创建缺失的父目录，但最终路径及父目录必须可写；ROS1 bag 的父目录还不能通过符号链接绕过路径约束：

```bash
mkdir -p /root/data/robobaton
findmnt -T /root/data/robobaton
df -h /root/data/robobaton
df -i /root/data/robobaton
```

开始前为完整录制和收尾预留足够容量，还要考虑临时文件与故障后保留的部分数据；不能只按最终视频大小估算。

保存到 TF 卡时，先按[TF 卡使用](../getting-started/tf-card.md)确认 SD 设备、分区与精确挂载身份；未挂载时不要创建保存目录或启动录制，避免误写 tmpfs 或系统盘。

**避免并行大文件写入**：四目 bag／MP4 会持续写入大量数据。同一时间只选择一种录制格式，尽量让它成为唯一的大吞吐写盘任务，尤其不要向同一介质并行录制、复制／下载大文件、解压、转换数据或运行存储压测。等录制正常停止并完成收尾后，再复制、解包或转换。

减少并行写入能降低带宽竞争和写盘停顿风险，但 JPEG 大小、码率、介质持续写入能力、剩余空间和文件系统状态仍可能造成积压。更换介质或参数后，应检查最终结果和实际保存的数据。bag 积压时仍按整组丢弃规则处理；无法满足最小丢组间隔时停止并保留 partial，不会为继续录制而放宽规则，详见第 7.5 节。

### 3.3 环境与外部工具

优先运行包顶层 launcher；它会设置 `LD_LIBRARY_PATH` 和 `PATH`：

```bash
DEMO_DIR=/root/demo  # 改成实际完整运行包目录
cd ${DEMO_DIR}
. ./env.sh
```

ROS1 bag 保存不依赖 ROS 安装。

MP4 保存要求板端 PATH 中有可执行的 `ffmpeg` 和运行包配套的 `bin/ffprobe`。后者仅满足设备录制需要，不是完整的离线 `ffprobe`：

```bash
command -v ffmpeg
command -v ffprobe
ffmpeg -version | sed -n '1p'
```

任一检查失败时，不要启动 MP4 录制。

板端需要可用的 `python3` 与匹配的 `libstdc++`；配套交付系统提供这些运行依赖，应用包不替代或升级系统。见[镜像组成](../ops/system-flashing.md)。

## 4. 参数与 YAML 优先级

`sensor_demo` 先读取：

```text
${DEMO_DIR:-当前目录}/config/sensor_config.yaml
```

然后解析 CLI；CLI 只覆盖显式提供的字段。默认配置 `save_data.save: false`，不会自动保存。

保存配置结构：

```yaml
save_data:
  save: false
  format: mp4
  save_path: /root/demo/save_mp4/
  skip: false
```

约束：

- `format` 只能是 `rosbag` 或 `mp4`；
- `save_path` 必须是绝对路径；
- `rosbag` 使用 `.bag` 文件路径；
- `mp4` 使用 session 目录路径；
- `skip: true` 仅适用于 ROS1 bag；
- CLI `--record-bag` 与 `--record-mp4-dir` 互斥；
- MP4 只支持 H.264、完整四路 camera mask `0x0f`，不支持 frame skip；
- MP4 final 目录名不能以保留后缀 `.partial` 结尾。

如果长期使用 CLI 管理保存任务，建议保持 YAML 中：

```yaml
save_data:
  save: false
```

这样可避免忘记 YAML 已启用保存而产生意外数据。

## 5. 进阶：CLI/YAML 保存 H.264 MP4 session

### 5.1 前台启动

```bash
DEMO_DIR=/root/demo  # 改成实际完整运行包目录
cd ${DEMO_DIR}
./sensor_demo \
  --fps 30 \
  --codec h264 \
  --sample-rate-hz 800 \
  --print-rate-hz 0 \
  --record-mp4-dir /root/data/robobaton/run_30fps_mp4
```

不要同时添加 `--record-bag` 或 `--record-frame-skip`。

若配置的 final 目录或对应 `.partial` 已存在，程序会选择同级的带 UTC 时间戳目录。必须以最终日志中的：

```text
SENSOR_MP4_RESULT path=<实际路径> configured_path=<配置路径>
```

为准。

### 5.2 YAML 配置启动

在 `config/sensor_config.yaml` 中配置以下参数，再运行 `./sensor_demo`。如有已有实例，须先正常停止。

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

(53-正常停止与验收)=
### 5.3 正常停止并检查文件

停止方式与 ROS1 bag 相同，优先一次 `Ctrl+C`/`SIGINT`，并等待保存收尾。

完整 MP4 session 必须满足：

```text
process exit code = 0
SENSOR_MP4_RESULT ...
outcome=published_complete
data_complete=yes
cleanup_complete=yes
success=yes
```

同时检查：

- 四路 selected/admitted/written 各自相等且四路 written 数量一致、非零；
- `encoded_frames_dropped=0`；
- `imu_samples_admitted == imu_samples_written > 0`；
- 最终健康摘要有效，采集端 `published_samples` 与应用观测样本数相同；
- 最终 `transport_complete=1`，报告的 record/ACK 计数相等，fatal/overflow/invalid/push/evidence/quiesce 错误计数为零，且样本序号连续；这些诊断不证明所有物理采样已保存；
- session 中存在匹配的 `publication_receipt.json`；
- session 目录中不存在 `.publication_incomplete` marker。

典型完整目录：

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

MP4 使用名义播放帧率，`cameraN_timestamps.csv` 按 `frame_index` 关联编码帧和微秒量化 realtime 组时间，不是各路原始纳秒 stamp。按相机与组时间对照 `exposure.jsonl` 输入观测，不能把源 frame_id 直接当文件索引。

`exposure.jsonl` 始终保存输入观测（包括 status=0），可能多于保存编码帧；FSYNC 诊断列保存在 `imu.csv`，不生成独立 sidecar。曝光不可用不单独令默认模式停止或 partial；业务需每帧曝光估计时另查状态与输入/编码对应。

退出码 2、`published_partial`、`.partial` 目录、marker 或 receipt 不匹配都不是完整 session。

(offline-recording-tools)=
## 6. 电脑端准备与 MP4 提取

### 6.1 共用准备：主机、脚本与目录

本节和第 8 节都在**电脑终端**处理第 1.6 节取回的数据，不在正在录制的设备上解包。以下使用 Linux / WSL 的 Bash；MP4 脚本发布输出时需要主机 libc 和文件系统支持 `renameat2(RENAME_NOREPLACE)`。先准备与设备运行包配套的 [non-ROS Demo 源码](../development/open-source-build.md)，保留完整 `scripts/` 目录；`rosbag_extract.py` 会导入同目录的 `rosbag_info.py`。

| 操作 | 主机依赖 |
|---|---|
| 查看 bag、提取 bag、导出下文 JSON 元数据 | Python 3 标准库，无需安装 ROS、`rosbag` Python 包或 PyYAML |
| MP4 转 JPEG | Python 3，加 PATH 中完整的 `ffmpeg` 和 `ffprobe`（含 H.264 解码与 JPEG 编码） |

Ubuntu / Debian 可安装所需主机工具：

```bash
sudo apt-get update
sudo apt-get install -y python3 ffmpeg
```

在同一个终端设置目录。`NON_ROS_ROOT` 是电脑上的源码仓库，`RECORDINGS` 是电脑上的录制数据目录；两者都不是设备端的 `/root/demo`：

```bash
NON_ROS_ROOT="$HOME/RoboBaton_4p_demo"  # 改成实际源码仓库目录
RECORDINGS="$HOME/recordings"          # 改成实际复制目的目录
cd "$NON_ROS_ROOT"
python3 --version
```

以下 `session-123` 均须替换为实际复制的文件/目录名。原始数据只读保留，提取到另一个**尚不存在**的输出目录；不要预先创建 dataset 目录，也不要覆盖上一次结果。开始前检查电脑目标盘空间，计入原件、四路 JPEG 及转换临时目录；JPEG 数据量可能明显大于 MP4。

### 6.2 转换四路 MP4

```bash
SESSION="$RECORDINGS/session-123"
DATASET="$RECORDINGS/session-123_mp4_dataset"
command -v ffmpeg
command -v ffprobe
ffmpeg -version | sed -n '1p'
ffprobe -version | sed -n '1p'

python3 scripts/mp4_extract.py "$SESSION" "$DATASET"
python3 -m json.tool "$DATASET/conversion_summary.json"

# 转换工具不复制曝光文件；需要曝光时单独保留这份原始输入观测
cp -n "$SESSION/exposure.jsonl" "$DATASET/exposure.jsonl"
```

不要加载板端运行包的 `env.sh` 来处理离线数据；包内 `ffprobe` helper 不能替代这里的完整工具。每次 `ffmpeg` / `ffprobe` 调用默认超时 `1800` 秒；确需调整时在提取命令后加 `--tool-timeout-seconds <seconds>`，将占位符替换为秒数。

成功后目录如下；原始 MP4 不会复制到 dataset：

```text
session-123_mp4_dataset/
├── camera0/ ... camera3/              # 每路 <timestamp_ns>.jpg
├── camera0_timestamps.csv ... camera3_timestamps.csv
├── imu.csv
├── camera_params.yaml
├── session_status.json
├── publication_receipt.json          # 源目录有匹配 receipt 时复制
├── conversion_summary.json
└── exposure.jsonl                    # 由上面的 cp 单独复制
```

- JPEG 是 H.264 解码后重新编码的图片，不是 bag 内的原始 JPEG；文件名精确使用该路 timestamp CSV 的整数 `timestamp_ns`，其含义仍是微秒量化的 realtime 组时间，而非逐路原始纳秒时间。
- `cameraN_timestamps.csv` 原样复制，列为 `frame_index,timestamp_ns,key_frame,encoded_bytes`；`frame_index` 从 `0` 连续计数。工具检查索引、MP4 时间标签及解码帧数一一对应，不能只用视频时长乘以 fps 估算张数。
- `imu.csv` 原样复制，保留 `sample_realtime_ns`、原生时钟、会话/样本序号、六轴、温度、时钟转换及 FSYNC 诊断列；不会重采样或改成 bag 提取器的精简 CSV 格式。
- 用 `camera_id` 和 `group_timestamp_ns // 1000 * 1000` 对照曝光与该路 CSV；输入曝光观测可能比实际编码帧多。先检查 `exposure.status` 再使用 `duration_ns`，`status=0` 不是零曝光，`status=1` 也不证明该帧实际生效曝光。

在同一终端按 CSV 的整数时间戳定位每路第一张图片。不要经浮点秒换算文件名。此例只检查四个首帧文件，不检查全程完整性。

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

### 6.3 核对转换结果与恢复边界

检查 `conversion_summary.json` 的 `images_by_camera`、`total_images`、`video_streams` 中的 `decoded_frames` 及各路首末时间，与 CSV 数据行数和源录制结果对照。默认提取四路 `0,1,2,3`；完整数据还应满足四路张数相等且非零，以及第 1.4 / 5.3 节的录制判据。`source_outcome=published_complete`、`source_data_complete=true`、`source_inventory_complete=true` 和 `source_publication_incomplete_marker=false` 是转换器对源发布状态的核对，不能代替 IMU 健康、序号和载荷检查。

已完成收尾且具备所需 sidecar、视频和索引的恢复目录也可尝试转换，须另选输出目录：

```bash
python3 scripts/mp4_extract.py \
  "$RECORDINGS/session-123.partial" \
  "$RECORDINGS/session-123_recovery_dataset"
```

`.partial` 或存在 `.publication_incomplete` marker 的源始终是恢复数据，摘要中的 `source_data_complete=false`，即使源 status 曾写为 complete。缺文件、索引不合法、视频/索引不匹配或 receipt 冲突会报错，不会补造缺失数据。完整源要求 status/receipt 与四路 MP4/CSV 清单精确一致；不要对完整会话用 `--expected-cameras` 选子集，它可能直接被拒绝，也不能用它把部分数据变成完整数据。转换成功不等于录制完整，原始 session 和错误信息仍须保留。

## 7. 进阶：CLI/YAML 保存 ROS1 bag

### 7.1 前台启动

以下示例使用默认 `30fps`；需要 `25/40/50/60fps` 时替换 `--fps`。无论选择哪个帧率，都须检查本次录制的完整性：

```bash
DEMO_DIR=/root/demo  # 改成实际完整运行包目录
cd ${DEMO_DIR}
./sensor_demo \
  --fps 30 \
  --sample-rate-hz 800 \
  --print-rate-hz 0 \
  --record-bag /root/data/robobaton/run_30fps.bag \
  --record-frame-skip 0
```

若允许四路图像每组保存一次、下一组跳过，可使用：

```bash
./sensor_demo \
  --fps 30 \
  --record-bag /root/data/robobaton/run_30fps_skip.bag \
  --record-frame-skip 1 --record-drop-min-interval 2
```

`record-frame-skip=1` 按完整 frame-set 到达的连续序号保存一组、跳过一组，四颗相机共享同一个决策；它不会改变 RTSP 输出帧率。主动隔组保存必须显式配合 `--record-drop-min-interval 2`；默认间隔 10 与隔组保存不兼容，启动时会拒绝冲突配置。

### 7.2 YAML 配置启动

在 `config/sensor_config.yaml` 中配置以下参数，再按下方命令启动。如有已有实例，须先正常停止。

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

然后运行：

```bash
./sensor_demo
```

### 7.3 正常停止

在前台按一次 `Ctrl+C`，或从已确认的控制终端向准确 PID 发送 `SIGINT`/`SIGTERM`：

```bash
SENSOR_DEMO_PID="$(pgrep -xo sensor_demo)"
test -n "$SENSOR_DEMO_PID"
kill -INT "${SENSOR_DEMO_PID}"
```

发送信号后必须等待程序完成保存并输出最终结果。不要立即发送 `SIGKILL`，也不要在未看到最终结果前关闭电源。

(74-结果验收)=
### 7.4 检查 bag 文件与完整性

完整 bag 应同时满足：

```text
process exit code = 0
SENSOR_BAG_RESULT ...
bag_outcome=published_complete
data_complete=yes
cleanup_complete=yes
success=yes
```

并检查：

- `image_frames_by_camera=cam0:N,cam1:N,cam2:N,cam3:N` 四路相等且 `N > 0`；
- 正常退出后保留最终 `IMU_RUNTIME_HEALTH`；有失败诊断时也应保留。检查状态、非零 `generation`、采集/观测/录制接收/写入计数，并与实际消息数对照；
- 核对样本序号连续性、无效 payload、overflow、fatal/push/evidence/quiesce 错误，以及 `transport_complete` 和报告的 record/ACK 计数。健康摘要不能代替实际载荷检查。MONOTONIC 与 RAW 不可直接相减，realtime 允许校时回拨，不应人为改成递增值。
- 最终路径来自 `SENSOR_BAG_RESULT path=`，不要只依赖配置路径猜测。

非零退出、`published_partial`、`.partial.bag` 或 quarantine 都不是正式完整数据，但应保留用于诊断，不要自动覆盖或删除。

### 7.5 队列与写盘诊断

**积压时会怎样**：bag 按四路完整帧组丢弃，不单独丢掉某一路。默认 `--record-drop-min-interval 10`（YAML：`save_data.drop_min_interval`）要求任意两次录制丢组至少相距 10 个到达序号。积压时若无法满足此间隔，录制会停止，保存已接收数据，输出 `*.partial.bag`、记录原因并以非零退出；不会放宽间隔继续丢。任何丢弃或拒收都不能视为完整录制。该规则不覆盖采集源、硬件或 IMU 丢样，也不保证高负载下持续达到目标帧率。

**查看积压情况**：`SENSOR_BAG_RESULT` 的 `frame_queue_*`、`encoded_queue_*`、`imu_queue_*` 给出容量、峰值、满队列停留时间及拒收；`encoded_queue_oldest_evicted_*` 统计为接收新帧组而丢弃的旧完整组。

每路 `/cameraN/frame_metadata` 的 `source_group_order` 是从 `0` 开始的录制 frame-set 到达序号，用于比较四路保留组和计算丢组间隔；源 `group_id` 保留原值，不能用其跳号扩大间隔。`/robobaton/session_config` 记录 `drop_policy_min_group_interval`；`/robobaton/session_status` 记录 `drop_policy_stopped`、`drop_policy_stop_group_order`、`drop_policy_dropped_groups`、`drop_policy_min_observed_interval`（少于两次丢组为 `0`）和 `error`。策略停止时，终止序号是已录制范围的排他上界，不计为合法丢组。

丢弃以四路整组为单位，并标记 `data_complete=false`。即使文件可读或可播放，也不能把不完整的结果当作完整录制。

`chunk_*`、`record_*` 延迟包含应用缓冲与写入耗时，不能直接等同于设备介质延迟。`dirty_kb`／`writeback_kb` 来自系统 `/proc/meminfo`；`diskstats_*_delta` 聚合 `/proc/diskstats` 全部行，可能同时包含整盘与分区重复统计，不是本次保存文件或单一挂载设备的 I/O。不要由聚合 `io_time` 推导磁盘 busy 百分比；结合实际挂载设备、最终健康摘要和回读载荷定位。


## 8. 查看和解包 ROS1 bag

### 8.1 先查包与消息数

先完成{ref}`电脑端准备 <offline-recording-tools>`，在源码仓库根目录的同一个终端执行：

```bash
BAG="$RECORDINGS/session-123.bag"
DATASET="$RECORDINGS/session-123_bag_dataset"
python3 scripts/rosbag_info.py "$BAG"
python3 scripts/rosbag_info.py --yaml --header-freq "$BAG"
```

普通输出给出路径、bag 版本、起止记录时间、时长、大小、消息总数、类型以及每个 topic 的数量；YAML 便于后续读取。应核对以下 topic，而不是只看文件大小：

| Topic | 内容与核对重点 |
|---|---|
| `/camera0/image/compressed` … `/camera3/image/compressed` | 四路 JPEG；消息数相等且非零，并与录制结果逐路比较 |
| `/cameraN/camera_info` | 每路相机信息；须四路齐全，不用它的消息数当帧数 |
| `/cameraN/frame_metadata` | 逐帧源序号、分组和曝光观测；与对应相机图像核对 |
| `/imu/data` | 原始六轴的 `sensor_msgs/Imu`，数量非零并与录制接收/写入计数核对 |
| `/robobaton/imu/timing` | 逐样本原生时钟、realtime 转换与序号/FSYNC 诊断 |
| `/robobaton/session_config`、`/robobaton/session_status` | 本次配置及录制结束状态；保留用于完整性判断 |

`--header-freq` 隐含 `--freq` 并读取完整 bag。YAML 的 `frequency` 是 bag index **record time** 相邻间隔中位数的倒数（`frequency_basis` 明示基准）；批量写入可使它远高于采样率，不表示 IMU 超速或损坏。`header_frequency` 另用 `sensor_msgs/Imu`、`CompressedImage`、`CameraInfo` 的 `Header.stamp`；同一 topic 的所有 connection 必须类型与 MD5 一致。其他类型、混合 schema、不足两条或中位周期非正时无该值。频率在时间戳排序后计算，不能用来检查原发布顺序、证明无丢样或物理同步；起止记录时间也不是采样边界。

若只需在**设备端**查包，停止保存后可用运行包附带的纯 Python 工具，无需传回源码：

```bash
DEMO_DIR=/root/demo  # 改成实际完整运行包目录
cd "$DEMO_DIR"
python3 bin/rosbag_info.py /root/demo/save_data/session-123.bag
```

把路径换成实际最终路径；设备端命令不与电脑端终端混用。该工具需要可用的 `/usr/bin/python3`，也不依赖 ROS。

### 8.2 提取四目 JPEG、IMU 和相机信息

回到**电脑端源码仓库根目录**，沿用 8.1 的 `BAG`、`DATASET`：

```bash
python3 scripts/rosbag_extract.py "$BAG" "$DATASET"
python3 -m json.tool "$DATASET/conversion_summary.json"
head -n 3 "$DATASET/imu.csv"
```

```text
session-123_bag_dataset/
├── camera0/ ... camera3/       # 每路 <Header.stamp 纳秒整数>.jpg
├── imu.csv
├── camera_params.yaml
└── conversion_summary.json
```

- JPEG 是 bag 内已有压缩载荷直接写出，不重新编码。文件名来自该消息 `Header.stamp`，不是 bag record time。某路重复时间戳时附加 `_<sequence>`；时间戳与 sequence 都重复则失败，不覆盖已有图像。序号与原始顺序仍应对照 bag/metadata，不能只按文件名排序判断连续性。
- `imu.csv` 的 `timestamp_ns,sequence,frame_id` 来自 `/imu/data` Header，后接姿态、角速度、线加速度及各自协方差；角速度单位 `rad/s`，加速度单位 `m/s²`。姿态不可用，不能把 orientation 列当成已解算姿态。它**不包含**扩展 timing、温度或 FSYNC 列；这些时间诊断须另导出 `/robobaton/imu/timing`，不要与 MP4 原生 `imu.csv` 混为一种格式。
- `camera_params.yaml` 来自各路 `CameraInfo`，保留消息提供的尺寸和矩阵；文件存在不表示已有有效标定，不会自动估计内外参。
- `conversion_summary.json` 的 `image_messages_by_camera`、`imu_messages` 应分别等于 info 的对应 topic 消息数，四路图像数还应相等且非零。检查 `duplicate_image_timestamps`；`ignored_messages` 包含未提取的 metadata/timing/session 消息，不代表这些消息丢失或损坏。

提取器默认要求四路图像及 CameraInfo，但**不会据此证明源录制完整，也不会要求 IMU 数量非零或自动检查最终状态**。它不输出图像 timestamp CSV、曝光或 timing sidecar；需要这些元数据时继续下一步，并保留原始 bag。

### 8.3 导出时间戳、曝光与会话 JSON 元数据

以下在同一个电脑终端直接运行，复用正式脚本的 bag 读取器，不需要 ROS。它把 `std_msgs/String` 中的 JSON 逐条写入新建的 `metadata/`，外层同时保留独立的 bag `record_time_ns`，内层 `data` 保留原消息字段及整数精度：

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
output.mkdir()  # 已存在则停止，避免覆盖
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

输出为四个 `cameraN_frame_metadata.jsonl`、`imu_timing.jsonl`、`session_config.jsonl` 和 `session_status.jsonl`。空文件表示对应 topic 没有导出的消息，不能当作元数据齐全。命令报错时可能留下部分导出，不能当作成功；重试时换新的 metadata 目录。

bag metadata 中的 `data.camera_id` 指定相机，`data.camera_timestamp_ns` 对应图像 Header 时间/文件名，`data.sequence` 对应图像 Header 序号及重复时间戳时的文件名后缀。用 `data.source_group_order` 比较四路保留组及丢组间隔，不把源 `frame_id` 当文件索引，也不要用外层 `record_time_ns` 替代采集时间。读取 `data.exposure.status` 后再解释曝光。IMU timing 的 `data.generation/data.sample_sequence` 用于区分会话和顺序，`data.sample_realtime_ns` 对照 `/imu/data` Header（即提取后 IMU CSV 的 `timestamp_ns`）；保留原生 MONOTONIC、独立 RAW 和桥接观测，不跨时钟域直接相减。字段与关联边界见[数据合同](../development/data-contracts.md)。

### 8.4 完整性与恢复边界

上述工具只支持**未压缩、索引已完成的 ROS1 bag v2.0**；缺索引或截断文件不能直接提取。已经封口且可读的 `.partial.bag` 可换一个全新 dataset 目录尝试恢复分析，但可读、提取成功、四路计数相等都不能把它升级为完整数据。解包摘要没有源完整性承诺；完整录制须结合第 1.4 / 7.4 节的最终结果、session status、IMU 健康及实际消息/序号核对。不要只改后缀，也不要为让检查通过而删掉缺路或错误信息。

(persistence-fps-boundary)=

(9-帧率与压力边界)=
## 9. 帧率、负载与保存完整性

两种模式均可配置 `25/30/40/50/60fps`。选择帧率时，还需考虑编码、预览与存储负载；支持该参数不等于能在任意负载下完整保存：

- H.264 MP4 的完整性受编码、存储和 IMU 最终健康状态约束；高负载或源端错误可能得到 `published_partial`，即使四路 MP4 均可播放。
- ROS1 bag 保存 JPEG 图像，CPU、编码吞吐、存储及 RTSP 预览负载均影响丢帧；不能承诺某个帧率以下必定 complete，或高帧率只有少量丢失。
- 改变 fps、IMU ODR、尺寸、介质或运行负载后，须分别核对持续四路速率、最终健康、IMU timing/时钟元数据及实际载荷；曝光覆盖率与容器完整性分别判断。

## 10. 常见问题

### 同时配置 bag 和 MP4

程序会在启动硬件前拒绝：

```text
--record-bag and --record-mp4-dir are mutually exclusive
```

选择一种模式后重试。

### MP4 启动时报 ffmpeg/ffprobe 错误

确认从完整运行包顶层 launcher 启动，或先执行 `. ./env.sh`。板端必须有完整 `ffmpeg`；包内只提供录制所需的 ffprobe helper。

### 输出变成 `.partial` 或退出码为 2

表示已保留恢复数据，但完整性检查未通过。保留日志、session status、receipt/marker 和数据；重命名不会恢复完整性。

### RTSP handle 三次 close 仍失败

程序会以退出码 `1` 终止，该次数据仅作恢复数据。保留完整错误，检查 `cam-service` 与相机应用状态；确认旧采集应用已退出、服务正常后，再启动下一次任务。不要停止 `cam-service` 或反复启动新实例来规避错误。

### 存储空间或 inode 不足

停止新的保存任务，保留当前 partial/quarantine，扩容或清理经确认的历史数据。不要在 recorder 运行中删除 staging、marker 或目标路径。

### 退出后没有最终结果行

把该次运行视为失败或未证明完整。保存完整 stdout/stderr、退出码、进程和服务状态。
