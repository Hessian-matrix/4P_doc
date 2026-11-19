# 发布、授权与支持

本页记录公开交付物的发布状态、用户会遇到的已知限制、授权和问题反馈信息。

## 文档版本政策

本文是整套公开文档的统一版本定义；[版本更新记录](changelog.md) 按此政策记录用户可见更新。

- 文档版本采用“主版本.次版本.修订号”。末位修订号表示同一版本系列内的小 bug 修复、构建脚本调整或文档内容修正，不自动改变各软件版本号。
- `4P_doc/VERSION` 是文档修订号的唯一来源；中英文 Sphinx 配置直接读取它。修订时同步两棵树的最新版本化 changelog 条目和本页版本信息。
- non-ROS、ROS2 的软件版本仍以各自 `VERSION`、ROS2 `package.xml`、包版本和 `--version` 输出为准。文档修订不得联动修改这些版本，也不要求文档版本与软件版本相等。
- SO 的 SONAME/ABI 独立于文档修订号和软件版本，例如 `libicm42688.so.2` 中的 `2` 表示 ABI major。文档修订不代表 ABI 变更、软件重新发布或板端已更新。

## 版本集合

| 项目 | 当前版本 | 状态 |
|---|---|---|
| 文档修订 | `1.3.4` | 本站持续更新；修订内容见 [版本更新记录](changelog.md)，与软件版本独立选定。 |
| non-ROS demo/运行包 | `v1.3.4` | 软件补丁候选版本；运行包目标目录为`/root/demo`，按`manifest.sha256`整包校验。 |
| ROS2 package/install | `v1.3.4` | 软件补丁候选版本；目标目录为`/root/ros2_demo/install`，包名`robobaton_4p_ros2_demo`。使用说明见 [ROS2 Demo 使用](usage/ros2-demo.md)。 |
| ICM 运行库（候选修订） | `libicm42688.so.2.1.2` | SONAME `libicm42688.so.2`、ABI 2.1 和 `ICM42688_X5_2.0`/`ICM42688_X5_2.1` 符号节点不变。 |
| SC132 运行库（候选修订） | `libsc132.so.2.0.2` | SONAME `libsc132.so.2`、ABI 2.0 和 `LIBSC132_2.0` 符号节点不变。 |
| PRRTSP 运行库 | `libprrtsp.so.2.0.0` | 文件名、SONAME/ABI 不变；修复 H.264 access unit 末包 marker，不表示 ELF 字节未变。 |

软件补丁候选版本 `1.3.4` 尚未正式发布；文档修订 `1.3.4` 独立管理。既有版本化下载 URL 与工件保持不变，旧下载包不因此包含这些修复。部署时以包内实际版本和 manifest 为准，按整包更新；文档更新不代表目标板已更新。修复摘要见 [版本更新记录](changelog.md)。

在线文档会根据用户反馈继续更新；当前没有单独固定的 `stable` 文档版本。文档修订号按上述政策识别，Read the Docs 的 `latest` 是部署标识，不是软件版本。

## 候选版本的修复范围

- UART 将正常停止时的 `EINTR` 作为退出处理，恢复原 termios 并清理 fd；断连仍报告失败，不伪装成正常完成。
- ROS2 环境 hooks 补齐 X5 ISP/媒体依赖库搜索路径；默认 FastDDS 每 participant 的 SHM segment 从 `512 MiB` 调整为 `256 MiB`，topic QoS 不变。
- X5 JPEG 输出仅移除紧随 SOI 的已知私有 APP9 段，不删除其他 APP 元数据或改动编码图像数据；解码像素保持一致。逐相机图像 buffer 复用减少重复分配。
- IMU 修复 deque 中事件的生命周期、`CLOCK_MONOTONIC`/`CLOCK_MONOTONIC_RAW` 桥接的前后夹取读时与不确定度处理、旧锚点退役和会话重置；GPIO 请求失败时清理 fd。既有时序和精度检查不放宽。
- SC132 修复 pipeline 资源所有权与失败路径清理；输出缩放先使用 VSE channel 0 的合法降采样，再由 Nano2D 完成剩余缩放与旋转，原生 `90` 度输出不再重复交换宽高。缩放覆盖整幅图像、不改变 FOV。
- 联合采集固定先启动相机、再启动 IMU，不提供启动顺序选项；停止时反序（先 IMU、后相机），避免 IMU 采集覆盖相机初始化阶段。
- 部署预检使用 `--artifact-only`，检查工件内容、ABI、链接和公开来源摘要的工件绑定，不证明来源提交、构建工具链或签名。仅预览模式也在相机阻塞销毁前等待 IMU owner 退出。

