# 数据保存

## 1. 适用范围

本文说明如何使用 non-ROS `sensor_demo` 保存以下两类数据：

1. ROS1 bag v2.0：四路同步图像、相机信息、帧元数据和独立 IMU；
2. H.264 MP4 session：四路 MP4、逐帧精确时间戳索引、相机参数、独立 IMU、session status 和 publication receipt。

本文适用于 `sensor_demo --help` 同时包含以下参数的运行包：

```text
--record-bag <absolute-path>
--record-mp4-dir <absolute-directory>
```

ROS1 bag 与 MP4 是两种互斥的保存模式，当前不能在同一个进程中同时开启。

推荐优先使用 H.264 MP4 保存：四路 `cameraN.mp4` 可直接播放；ROS1 bag 适合需要原始消息流或后续解包分析的场景。支持某个帧率不代表该次运行已完整保存，完整性须按实际结果判定，四路高帧率吞吐限制见第 9 节；两种模式的启动与验收分别见第 5/7 节。

| 模式 | 入口 | 主要输出 | 完整保存判据 |
|---|---|---|---|
| H.264 MP4 | `--record-mp4-dir` | 一个 session 目录 | `SENSOR_MP4_RESULT ... outcome=published_complete data_complete=yes cleanup_complete=yes ... success=yes` |
| ROS1 bag | `--record-bag` | 一个 `.bag` 文件 | `SENSOR_BAG_RESULT ... bag_outcome=published_complete data_complete=yes cleanup_complete=yes ... success=yes` |

只有进程退出码为 0 且对应 `SENSOR_*_RESULT` 明确报告完整，才可把数据作为正式完整数据使用。`.partial`、非零退出码或 `data_complete=no` 只能作为恢复或诊断数据。

## 2. 版本与运行包一致性

每次部署都必须复制完整 `demo/` 运行包，不能只替换 `sensor_demo` 或某一个 `.so`。

在开发机的公开 non-ROS 仓库中验证运行包：

```bash
NON_ROS_ROOT="$HOME/RoboBaton_4p_demo"  # 改成实际仓库目录
cd ${NON_ROS_ROOT}
python3 scripts/verify_runtime_package.py --artifact-only demo
```

在板端进入本次部署目录后验证：

```bash
DEMO_DIR=/root/demo  # 改成实际完整运行包目录
cd ${DEMO_DIR}
sha256sum -c manifest.sha256
cat VERSION
./sensor_demo --version
```

`VERSION`、程序 `--version`、实际加载的 `libsc132`、`libprrtsp`、`libicm42688` 产品版本及 ABI 信息必须属于同一份包。不要混用系统目录、旧部署或其他工程中的同名动态库。

本文对应软件补丁候选版本 `v1.3.4`；运行库版本与发布状态见 [发布、授权与支持](../release-and-support.md)。每次构建都应成套生成 AArch64 ELF、`runtime-provenance.json` 和 `manifest.sha256`；使用时以部署包内实际版本和 manifest 为准，不以文档修订号推断包内容。

## 3. 板端运行前检查

### 3.1 硬件与进程

当前稳定路径要求：

- 四颗相机全部连接；
- ICM-42688 INT1 采集链路可用；
- `cam-service` 正常运行；
- 同一时刻没有另一个 `cam_demo` 或 `sensor_demo` 占用相机；
- trigger 模式只支持 `software_gpio`，并以此为默认值。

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

开始前应为视频、临时 staging、最终 publication 和故障保留空间预留足够容量。

### 3.3 环境与外部工具

优先运行包顶层 launcher；它会设置 `LD_LIBRARY_PATH` 和 `PATH`：

```bash
DEMO_DIR=/root/demo  # 改成实际完整运行包目录
cd ${DEMO_DIR}
. ./env.sh
```

ROS1 bag 保存不依赖 ROS 安装。

MP4 保存要求板端 PATH 中有可执行的 `ffmpeg`。运行包带有用于录制链路 frame-count 校验的 `bin/ffprobe` helper，但它不是完整的离线 `ffprobe`：

```bash
command -v ffmpeg
command -v ffprobe
ffmpeg -version | sed -n '1p'
```

