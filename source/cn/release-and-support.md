# 发布、授权与支持

本页记录公开交付物的发布状态、用户会遇到的已知限制、授权和问题反馈信息。

## 文档版本政策

本文是整套公开文档的统一版本定义。[版本更新记录](changelog.md)介绍首版 `V2.0.0` 的主要功能，不列开发期修改或同步记录。

- 文档版本采用“主版本.次版本.修订号”。末位修订号表示同一版本系列内的小 bug 修复、构建脚本调整或文档内容修正，不自动改变各软件版本号。
- `4P_doc/VERSION` 是文档修订号的唯一来源，存储不带 `V` 前缀的版本号；中英文 Sphinx 配置直接读取它。首版 changelog 仅介绍主要功能；后续修订时同步两棵树的版本信息，并在 changelog 中记录用户可见更新。
- 主仓、non-ROS、ROS2 的软件版本仍以各自 `VERSION`、ROS2 `package.xml`、包版本和 `--version` 输出为准。文档修订不得联动修改这些版本，也不要求文档版本与软件版本相等。
- 库的 ABI 版本独立于文档和软件版本；二次开发时见 [API 参考](development/api-reference.md)。文档修订不表示软件重新发布或板端已更新。

## 版本集合

| 项目 | 当前版本 | 状态 |
|---|---|---|
| 文档版本 | `V2.0.0` | 首版功能见[版本更新记录](changelog.md)。 |
| non-ROS demo/运行包 | `V2.0.0` | 标准路径 `/root/demo`，按 `manifest.sha256` 整包校验。 |
| ROS2 package/install | `V2.0.0` | 标准路径 `/root/ros2_demo/install`，包名 `robobaton_4p_ros2_demo`。见 [ROS2 Demo 使用](usage/ros2-demo.md)。 |
| 系统镜像包 | `V2.0.0` | [4P_V2.0.0_image.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/4P_V2.0.0_image.tar.gz)；烧录步骤、校验值与硬件匹配要求见[系统烧录](ops/system-flashing.md)。 |

当前功能、兼容性与已知限制以本页和对应使用指南为准。

V2 源码和文档仓库统一使用 `V2_main` 主分支，仓库浏览、源码链接和 clone 示例均显式选择该分支；分支名不代替版本、manifest 或兼容性检查。Read the Docs 构建配置独立管理。