## 已知限制

- 当前不提供TF 外参、相机内参或畸变标定。
- ROS2 不提供 RTSP；需要 RTSP 时使用 non-ROS `/root/demo`。
- 相机应用独占 camera/VIO/编码资源；切换前先退出旧应用，并保持 `cam-service` 运行。
- non-ROS相机、RTSP、ROS1 bag、H.264 MP4和ROS2图像节点接受 `25/30/40/50/60fps`，默认 `30fps`；`--rotate 180` 仍只支持 `30fps`。高负载下可能丢帧，尤其是 `60fps`；保存完整性按 [保存数据](usage/save-data-guide.md) 中的结果与文件检查判定，ROS2 订阅端还受 QoS 和接收端负载影响。
- `software_gpio` 是唯一支持的 trigger，使用 GPIO417 软件触发；其他配置值在访问硬件前被拒绝，无别名或回退。不要放宽 skew/timeout 门限来掩盖失败。
- IMU 运行期可能出现丢样；若报告丢样或样本序号断续，检查结果摘要和成功停止后的 runtime health，并保留配置与错误文本，见 [故障排查](troubleshooting.md)。
- 相机出现 I2C 超时或启动失败时，核对系统、驱动、供电和接线；保留错误信息，不要盲目复位硬件、反复强行重启或停止 `cam-service`，见 [故障排查](troubleshooting.md)。
- `system_realtime`/墙上时钟时间戳不证明真实 UTC；只有确认同步源和同步状态后才能评估 UTC 准确度，见 [时间同步](time-sync/system-time-sync.md)。
- CameraInfo 只有宽高，IMU orientation 不可用。
- H.265 或四路高帧率播放依赖客户端解码和渲染能力。
- DEBUG_UART 是 `1.8V` 系统控制台/调试口；普通模式下 UART1/UART7 使用 `3.3V` TX/RX/GND 并共地，硬件通信已通过 V1 验收。UART1/UART7 的 `3V3` 脚支持输入/输出并可为外设供电，两个接口共享合计 `500 mA` 限制并支持热插拔；`serial_port_demo` 只适用于普通 UART 模式。PPS 模式另占用 UART7 RX 为 `/dev/pps2`，并释放 UART7 TX 为 GPIO/IO，详见 [PPS 同步](time-sync/pps-sync.md)。

## 授权与支持

| 项目 | 当前状态 |
|---|---|
| 文档/源码授权 | 文档、non-ROS 示例源码和 ROS2 示例源码采用 Apache-2.0；以各仓库 `LICENSE` 为准。 |
| 预编译 vendor 动态库授权 | 不属于 Apache-2.0 授权范围，保留当前产品二进制限制；随 RoboBaton 4P 产品交付，仅授权在 RoboBaton 4P 硬件和配套系统上运行，具体见 demo 仓 `LICENSE_SCOPE.md`。 |
| 技术支持入口 | 微信：189-2619-5421 |

## 问题反馈清单

提交问题时建议包含版本、使用路径、执行命令、错误文本和必要日志摘要：non-ROS 附 `manifest.sha256` 校验结果、camera ID、RTSP URL、codec/fps 和 `ffprobe` 输出；ROS2 附 launch 命令、topic 名称、`robobaton_imu_rate_monitor` 输出和 `abi_manifest.sha256` 校验结果；UART 附设备节点、baud、mode 和接线说明。不要提交真实 IP、账号、凭据、内部路径、内部日志包或未公开验证资料。
