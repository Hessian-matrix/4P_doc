# 故障排查

## SSH 无法连接

| 项目 | 内容 |
|---|---|
| 现象 | `ssh root@192.168.1.12`（按实际板卡地址修改）超时或拒绝连接。 |
| 检查 | `ping 192.168.1.12`（按实际板卡地址修改）；确认开发机和 X5 在同一网络；确认 SSH 服务由产品系统提供。 |
| 正常结果 | 能 ping 通，SSH 能进入板端 shell。 |
| 常见原因 | IP 配置错误、网线/交换机问题、目标板未启动完成、SSH 服务未就绪。 |
| 恢复/需收集信息 | 收集开发机 IP、X5 IP、网络拓扑、ping/ssh 错误文本。 |

## 板载 Wi-Fi 配置失败

完整上传、交互配置和日志路径见 [板载 Wi-Fi 配置](getting-started/wifi-configuration.md)。

| 项目 | 内容 |
|---|---|
| 现象 | `/userdata/wifi_setup.sh` 提示缺少命令、扫描不到 SSID、认证失败、DHCP 失败、AP 无法启动，或开机后没有恢复 Wi-Fi。 |
| 检查 | 使用有线网络或 `1.8V` DEBUG_UART 登录；执行 `/userdata/wifi_setup.sh --status`；检查 `ip link show wlan0`、`iw dev wlan0 info`、`/userdata/wifi/logs/` 和 `/userdata/wifi/boot.log`。 |
| 正常结果 | AP 模式显示 hostapd `ENABLED`，客户端能获得配置网段地址；STA 模式显示已关联并获得 DHCP 地址；启用开机恢复时 `/userdata/startup.sh` 和 `current.conf` 存在。 |
| 常见原因 | Wi-Fi 用户态工具缺失、天线或信号问题、SSID/密码错误、隐藏 SSID、路由器 DHCP 异常、AP 信道/IP/DHCP 网段配置错误，或已有非本脚本管理的 `/userdata/startup.sh`。 |
| 恢复/需收集信息 | 不要在同一条 Wi-Fi SSH 会话中切换模式；通过有线入口重新配置。需要停用时执行 `/userdata/wifi_setup.sh --disable`；收集脚本完整错误、接口状态和去除凭据后的日志。 |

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
| 正常结果 | `libsc132.so*`、`libicm42688.so*`、`libprrtsp.so*` 存在，且优先从 `/root/demo/lib` 加载。 |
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
| 正常结果 | 能找到 `robobaton_ros2_env.bash`、节点、公开 IMU monitor、`abi_manifest.sha256`、NV12 compressed 插件和运行库；overlay hooks 加入板端存在的 `/usr/lib`、`/usr/lib/sensor`、`/usr/hobot/lib`、`/usr/hobot/lib/sensor` 媒体依赖目录。 |
| 常见原因 | 只上传了单个 ELF、没有上传完整 install、未加载当前 overlay 的环境 hooks、板端缺少匹配的 ISP/媒体依赖、ROS2 underlay 路径不是默认值，或搬迁后使用 POSIX `setup.sh` 未设置 `COLCON_CURRENT_PREFIX`。 |
| 恢复/需收集信息 | 重新部署完整 `/root/ros2_demo/install` 并加载环境脚本；缺少的系统依赖应使用匹配的产品系统/驱动，不要从其他工程复制同名库。非默认 underlay 用 `ROBOBATON_ROS_UNDERLAY=/path/to/setup.bash`；确需 `sh` 时用 `COLCON_CURRENT_PREFIX=/root/ros2_demo/install . /root/ros2_demo/install/setup.sh`。 |

## ROS2 topic list 只看到系统话题

| 项目 | 内容 |
|---|---|
| 现象 | `ros2 topic list` 只看到 `/parameter_events`、`/rosout`，或 graph 结果与节点日志不一致。 |
| 检查 | 先 `source /root/ros2_demo/install/robobaton_ros2_env.bash`，再执行 `ros2 topic list --no-daemon --include-hidden-topics`；必要时执行 `/root/ros2_demo/install/robobaton_ros2_env.bash --restart-daemon`。 |
| 正常结果 | 能看到 `/robobaton/cam0/image_raw`、`/robobaton/cam0/image_raw/compressed`、`/robobaton/cam0/camera_info`、`/robobaton/imu/data` 等 topic。 |
| 常见原因 | `ros2 daemon` 在未加载本包 overlay 或 FastDDS SHM profile 时启动；`/dev/shm` 不可写、空间不足或残留异常 FastDDS segment。 |
| 恢复/需收集信息 | 使用环境脚本重新加载后重启 daemon；用 `/root/ros2_demo/install/robobaton_ros2_env.bash --check` 查看 profile 和 `/dev/shm`。当前默认 segment 为每 participant `256 MiB`，不是所有进程合计上限，topic QoS 未改变；只有确认 ROS2 节点、launch 和 run 进程都已退出后，才运行 `--clean-shm`。 |

