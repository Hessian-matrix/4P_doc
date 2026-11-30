# 故障排查

## 局域网预览无画面或 IMU 失效

| 项目 | 内容 |
|---|---|
| 现象 | `sensor_demo` 运行，但页面打不开、单路等待关键帧、视频停顿或六轴显示失效。 |
| 检查 | 校验完整匹配运行包；检查有效 `web.enabled`、`rtsp.enabled`、H.264 配置、应用日志中的 `web=degraded` 及源采集错误。确认 HTTP TCP 80（或显式端口）与媒体 UDP/TCP 8189 均可达；检查占用端口的服务，勿终止其他服务。 |
| 正常结果 | 默认仅 Web 开启，四路解码帧数持续增加；IMU 新值持续到达。RTSP 关闭时没有其 listener，网页不依赖 RTSP。 |
| 常见原因 | 混用旧工件、80/8189 冲突、跨网段/防火墙、H.265 不受 Web 支持、浏览器不支持真实 H.264 profile/level、源启动失败或遥测超过 500ms 未更新。 |
| 恢复/需收集信息 | 整包校验后部署；有端口冲突时显式配置备用端口，不抢占。提供版本、有效配置、源/Web 日志、浏览器版本、逐路 decoded/lost/decoder 及网络信息。`decoder: unknown` 只表示诊断未提供，不证明软解或硬解失败。匿名 HTTP 仅用于可信 LAN；不开放公网来排障。 |

### 手机连接热点后出现 `invalid host or query`

在板端执行 `ip -4 addr show wlan0`，手机浏览器直接输入 `http://<AP地址>/`，不要附加 `?` 查询参数或使用自定义域名。确认有效 `web.listen_address` 为 `0.0.0.0` 或当前 AP 地址。HTTP 和新建 WebRTC 会话使用当前接口地址，支持 AP 在应用启动后就绪。修改监听配置后正常重启应用，再重新打开页面。保留 Host/Origin 校验，不以开放跨域或关闭安全校验排障。

### Windows 视频彩色竖条，但 decoded 仍增加

若 `lost` 为零仍出现彩色竖条，检查浏览器对实际 H.264 profile/level 的兼容性，并核对完整运行包。可在独立浏览器进程临时禁用加速视频解码作对照，但这不是正式修复，也不要据此关闭其他用户浏览器。收集实际截图、浏览器/系统/驱动版本及视频编码参数；不保证所有硬解器均兼容。

### 关闭网页后 Web 进程内存仍未归零

关闭网页不停止应用或录制，RSS 也不应以是否归零判断泄漏。先核对是否仍有视频会话、遥测连接或录制任务，再观察相同负载下的内存趋势。应用更新按[部署与回滚](development/deployment-and-upgrade.md)执行，不要用周期性重启掩盖增长或中断正在收尾的录制。

若同一负载下仍持续增长，收集软件版本、manifest、应用启动时间、网页数量、视频配置、传输方式及一段连续的 RSS/PSS、线程数和 fd 数；标明网页打开/关闭及重连时刻。比较运行时长接近的进程和相同负载，不把重启后的内存下降当作长期无泄漏证明。采集退出须另行保留完整错误并排查，不通过停止 `cam-service` 规避。


## SSH 无法连接

| 项目 | 内容 |
|---|---|
| 现象 | `ssh root@192.168.1.12`（按实际板卡地址修改）超时或拒绝连接。 |
| 检查 | `ping 192.168.1.12`（按实际板卡地址修改）；确认开发机和 X5 在同一网络；确认 SSH 服务由产品系统提供。 |
| 正常结果 | 能 ping 通，SSH 能进入板端 shell。 |
| 常见原因 | IP 配置错误、网线/交换机问题、目标板未启动完成、SSH 服务未就绪。 |
| 恢复/需收集信息 | 收集开发机 IP、X5 IP、网络拓扑、ping/ssh 错误文本。 |

## 板载 Wi-Fi 配置失败

完整镜像集成、交互配置和日志路径见 [板载 Wi-Fi 配置](getting-started/wifi-configuration.md)。