在线文档会根据用户反馈继续更新；当前入口为[中文文档](https://4p-docs.readthedocs.io/zh-cn/4pv2.main/)和[英文文档](https://4p-doc-en.readthedocs.io/en/4pv2.main/)。Read the Docs 的 `4pv2.main` 是部署标识，不是软件版本或固定发布快照。

本指南适用于 `V2.0.0` 软件与配套运行包。部署时核对运行包清单，并成套使用对应的头文件、库、应用及配置。

UVC 源码、独立构建、USB 管理与离线安装工具统一在 non-ROS Demo 的 `scripts/env_setup/x5_usb/`，命令及更新边界见{ref}`USB 开发修改入口 <usb-uvc-development>`。系统已内置 UVC 运行工具；二次开发时按独立构建与安装流程更新。

(public-runtime-acceptance)=
## 运行包校验

在与运行包匹配的 non-ROS Demo 源码仓库内运行 `python3 scripts/verify_runtime_package.py demo --portable`，核对源码来源、载荷、符号链接、ELF 和 ABI。`--portable` 不要求原构建机工具链文件；在原构建机省略此选项可同时核对工具链。

部署前按交付清单确认系统镜像与运行包匹配；仅更新应用不会升级系统。镜像下载、烧录与校验见[系统烧录](ops/system-flashing.md)。

配套系统默认通过公网 NTP 服务器校时，显示时区为 `Asia/Shanghai`（UTC+08:00）。时间源配置、时区检查和同步状态确认见 [NTP 同步](time-sync/ntp-sync.md)。

## 功能与使用条件

| 路径 | 当前能力 | 约束 |
|---|---|---|
| 相机 | `25/30/40/50/60fps`，默认 `30fps`；NV12 原始尺寸为 `1280x1088`，还可选 `640x480`、`720x480` 或 `1280x720` | 仅完整四路或单颗诊断，不支持 2/3 路；旋转 `180` 仅 `30fps`。 |
| IMU | `25/50/100/200/400/800/1600Hz`，默认 `800Hz` | 需使用配套系统与运行包。独立示例输出主机单调时间，不是 Unix 时间。 |
| non-ROS | 四路 H.264/H.265 RTSP，可在推流时录制 ROS1 bag 或 H.264 MP4 | bag 与 MP4 互斥；MP4 仅支持四路 H.264。 |
| ROS2 | raw/compressed Image、CameraInfo、曝光观测、IMU、温度及 IMU 时钟元数据 | 不提供 RTSP、TF 或标定。 |
| 曝光与时间戳 | 相机曝光估计和相机／IMU 时间戳 | 不保证实际曝光时刻或物理同步精度；字段含义见[数据说明](development/data-contracts.md)。 |

## 已知限制

- 当前不提供TF 外参、相机内参或畸变标定。
- ROS2 不提供 RTSP；需要 RTSP 时使用 non-ROS `/root/demo`。
- 同一时间只运行一个相机采集应用。切换前先正常退出旧应用，并保持 `cam-service` 运行。
- non-ROS相机、RTSP、ROS1 bag、H.264 MP4和ROS2图像节点公开支持`25/30/40/50/60fps`，默认`30fps`；`--rotate 180` 仍只支持 `30fps`。
- 相机仅支持硬件触发。
- CameraInfo 只有宽高，IMU orientation 不可用。
- 相机曝光信息是估计值，不保证是该帧实际生效的曝光，也不代表曝光中点。
- FSYNC 诊断不提供相机帧关联；使用同一时间基准也不代表物理采样或曝光已同步。
- 支持的帧率是配置范围。持续吞吐取决于编码、网络、存储和订阅负载；录制到 eMMC 或 TF 时，尽量避免并行的大吞吐写盘任务。按[保存指南](usage/save-data-guide.md)核对结束状态和实际文件。
- IMU 采集需要实时调度权限；系统负载过高可能导致丢样或采集停止，见[故障排查](troubleshooting.md)。
- H.265 或四路高帧率播放依赖客户端解码和渲染能力。
- Wi-Fi 下即使只打开一个四路预览页面，也可能出现画面卡顿；打开第二个预览页面时，视频请求也可能被拒绝（HTTP `429`）。需要更稳定的预览时，优先使用有线网络或 USB 网络。
- UART1/UART7 逻辑电平为 `3.3V`，DEBUG_UART 为 `1.8V`。UART1 为 CN1 4pin，UART7 为 CN2 5pin；请在断电后接线，针号与线序见[硬件连接与安全](getting-started/hardware-and-safety.md)。独立 PPS 输入默认启用，使用 `3.3V` 逻辑电平，见[PPS 同步](time-sync/pps-sync.md)。

## 授权与支持

| 项目 | 当前状态 |
|---|---|
| 文档/源码授权 | 文档、non-ROS 示例源码和 ROS2 示例源码采用 Apache-2.0；以各仓库 `LICENSE` 为准。 |
| 预编译 vendor 动态库授权 | 不属于 Apache-2.0 授权范围，保留当前产品二进制限制；随 RoboBaton 4P 产品交付，仅授权在 RoboBaton 4P 硬件和配套系统上运行，具体见 demo 仓 `LICENSE_SCOPE.md`。 |
| 技术支持入口 | 微信：189-2619-5421 |

## 问题反馈清单

提交问题时建议包含版本、使用路径、执行命令、错误文本和必要日志摘要：non-ROS 附 `manifest.sha256` 校验结果、camera ID、RTSP URL、codec/fps 和 `ffprobe` 输出；ROS2 附 launch 命令、topic 名称、`robobaton_imu_rate_monitor` 输出和 `abi_manifest.sha256` 校验结果；UART 附设备节点、baud、mode 和接线说明。不要提交真实 IP、账号、凭据、内部路径、内部日志包或未公开验证资料。