## ROS2 raw NV12 无法通用显示

| 项目 | 内容 |
|---|---|
| 现象 | `rqt_image_view`、`cv_bridge` 或 RGB/BGR 工具不能直接显示 `/robobaton/cam0/image_raw`。 |
| 检查 | `ros2 topic echo /robobaton/cam0/image_raw --once` 查看 `encoding`、`width`、`height`、`step`。 |
| 正常结果 | `encoding` 为 `nv12`；`step` 和 `data.size()` 保留底层 stride/vstride 对齐语义。 |
| 常见原因 | 通用工具按 RGB/BGR 或紧凑 NV12 假设解释 raw topic。 |
| 恢复/需收集信息 | 使用 `/robobaton/cam0/image_raw/compressed` 做通用可视化，或在用户程序中按 NV12 stride 处理。 |

## ROS2 compressed 无消息

| 项目 | 内容 |
|---|---|
| 现象 | `/robobaton/cam0/image_raw/compressed` 没有持续消息。 |
| 检查 | 确认节点参数 `camera.publish_compressed_image:=true`；启动 `ros2 topic hz /robobaton/cam0/image_raw/compressed` 形成 compressed 订阅者。 |
| 正常结果 | 有 compressed 订阅者时才执行 X5 media-codec 硬件 JPEG 压缩并发布 JPEG payload。 |

| 常见原因 | compressed 发布关闭、没有订阅者、节点未启动相机、相机资源被其他应用占用。 |
| 恢复/需收集信息 | 确认参数和订阅者；收集 launch 命令、topic list、节点日志。 |

## ROS2 IMU 频率与配置不符

| 项目 | 内容 |
|---|---|
| 现象 | `/robobaton/imu/data`的统计频率明显偏离配置的`25/50/100/200/500/1000/2000Hz`目标。 |
| 检查 | 使用`ros2 run robobaton_4p_ros2_demo robobaton_imu_rate_monitor`并查看启动后的连续统计窗口。 |
| 正常结果 | C++ monitor每秒输出`ROB2_IMU_RATE topic=/robobaton/imu/data hz=...`，稳定值接近配置目标。 |
| 常见原因 | YAML未生效、DDS接收链路丢样、进程资源争用或仍在观察首个不完整统计窗口。 |
| 恢复/需收集信息 | 确认`imu.sample_rate_hz`为`25/50/100/200/500/1000/2000`中之一，收集node参数、连续monitor输出和进程日志。 |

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
| 检查 | `./cam_demo --camera-id <0|1|2|3> --diagnostics`；开发机拉对应端口 RTSP。物理丝印映射为 CAM1 -> cam0、CAM2 -> cam1、CAM3 -> cam2、CAM4 -> cam3。 |
| 正常结果 | 对应 camera ID 单独启动并能在端口 `554/555/556/557` 中的对应端口出流。 |
| 常见原因 | 对应 FPC、供电、I2C、MIPI/VIN 链路异常。 |
| 恢复/需收集信息 | 记录失败 camera ID、端口、demo 日志。 |

## 相机 I2C 超时或启动失败

| 项目 | 内容 |
|---|---|
| 现象 | 相机启动返回失败，或出现 I2C 读写超时。 |
| 检查 | 确认旧相机应用已正常退出、`cam-service` 运行，并按单路诊断定位 camera ID；核对产品系统、内核驱动与硬件是否匹配。 |
| 常见原因 | 相机资源仍被其他应用占用，或系统/驱动不匹配、供电、FPC、I2C/MIPI 链路异常。 |
| 恢复/需收集信息 | 保留启动错误、camera ID、系统/驱动版本和接线信息交给产品支持；不要盲目复位硬件、反复强行重启或停止 `cam-service`。 |

## 帧组失败或高帧率丢帧

| 项目 | 内容 |
|---|---|
| 现象 | 相机报告 frame-set skew/timeout，或 `60fps` 配置下实际图像输出不足。 |
| 检查 | 触发模式只支持 `software_gpio`；核对帧率、分辨率、旋转、raw/compressed 订阅者及存储/网络/客户端负载。ROS2 默认 skew 上限为 `10000000 ns`、timeout 为 `100 ms`。 |
| 常见原因 | CPU、存储、编码、网络或客户端处理能力不足；高帧率下需结合各环节的计数和错误定位丢帧。 |
| 恢复/需收集信息 | 不要放宽 skew/timeout 来掩盖失败。先使用默认 `30fps`、正常退出其他相机应用，再收集配置、订阅方式和退出摘要；保存完整性按 [数据保存](usage/save-data-guide.md) 逐次判定。 |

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
| 常见原因 | 配置路径已存在导致输出切到时间戳目录；输入是 `.partial` recovery 数据；MP4 使用了 H.265、非四路或 frame-skip；Host 缺少完整 `ffmpeg`/`ffprobe`。 |
| 恢复/需收集信息 | 使用 `SENSOR_MP4_RESULT path=` 指向的真实目录重新提取；`.partial` 只作为 recovery 数据；收集退出摘要、session 目录文件列表和提取脚本错误文本。 |