| 项目 | 内容 |
|---|---|
| 现象 | `wifi_setup` 提示缺少命令、扫描不到 SSID、认证失败、DHCP 失败、AP 无法启动，或开机后没有恢复 Wi-Fi。 |
| 检查 | 使用有线网络或 `1.8V` DEBUG_UART 登录；执行 `wifi_setup --status`；检查 `ip link show wlan0`、`iw dev wlan0 info`、`/run/4p-wifi/logs/` 和 `/run/4p-wifi/boot.log`。 |
| 正常结果 | AP 模式显示 hostapd `ENABLED`，客户端能获得配置网段地址；STA 模式显示已关联并获得 DHCP 地址；启用开机恢复时 `/etc/4p/wifi/autostart.enabled` 和 `current.conf` 存在。 |
| 常见原因 | Wi-Fi 用户态工具缺失、天线或信号问题、SSID/密码错误、隐藏 SSID、路由器 DHCP 异常、AP 信道/IP/DHCP 网段配置错误，专用入口早于驱动就绪，或系统分区只读导致配置无法保存。 |
| 恢复/需收集信息 | 不要在同一条 Wi-Fi SSH 会话中切换模式；通过有线入口重新配置。需要停用时执行 `wifi_setup --disable`；收集脚本完整错误、接口状态和去除凭据后的日志。 |

## 运行包校验失败

| 项目 | 内容 |
|---|---|
| 现象 | 本次部署生成的唯一临时目录 `${REMOTE_NEW}` 中 `sha256sum -c manifest.sha256` 报失败或缺文件。 |
| 检查 | 以部署命令中本次 `RUN_ID` 计算出的 `${REMOTE_NEW}` 为准；确认开发机 `demo/manifest.sha256` 存在并重新上传到同一个临时目录后校验。 |
| 正常结果 | manifest 中所有文件均输出 `OK`。 |
| 常见原因 | 上传中断、只复制了部分文件、把外层 `demo/` 复制成 `${REMOTE_NEW}/demo/`。 |
| 恢复/需收集信息 | 只删除本次部署对应的 `${REMOTE_NEW}`，保留旧 `/root/demo`；收集失败文件名、`RUN_ID` 和上传命令。 |

## 找不到动态库

| 项目 | 内容 |
|---|---|
| 现象 | `error while loading shared libraries` 或运行到 `bin/` 程序时报 `.so` 缺失。 |
| 检查 | `ls -l /root/demo/lib`；从 `/root/demo` 顶层启动脚本运行；直接运行 `bin/` 前执行 `. ./env.sh`。 |
| 正常结果 | `libsc132.so*`、`libicm42670.so*`、`libprrtsp.so*` 来自同一份匹配运行包，并优先从 `/root/demo/lib` 加载；文件及链接与包内清单一致。 |
| 常见原因 | 只复制单个 ELF、漏复制 `lib/`、未加载 `env.sh`、混用了其他工程的同名 `.so`。 |
| 恢复/需收集信息 | 重新整包部署并提供 `ls -l /root/demo /root/demo/lib` 和完整错误文本。 |

## ROS2 构建找不到 `ament_package`

| 项目 | 内容 |
|---|---|
| 现象 | 交叉构建时报 `ModuleNotFoundError: No module named 'ament_package'`。 |
| 检查 | 在开发机执行 `source /opt/ros/humble/setup.bash` 后，再运行 `python3 -c 'import ament_package'`。 |
| 正常结果 | Python import 成功，`script/build_x5_ros2.sh --clean --cross-root <cross-root>` 可以进入 colcon/CMake 构建。 |
| 常见原因 | 只加载了 X5 目标侧交叉环境，没有加载宿主机 ROS Humble Python 环境。 |
| 恢复/需收集信息 | 重新 source 宿主机 ROS 环境；收集完整构建命令和错误文本。 |

## ROS2 setup 或动态库问题