任一检查失败时，不要启动 MP4 正式录制。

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

## 5. 保存 H.264 MP4 session（推荐）

### 5.1 前台启动

```bash
DEMO_DIR=/root/demo  # 改成实际完整运行包目录
cd ${DEMO_DIR}
./sensor_demo \
  --fps 30 \
  --codec h264 \
  --sample-rate-hz 1000 \
  --print-rate-hz 0 \
  --record-mp4-dir /root/data/robobaton/run_30fps_mp4
```

不要同时添加 `--record-bag` 或 `--record-frame-skip`。

若配置的 final 目录或对应 `.partial` 已存在，recorder 会选择同级的带 UTC 时间戳候选目录。必须以最终日志中的：

```text
SENSOR_MP4_RESULT path=<实际路径> configured_path=<配置路径>
```

为准。

### 5.2 YAML 启动（更推荐）

配置好yaml文件里面的参数，直接运行`sensor_demo`即可。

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
  sample_rate_hz: 1000

  print_rate_hz: 0
  print_metrics: false
save_data:
  save: true
  format: mp4
  save_path: /root/data/robobaton/run_30fps_mp4
  skip: false
```

### 5.3 正常停止与验收

停止方式与 ROS1 bag 相同，优先一次 `Ctrl+C`/`SIGINT`，并等待 finalize。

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
- producer final-health snapshot 有效，published samples 与 consumer observed samples 相同；
- IMU final GPIO/FIFO/mapper/uncertainty-drop 为零；
- session 中存在匹配的 `publication_receipt.json`；
- session 目录中不存在 `.publication_incomplete` marker。

典型完整目录：

```text
run_30fps_mp4/
├── camera0.mp4 ... camera3.mp4
├── camera0_timestamps.csv ... camera3_timestamps.csv
├── imu.csv
├── camera_params.yaml
├── session_status.json
└── publication_receipt.json
```

MP4 的播放时间轴使用名义帧率；`cameraN_timestamps.csv` 中的纳秒时间戳才是每帧权威相机时间，按 `frame_index` 对齐。

退出码 2、`published_partial`、`.partial` 目录、marker 或 receipt 不匹配都不是完整 session。

## 6. MP4 转换为时间戳命名 JPEG

离线转换应在有完整 `ffmpeg` 和 `ffprobe` 的 Host 上执行。运行包内的 ffprobe helper 不能替代离线工具。

```bash
NON_ROS_ROOT="$HOME/RoboBaton_4p_demo"  # 改成实际仓库目录
cd ${NON_ROS_ROOT}
command -v ffmpeg
command -v ffprobe

python3 scripts/mp4_extract.py \
  /root/data/robobaton/run_30fps_mp4 \
  /root/data/robobaton/run_30fps_mp4_dataset
```

恢复数据也可转换：

```bash
python3 scripts/mp4_extract.py \
  /root/data/robobaton/run_30fps_mp4.partial \
  /root/data/robobaton/run_30fps_mp4_recovery_dataset
```

但 `conversion_summary.json` 会保留源 outcome，且 `source_data_complete=false`；转换成功不等于源数据完整。

默认要求四路 `0,1,2,3`。不得通过 `--expected-cameras` 只选子集来把不完整源伪装为完整；完整源必须与 status/receipt 中的四路 MP4 和 timestamp inventory 精确一致。

输出目录必须不存在。最终发布使用原子 no-replace，不覆盖并发创建的目录。

## 7. 保存 ROS1 bag

### 7.1 前台启动

以下以默认 `30fps` 为例；需要使用 `25/40/50/60fps` 时替换 `--fps`，各档位均按本节结果判据检查完整性：

```bash
DEMO_DIR=/root/demo  # 改成实际完整运行包目录
cd ${DEMO_DIR}
./sensor_demo \
  --fps 30 \
  --sample-rate-hz 1000 \
  --print-rate-hz 0 \
  --record-bag /root/data/robobaton/run_30fps.bag \
  --record-frame-skip 0
```

若业务明确允许每隔一个完整同步 frame-set 保存一次：

```bash
./sensor_demo \
  --fps 30 \
  --record-bag /root/data/robobaton/run_30fps_skip.bag \
  --record-frame-skip 1