## H.265 客户端卡顿

| 项目 | 内容 |
|---|---|
| 现象 | `--codec h265` 能出流但播放卡顿。 |
| 检查 | 用 `ffprobe` 确认能持续接收 `hevc`；观察板端日志中的 fps 和队列指标。 |
| 正常结果 | 板端持续送帧，客户端具备 H.265 硬件解码能力。 |
| 常见原因 | 客户端软件解码或渲染吞吐不足；四路H.265仍可能超过客户端能力。 |
| 恢复/需收集信息 | 更换支持H.265硬解的播放器，或从`30fps`降到`25fps`并减少播放路数；收集客户端型号、播放器、codec 和帧率。 |

## IMU 无数据或异常

| 项目 | 内容 |
|---|---|
| 现象 | `imu_reader_demo` 无输出、启动失败、报告丢样、样本序号断续或时序/时钟映射错误，或 timestamp duplicate/regression 非零。 |
| 检查 | `ls -l /dev/spidev2.0`；`./imu_reader_demo --sample-rate-hz 1000 --print-metrics`。检查样本序号、producer drop 和 `SENSOR_IMU_RESULT` 或 demo 退出摘要。 |
| 正常结果 | 能持续输出样本；`timestamp_duplicates=0`、`timestamp_regressions=0`，样本序号与丢样指标满足所需数据完整性要求。 |
| 诊断重点 | SPI/供电/设备树或参数异常可能导致启动失败；运行期丢样应结合序号、结果摘要和 runtime health 检查 GPIO 缺口、FIFO 溢出、时间映射失败与时序丢弃。使用 C API 时，仅在最近一次采集成功停止后读取 health 快照，见 [API 参考](development/api-reference.md)。 |
| 恢复/需收集信息 | 不要放宽 IMU 时序/精度检查；收集启动及运行错误、配置、结果摘要、有效 health 快照和 `/dev/spidev2.0` 状态。联合入口固定先启动相机、再启动 IMU，并反序停止，不提供启动顺序选项。 |

## 时间戳看似正常但 UTC 不准确

`system_realtime`/ROS `header.stamp` 属于墙上时钟时间域，不证明真实 UTC。先按 [时间同步](time-sync/system-time-sync.md) 确认同步源与状态，再启动采集；进程启动后校时不会自动更新冻结的 realtime/raw 映射。PPS 输入本身也不会自动校准系统时钟。

## UART 无数据

| 项目 | 内容 |
|---|---|
| 现象 | `serial_port_demo` 发送或接收无数据。 |
| 检查 | `ls -l /dev/ttyS1 /dev/ttyS7`；仅对 UART1/UART7 按正式线束/产品 pinout 核对接口。板端 TX 接对端 RX，板端 RX 接对端 TX，并始终共地；UART1/UART7 双方 TX/RX 必须为 `3.3V` 逻辑，DEBUG_UART 不属于该 demo 路径。 |
| 软件示例预期 | 设备节点存在，双方 8N1/raw/no-flow-control 参数一致；`serial_port_demo` 只适用于 UART1/UART7，不适用于 DEBUG_UART。 |
| 常见原因 | 端口选错、波特率不一致、TX/RX 未交叉或接线错误、对端未发送。 |
| 恢复/需收集信息 | 收集端口、baud、mode、`3.3V` 对端和接线方向；UART1/UART7 3.3V 硬件通信已通过 V1 验收，`serial_port_demo` 是公开用户示例且不适用于 DEBUG_UART。禁止把 `3.3V` 或 `5V` 逻辑接到 DEBUG_UART；DEBUG_UART 仅使用 `1.8V` USB-UART 适配器。 |

正常 `Ctrl+C`/`SIGTERM` 停止中的 `EINTR` 按退出处理，并恢复原 termios、清理 fd；设备断连仍报告失败。若断连后退出非零，不应把它当作正常完成；保留设备节点、退出码和完整错误文本。

## 退出后资源未释放

| 项目 | 内容 |
|---|---|
| 现象 | 重新启动相机或 IMU demo 失败。 |
| 检查 | 确认前一个 demo 已通过 `Ctrl+C` 正常退出；查看 `pgrep -af 'sensor_demo|cam_demo|imu_reader_demo'`。 |
| 正常结果 | 旧 demo 进程不存在，新 demo 可启动。 |
| 常见原因 | 旧进程仍在运行、终端断开但进程未退出、外部程序仍占用设备。 |
| 恢复/需收集信息 | 正常结束旧进程后重试；如仍失败，收集进程列表和完整启动日志。 |