| 项目 | 内容 |
|---|---|
| 现象 | `ros2 launch` 找不到包、节点启动时报 `.so` 缺失，或搬迁 install 后环境不正确。 |
| 检查 | 使用 Bash：`source /root/ros2_demo/install/robobaton_ros2_env.bash`；确认 `ls /root/ros2_demo/install/lib/robobaton_4p_ros2_demo`。 |
| 正常结果 | 能找到 `robobaton_ros2_env.bash`、`robobaton_sensors_node`、`robobaton_imu_rate_monitor`、`abi_manifest.sha256`、NV12 compressed 插件、`libicm42670.so*` 和 `libsc132.so*`。 |
| 常见原因 | 只上传了单个 ELF、没有上传完整 install、ROS2 underlay 路径不是默认 `/opt/ros/humble/setup.bash`、使用搬迁后的 POSIX `setup.sh` 但未设置 `COLCON_CURRENT_PREFIX`。 |
| 恢复/需收集信息 | 重新部署完整 `/root/ros2_demo/install`；非默认 underlay 用 `ROBOBATON_ROS_UNDERLAY=/path/to/setup.bash` 覆盖；确需 `sh` 时用 `COLCON_CURRENT_PREFIX=/root/ros2_demo/install . /root/ros2_demo/install/setup.sh`。 |

## ROS2 topic list 只看到系统话题

| 项目 | 内容 |
|---|---|
| 现象 | `ros2 topic list` 只看到 `/parameter_events`、`/rosout`，或 graph 结果与节点日志不一致。 |
| 检查 | 先 `source /root/ros2_demo/install/robobaton_ros2_env.bash`，再执行 `ros2 topic list --no-daemon --include-hidden-topics`；必要时执行 `/root/ros2_demo/install/robobaton_ros2_env.bash --restart-daemon`。 |
| 正常结果 | 能看到 `/robobaton/cam0/image_raw`、`/robobaton/cam0/image_raw/compressed`、`/robobaton/cam0/camera_info`、`/robobaton/imu/data` 等 topic。 |
| 常见原因 | `ros2 daemon` 在未加载本包 overlay 或 FastDDS SHM profile 时启动；`/dev/shm` 不可写、空间不足或残留异常 FastDDS segment。 |
| 恢复/需收集信息 | 使用环境脚本重新加载后重启 daemon；用 `/root/ros2_demo/install/robobaton_ros2_env.bash --check` 查看 profile 和 `/dev/shm`；只有确认 ROS2 节点、launch 和 run 进程都已退出后，才运行 `--clean-shm`。 |

## ROS2 raw NV12 无法通用显示

| 项目 | 内容 |
|---|---|
| 现象 | `rqt_image_view`、`cv_bridge` 或 RGB/BGR 工具不能直接显示 `/robobaton/cam0/image_raw`。 |
| 检查 | `ros2 topic echo /robobaton/cam0/image_raw --once` 查看 `encoding`、`width`、`height`、`step`。 |
| 正常结果 | `encoding` 为 `nv12`；按消息的 `step` 和 `data.size()` 处理行跨度及对齐填充，不假定紧凑布局。 |
| 常见原因 | 通用工具按 RGB/BGR 或紧凑 NV12 假设解释 raw topic。 |
| 恢复/需收集信息 | 使用 `/robobaton/cam0/image_raw/compressed` 做通用可视化，或在用户程序中按 NV12 stride 处理。 |

## ROS2 compressed 无消息

| 项目 | 内容 |
|---|---|
| 现象 | `/robobaton/cam0/image_raw/compressed` 没有持续消息。 |
| 检查 | 确认节点参数 `camera.publish_compressed_image:=true`；启动 `ros2 topic hz /robobaton/cam0/image_raw/compressed` 形成 compressed 订阅者。 |
| 正常结果 | 有 compressed 订阅者时才持续发布标准 JPEG payload。 |

| 常见原因 | compressed 发布关闭、没有订阅者、节点未启动相机、相机资源被其他应用占用。 |
| 恢复/需收集信息 | 确认参数和订阅者；收集 launch 命令、topic list、节点日志。 |

## ROS2 IMU 频率与配置不符

