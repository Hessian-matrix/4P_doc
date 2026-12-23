# 发布、授权与支持

本指南适用于 RoboBaton 4P V2。日常预览和录制请从[首次上电](getting-started/first-boot.md)开始，无需重新安装应用。

## 版本信息

| 项目 | 当前版本 | 状态 |
|---|---|---|
| 文档版本 | `V2.0.0` | 首版功能见[版本更新记录](changelog.md)。 |
| non-ROS demo/运行包 | `V2.0.0` | 标准路径 `/root/demo`，按 `manifest.sha256` 整包校验。 |
| ROS2 package/install | `V2.0.0` | 标准路径 `/root/ros2_demo/install`，包名 `robobaton_4p_ros2_demo`。见 [ROS2 Demo 使用](usage/ros2-demo.md)。 |
| 系统镜像包 | `V2.0.0` | 仅适用 RoboBaton 4P V2。见[镜像下载、校验与烧录](ops/system-flashing.md)。 |

更新文档不会更新设备上的软件。请在设备上[查询实际版本](getting-started/first-boot.md)，并在升级前确认[系统与应用的兼容性](getting-started/product-and-compatibility.md)。二次开发时，使用配套的头文件和动态库；接口及 ABI 版本见 [API 参考](development/api-reference.md)。

- 在线手册：[中文](https://4p-docs.readthedocs.io/zh-cn/4pv2.main/) · [English](https://4p-doc-en.readthedocs.io/en/4pv2.main/)。
- 示例源码：使用 `V2_main` 分支，见[源码编译](development/open-source-build.md)。
- USB 摄像头：系统已预装 UVC 工具。修改视频输出或切换工具时，按{ref}`USB 开发说明 <usb-uvc-development>`单独编译和安装。

(public-runtime-acceptance)=
## 运行包校验

如果自行更新 non-ROS 应用，请在开发电脑上进入与运行包匹配的 Demo 源码目录，执行 `python3 scripts/verify_runtime_package.py demo --portable`。该命令检查来源、文件、符号链接、ELF 和 ABI，无需安装原编译工具链。校验失败时不要替换设备上的应用，见[部署、升级与回滚](development/deployment-and-upgrade.md)。仅更新应用不会升级系统。

配套系统默认通过公网 NTP 服务器校时，显示时区为 `Asia/Shanghai`（UTC+08:00）。时间源配置、时区检查和同步状态确认见 [NTP 同步](time-sync/ntp-sync.md)。

## 功能与使用条件

| 路径 | 当前能力 | 约束 |
|---|---|---|
| 相机 | `25/30/40/50/60fps`，默认 `30fps`；NV12 原始尺寸为 `1280x1088`，还可选 `640x480`、`720x480` 或 `1280x720` | 仅完整四路或单颗诊断，不支持 2/3 路；旋转 `180` 仅 `30fps`。 |
| IMU | `25/50/100/200/400/800/1600Hz`，默认 `800Hz` | 需使用配套系统与运行包。独立示例输出主机单调时间，不是 Unix 时间。 |
| non-ROS | 四路 H.264/H.265 RTSP，可在推流时录制 ROS1 bag 或 H.264 MP4 | bag 与 MP4 互斥；MP4 仅支持四路 H.264。 |
| ROS2 | raw/compressed Image、CameraInfo、曝光观测、IMU、温度及 IMU 时钟元数据 | 不提供 RTSP，不发布 TF 或标定参数。 |
| 曝光与时间戳 | 相机曝光估计和相机／IMU 时间戳 | 不保证实际曝光时刻或物理同步精度；字段含义见[数据说明](development/data-contracts.md)。 |

## 已知限制

- 示例程序不附带设备专属内参、畸变参数或外参。[离线标定](usage/calibration-workbench.md)结果需要在使用数据的程序中加载，不会自动写回设备。
- ROS2 不提供 RTSP；需要 RTSP 时使用 non-ROS `/root/demo`。
- 同一时间只运行一个相机采集应用。切换前先正常退出旧应用，并保持 `cam-service` 运行。
- 上表中的帧率选项适用于 non-ROS 相机、RTSP、ROS1 bag、H.264 MP4 和 ROS2 图像节点。使用 `--rotate 180` 时请选择 `30fps`。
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
| 预编译动态库 | 随产品提供的厂商动态库不适用 Apache-2.0，仅授权在 RoboBaton 4P 硬件及配套系统上运行，详见 Demo 仓库中的 `LICENSE_SCOPE.md`。 |
| 技术支持 | 微信：189-2619-5421 |

## 如何反馈问题

请说明设备和软件版本、连接方式、操作步骤、预期结果和实际现象。若出现报错，请附错误原文或截图。按问题类型补充以下信息：

- **网页或录制**：浏览器、保存位置、录制格式和停止后的结果。
- **non-ROS 或 RTSP**：启动命令、相机编号、隐藏地址后的 RTSP 路径、编码格式、帧率、`ffprobe` 输出及 `manifest.sha256` 校验结果。
- **ROS2**：启动命令、相关话题、`robobaton_imu_rate_monitor` 输出及 `abi_manifest.sha256` 校验结果。
- **串口**：设备节点、波特率、工作模式和接线方式。

发送前，请隐藏截图、命令和日志中的密码、账号、网络地址及其他敏感信息。