```

`record-frame-skip=1` 以完整 `group_id` 为单位保存一组、跳过一组，四颗相机共享同一个决策；它不会改变 RTSP 输出帧率。

### 7.2 YAML 启动（更推荐）

配置好yaml文件里面的参数，直接启动即可。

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
  sample_rate_hz: 1000

  print_rate_hz: 0
  print_metrics: false
save_data:
  save: true
  format: rosbag
  save_path: /root/data/robobaton/run_30fps.bag
  skip: false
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

发送信号后必须等待程序完成：相机 admission 关闭、consumer join、RTSP close、SC132 blocking stop、IMU stop/join、队列 drain、writer close、文件 fsync 和原子 publication。不要立即发送 `SIGKILL`，也不要在未看到最终结果前关闭电源。

### 7.4 结果验收

接受完整 bag 时应同时满足：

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
- `SENSOR_IMU_RESULT` 中 samples 非零；
- timestamp/sequence gap、duplicate、regression 和 producer drop 均符合完整性要求；
- 最终路径来自 `SENSOR_BAG_RESULT path=`，不要只依赖配置路径猜测。

非零退出、`published_partial`、`.partial.bag` 或 quarantine 都不是正式完整数据，但应保留用于诊断，不要自动覆盖或删除。

## 8. 查看和解包 ROS1 bag

运行包包含 `bin/rosbag_info.py`（Python 标准库实现，板端系统自带 `/usr/bin/python3`）。保存完成后可直接在板端查看 bag 状态：

```bash
DEMO_DIR=/root/demo  # 改成实际完整运行包目录
cd ${DEMO_DIR}
python3 bin/rosbag_info.py /root/data/robobaton/run_30fps.bag
python3 bin/rosbag_info.py --yaml --freq /root/data/robobaton/run_30fps.bag
```

在 Host 使用开发机仓库脚本时：

```bash
NON_ROS_ROOT="$HOME/RoboBaton_4p_demo"  # 改成实际仓库目录
cd ${NON_ROS_ROOT}
python3 scripts/rosbag_info.py /root/data/robobaton/run_30fps.bag
```

解包为 IMU CSV、相机参数和四路 JPEG（在 Host 上执行，使用公开源码仓库脚本）：

```bash
python3 scripts/rosbag_extract.py \
  /root/data/robobaton/run_30fps.bag \
  /root/data/robobaton/run_30fps_dataset
```

输出目录必须不存在。当前工具支持未压缩、索引完整的 ROS1 bag v2.0；`.partial.bag` 可用于恢复分析，但不能因此升级为完整数据。

(persistence-fps-boundary)=

## 9. 帧率与压力边界

两种保存后端均接受 `25/30/40/50/60fps`，默认 `30fps`。高帧率、存储写入不足或订阅/编码负载过高时可能丢帧，应结合结果摘要、错误信息和实际文件检查。

- H.264 MP4：按每次运行的退出码、`data_complete`、session status、receipt 和四路文件/索引共同判定完整性，不能仅凭帧率参数宣称所有档位完整。
- ROS1 bag：高帧率和压力下可能丢帧；逐次按最终结果与完整性检查判定，不保证低帧率必然零丢失。

建议先使用默认 `30fps` 建立目标板基线；更高帧率需要对实际存储、网络、订阅/编码负载和目标板环境单独评估。未通过完整性判据的数据仍按 recovery/partial 处理。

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

表示 recorder 能够保留恢复数据，但完整性门未通过。保留日志、session status、receipt/marker 和数据，不要改名伪装成 complete。

### RTSP handle 三次 close 仍失败

程序会以 exit 1 立即终止，避免在 SC132 callback 尚未 quiescent 时析构 callback owner。该次数据仅作恢复数据；保留日志并检查 `cam-service` 与相机应用状态，确认服务恢复后再启动下一次任务。

### 存储空间或 inode 不足

停止新的保存任务，保留当前 partial/quarantine，扩容或清理经确认的历史数据。不要在 recorder 运行中删除 staging、marker 或目标路径。

### 退出后没有最终结果行

把该次运行视为失败或未证明完整。保存完整 stdout/stderr、退出码、进程和服务状态。