| 项目 | 内容 |
|---|---|
| 现象 | `/robobaton/imu/data` 的统计频率明显偏离配置的原生 `25/50/100/200/400/800/1600Hz` 目标（默认 `800Hz`）。 |
| 检查 | 使用`ros2 run robobaton_4p_ros2_demo robobaton_imu_rate_monitor`并查看启动后的连续统计窗口。 |
| 正常结果 | C++ monitor每秒输出`ROB2_IMU_RATE topic=/robobaton/imu/data hz=...`，稳定值接近配置目标。 |
| 常见原因 | YAML未生效、DDS接收链路丢样、进程资源争用或仍在观察首个不完整统计窗口。 |
| 恢复/需收集信息 | 确认 `imu.sample_rate_hz` 为 `25/50/100/200/400/800/1600` 中之一；其他值会被拒绝。收集 node 参数、连续 monitor 输出和进程日志。 |

## ROS2 topic 无数据或资源冲突

| 项目 | 内容 |
|---|---|
| 现象 | ROS2 节点启动后 raw/compressed/IMU topic 无数据，或相机启动失败。 |
| 检查 | `pgrep -a cam-service`；`pgrep -af 'sensor_demo|cam_demo|robobaton_sensors_node' || true`；确认同一时间只有一个相机应用占用 camera/VIO 资源。 |
| 正常结果 | `cam-service` 运行；旧 non-ROS demo 或旧 ROS2 节点已退出。 |
| 常见原因 | 相机/VIO 资源被 non-ROS demo、旧 ROS2 节点或用户自研相机应用占用。 |
| 恢复/需收集信息 | 正常退出旧相机应用后重试；不要停止 `cam-service`；收集进程列表和 ROS2 节点日志。 |

## 相机服务或资源冲突

| 项目 | 内容 |
|---|---|
| 现象 | `sensor_demo` 或 `cam_demo` 启动失败、四路无图或提示资源忙。 |
| 检查 | `pgrep -a cam-service`；`pgrep -af 'sensor_demo|cam_demo' || true`。 |
| 正常结果 | `cam-service` 运行；同一时间只有一个相机应用占用 camera/VIO/编码资源。 |
| 常见原因 | 旧相机应用未退出、端口被占用、camera/VIO 资源被其他程序占用。 |
| 恢复/需收集信息 | 正常退出旧应用后重试；不要停止 `cam-service`；收集 demo 启动日志和进程列表。 |

## 单路相机失败

| 项目 | 内容 |
|---|---|
| 现象 | 只有某个 camera ID 无图或单颗诊断失败。 |
| 检查 | `./cam_demo --camera-id <0|1|2|3> --diagnostics`；开发机拉对应端口 RTSP。CAM1..CAM4 依次对应软件 cam0..cam3。 |
| 正常结果 | 对应 camera ID 单独启动并能在端口 `554/555/556/557` 中的对应端口出流。 |
| 常见原因 | 对应 FPC、供电、I2C、MIPI/VIN 链路异常。 |
| 恢复/需收集信息 | 记录失败 camera ID、端口、demo 日志。 |

## 四路 RTSP 无法拉流

| 项目 | 内容 |
|---|---|
| 现象 | 四路启动后客户端打不开 `rtsp://192.168.1.12:554/PRR`（按实际板卡地址修改）等 URL。 |
| 检查 | `ffprobe -v error -rtsp_transport tcp ... rtsp://192.168.1.12:554/PRR`；确认端口 `554/555/556/557` 和 path `/PRR`。 |
| 正常结果 | `codec_name=h264` 或 `codec_name=hevc`，`width=1280`，`height=1088`。 |
| 常见原因 | 网络端口不可达、path 写错、demo 已退出、端口会话被其他客户端占用。 |
| 恢复/需收集信息 | 关闭多余客户端，重新启动单个 demo；收集 ffprobe 命令输出和板端日志。 |

## 保存输出不完整或无法提取

| 项目 | 内容 |
|---|---|
| 现象 | MP4/rosbag 保存后没有预期 final 输出，或离线提取脚本拒绝输入。 |
| 检查 | 查看 `SENSOR_MP4_RESULT` 或 `SENSOR_BAG_RESULT`；确认 `outcome`、`data_complete`、`path` 和 `configured_path`。MP4 complete 还需要 `session_status.json`、`publication_receipt.json`、四路 MP4 和四路 timestamp CSV。 |
| 正常结果 | complete 运行退出码为 `0`，`data_complete=yes`，且 `path` 是真实输出。若配置目录已存在，MP4 会自动写入同级时间戳目录。 |
| 常见原因 | 路径冲突切到时间戳目录；`.partial` recovery 数据；编码/队列/存储丢帧、最终 IMU 无效 payload 丢弃或采集诊断/退出错误；MP4 使用 H.265、非四路或 frame-skip；Host 缺少完整 `ffmpeg`/`ffprobe`。四路 MP4 能播放不代表最终健康状态满足 complete；详见[数据保存](usage/save-data-guide.md)。 |
| 恢复/需收集信息 | 使用 `SENSOR_MP4_RESULT path=` 指向的真实目录重新提取；`.partial` 只作为 recovery 数据；收集退出摘要、session 目录文件列表和提取脚本错误文本。 |

## H.265 客户端卡顿

| 项目 | 内容 |
|---|---|
| 现象 | `--codec h265` 能出流但播放卡顿。 |
| 检查 | 用 `ffprobe` 确认能持续接收 `hevc`；观察板端日志中的 fps 和队列指标。 |
| 正常结果 | 板端持续送帧，客户端具备 H.265 硬件解码能力。 |
| 常见原因 | 客户端软件解码或渲染吞吐不足；四路H.265仍可能超过客户端能力。 |
| 恢复/需收集信息 | 更换支持H.265硬解的播放器，或从`30fps`降到`25fps`并减少播放路数；收集客户端型号、播放器、codec 和帧率。 |

## 相机缺少有界 LPWM 映射

`missing bounded LPWM clock mapping; fail closed` 表示所选 `camera_timestamp_path=observer` 未取得有效触发时间。保留完整错误行、实际启动配置、相机通道与运行包/系统版本，核对配套系统及运行权限。不以到帧时间替代触发时间，也不放宽准入上限掩盖错误。

observer 是显式诊断／精度选项，要求满足 `500µs` 捕获窗口和 `200µs` 输出投影准入上限，超限时停止。默认 `official` 不因这两个限制停止，但无效时间信息、设备或传输故障仍会失败。`invalid official same-frame timestamp` 表示同帧触发时间估计不可用；保留所选模式与完整原因行，不自动换模式恢复。official 有界 timing validity `0`、uncertainty `UINT32_MAX` 是精度未知标记，不表示图像无效或已物理同步。任何模式均不保证任意负载下持续运行，也不改变 IMU 时间戳合同。

selector 非法或只读参数错误时，使用准确的顶层 `camera_timestamp_path: observer|official` 与 `imu_timestamp_mode: host|tmst`（默认相机 official + IMU host）、CLI `--camera-timestamp-path`/`--imu-timestamp-mode`，或 ROS2 同名顶层参数。切换须停止/重启，ROS2 不能用 `ros2 param set` 热切换。旧 YAML 显式 observer 不会因更新应用自动改变，核对实际配置与 CLI。四种组合均受支持，启动时不自动回退。见 [non-ROS 使用](usage/non-ros-demo.md) 与 [ROS2 使用](usage/ros2-demo.md)。

## IMU 无数据或异常

| 项目 | 内容 |
|---|---|
| 检查 | 先正常退出其他 IMU 采集应用，再运行 `./imu_reader_demo --sample-rate-hz 800 --count 800 --print-metrics --imu-timestamp-mode host`（停止后也可选 `tmst`）；核对完整匹配运行包及兼容的配套交付系统。升级应用不会升级系统。 |
| 正常合同 | 两模式均分开保留 MONOTONIC 主机估计和 RAW burst 观测。host 的 `sample_raw_ns=0`、uncertainty `UINT32_MAX`；tmst 增加 RAW sample 映射，不替代 MONOTONIC。count 为 STOP 阈值，最终数量可更大；独立 CLI 不转 Unix 时间。 |
| 常见原因 | 系统与应用不兼容、其他采集应用尚未退出、运行权限不足、配置无效或设备 I/O/采集错误。不要混装系统组件、抢占设备或绕过权限检查；时间戳模式不会在失败时自动回退。 |
| 需保留信息 | 完整启动/退出日志、退出状态、`IMU_TIMING_SUMMARY`、最终 `IMU_RUNTIME_HEALTH` 和实际序号/载荷；正常退出失败时也保留最终诊断。核对报告的 record/ACK 计数和 `transport_complete`；这些字段不证明所有物理采样已交付。 |

`timestamp_hz` 是主机赋时统计，`acquisition_hz` 是独立采集速率观测，仅在 `acquisition_valid=yes` 时使用；二者不证明物理精度。不要跨 MONOTONIC/RAW 作差。保存或 ROS2 输出时间转换失败时应按输出失败处理，不修改时间戳来掩盖错误。参考[IMU 数据合同](development/data-contracts.md#imu)。

tmst 时间信息缺失、矛盾、过期、歧义或超预算时会停止；`200µs` 时间映射准入上限不是物理精度保证，不得扩大门限掩盖错误。保存/ROS2 使用 host MONOTONIC→REALTIME 或 tmst RAW→REALTIME；核对 `bridge_clock`、独立 `bridge_monotonic_ns`/`bridge_raw_ns` 和 schema `robobaton_imu_timing_v3`。相机选择不改变这些 IMU 合同，也不提供 FSYNC 帧关联。支持范围见{ref}`能力与验证边界 <capability-verification-boundary>`。

## 曝光观测不可用

从bag frame metadata、MP4 `exposure.jsonl`或ROS2 `/robobaton/camN/exposure`读取。`status=0`时其余字段为零；默认图像继续，曝光中点测试模式会停止。`status=1`仅为最新ISP估计，不证明实际生效帧或真实曝光中心。按相机/组时间核对输入和编码帧，不按sidecar行号或源帧号作为MP4索引。当前软件没有FSYNC关联选项、topic或sidecar。

## UART 无数据

| 项目 | 内容 |
|---|---|
| 现象 | `serial_port_demo` 发送或接收无数据。 |
| 检查 | `ls -l /dev/ttyS1 /dev/ttyS7`；UART1/UART7 为 `3.3V`，DEBUG_UART 为 `1.8V`。UART1 为 CN1 4pin，UART7 为 CN2 5pin；对照{ref}`接口接线示意图 <wiring-diagram>`核实线序、对端电平和共地后断电接线，不凭插头左右位置猜测针序。 |
| 软件示例预期 | 设备节点存在，双方 8N1/raw/no-flow-control 参数一致；`serial_port_demo` 只适用于 UART1/UART7，不适用于 DEBUG_UART。 |
| 常见原因 | 端口选错、波特率不一致、TX/RX 未交叉或接线错误、对端未发送。 |
| 恢复/需收集信息 | 收集设备节点、baud、mode 和已核实的接线方向；供电脚额定值和热插拔条件待确认，不接适配器 VCC，不反灌。`serial_port_demo` 仅用于普通用户 UART，不用于 DEBUG_UART。 |

## 退出后资源未释放

| 项目 | 内容 |
|---|---|
| 现象 | 重新启动相机或 IMU demo 失败。 |
| 检查 | 确认前一个 demo 已通过 `Ctrl+C` 正常退出；查看 `pgrep -af 'sensor_demo|cam_demo|imu_reader_demo'`。 |
| 正常结果 | 旧 demo 进程不存在，新 demo 可启动。 |
| 常见原因 | 旧进程仍在运行、终端断开但进程未退出、外部程序仍占用设备。 |
| 恢复/需收集信息 | 正常结束旧进程后重试；如仍失败，收集进程列表和完整启动日志。 |
