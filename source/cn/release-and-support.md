# 发布、授权与支持

本页记录公开交付物的发布状态、用户会遇到的已知限制、授权和问题反馈信息。

## 文档版本政策

本文是整套公开文档的统一版本定义。[版本更新记录](changelog.md)介绍首版 `V2.0.0` 的主要功能，不列开发期修改或同步记录。

- 文档版本采用“主版本.次版本.修订号”。末位修订号表示同一版本系列内的小 bug 修复、构建脚本调整或文档内容修正，不自动改变各软件版本号。
- `4P_doc/VERSION` 是文档修订号的唯一来源，存储不带 `V` 前缀的版本号；中英文 Sphinx 配置直接读取它。首版 changelog 仅介绍主要功能；后续修订时同步两棵树的版本信息，并在 changelog 中记录用户可见更新。
- 主仓、non-ROS、ROS2 的软件版本仍以各自 `VERSION`、ROS2 `package.xml`、包版本和 `--version` 输出为准。文档修订不得联动修改这些版本，也不要求文档版本与软件版本相等。
- 库的 ABI 版本独立于文档和软件版本；二次开发时见 [API 参考](development/api-reference.md)。文档修订不表示软件重新发布或板端已更新。

请使用配套的系统、运行包、头文件和库。仅更新应用不会升级系统。时间戳与诊断字段见[数据合同](development/data-contracts.md)，启动参数见 [non-ROS 使用](usage/non-ros-demo.md)与 [ROS2 使用](usage/ros2-demo.md)。

## 版本集合

| 项目 | 当前版本 | 状态 |
|---|---|---|
| 文档版本 | `V2.0.1` | 更新内容见[版本更新记录](changelog.md)。 |
| non-ROS demo/运行包 | `V2.0.0` | 已预装于 `/root/demo`，按 `manifest.sha256` 整包校验。 |
| ROS2 package/install | `V2.0.0` | 已预装于 `/root/ros2_demo/install`，包名 `robobaton_4p_ros2_demo`。使用方法见 [ROS2 Demo 使用](usage/ros2-demo.md)、[non-ROS Demo 使用](usage/non-ros-demo.md) 和 [保存数据](usage/save-data-guide.md)。 |
| 系统镜像包 | `V2.0.0` | [4P_V2.0.0_image.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/4P_V2.0.0_image.tar.gz)；烧录步骤、校验值与硬件匹配要求见[系统烧录](ops/system-flashing.md)。 |

当前功能、兼容性与已知限制以本页和对应使用指南为准。

V2 源码和文档仓库统一使用 `V2_main` 主分支，仓库浏览、源码链接和 clone 示例均显式选择该分支；分支名不代替版本、manifest 或兼容性检查。Read the Docs 构建配置独立管理。

在线文档会根据用户反馈继续更新；当前入口为[中文文档](https://4p-docs.readthedocs.io/zh-cn/4pv2.main/)和[英文文档](https://4p-doc-en.readthedocs.io/en/4pv2.main/)，没有单独固定的 `stable` 文档版本。文档修订号按上述政策识别，Read the Docs 的 `4pv2.main` 是部署标识，不是软件版本或不可变发布快照。软件正式发布不等同于跳过目标板运行检查。相机参数集合公开支持 `25/30/40/50/60fps`，默认 `30fps`；保存和 ROS2 路径应以实际结果、退出码、manifest 和目标板环境检查判定。

当前使用指南覆盖首次发布的 `V2.0.0` 软件与配套运行包。相同版本号不代表工件可以混用；部署前请按交付清单核对系统与运行包。

更新网页功能须成套更新运行包并正常重启应用，只刷新页面不会更新运行代码。见[源码编译](development/open-source-build.md)与 [non-ROS 使用](usage/non-ros-demo.md)。

硬件标识、软件 `2.0.0`、文档修订及各 SO ABI 是独立维度；不能互相代替兼容性或验收结论。出厂系统、镜像及公开运行包使用当前发布组成。

UVC 源码、独立构建、USB 管理与离线安装工具统一在 non-ROS Demo 的 `scripts/env_setup/x5_usb/`，命令及更新边界见{ref}`USB 开发修改入口 <usb-uvc-development>`。系统已内置 UVC 运行工具；二次开发时按独立构建与安装流程更新。

(public-runtime-acceptance)=
## 当前初版运行包与验证范围

请使用 `V2_main` 中配套的 non-ROS `demo/` 完整运行包，部署前按清单核对。以下验证结果仅适用于所列配置与测试范围。

公开包 `demo/manifest.sha256` 的 SHA-256：

```text
ecb2a043e5d52ee4133b4ba9a018ec0af2c1b2ff1a271f3d2e5cab1ff9454b0f
```

校验上述预编译包时，在完整公开 Demo 仓库另建一个检出 `e95a14ae682a9fffed0f4323fe34c7f6e957564d` 的工作树，从该工作树运行 `python3 scripts/verify_runtime_package.py demo --portable`。`V2_main` 后续的源码变更不属于这份包的构建来源。`--portable` 不要求原构建机工具链文件，也不认证物理精度。

默认相机 `official` 与 IMU `host` 的组合已验证四路 `1280×1088@30fps` 与 `800Hz` IMU 配置下的采集、启停、ROS2 输出及短 bag／MP4 读回。相同组成另有 30 分钟 MP4 读回结果。默认 NCM 已通过双向传输和撤载后的采集检查，主机向板端传输时仍观察到 TCP 重传。

正常重启和未录制时断电恢复已检查，不代表录制中断电能恢复完整数据。冷启动后可能需要等待网络校时，开始录制前应确认同步状态。

部署前按交付清单确认系统镜像与运行包配套；镜像下载、烧录与校验见[系统烧录](ops/system-flashing.md)。

系统默认通过公网 NTP 服务器自动校时，所有当前镜像默认显示时区为 `Asia/Shanghai`（UTC+08:00）。时间源配置、时区检查和同步状态确认见 [NTP 同步](time-sync/ntp-sync.md)。

## 当前实现能力

以下是当前公开源码接受的参数和输出合同，不是所有模式、负载和时长组合都已通过验收。

| 路径 | 当前能力 | 约束 |
|---|---|---|
| 相机 | `25/30/40/50/60fps`，默认 `30fps`；原生 NV12 `1280x1088`，可选 `640x480`、`720x480` 或 `1280x720` | 仅完整四路或单颗诊断，不支持 2/3 路；旋转 `180` 仅 `30fps`。 |
| IMU | `25/50/100/200/400/800/1600Hz`，默认 `800Hz` | 须使用配套系统和运行包；不支持的速率会被拒绝。独立示例不把样本时间转换成 Unix 时间。 |
| non-ROS | 四路 H.264/H.265 RTSP，可选 ROS1 bag 或 H.264 MP4 保存 | bag 与 MP4 互斥；MP4 仅支持完整四路 H.264。 |
| ROS2 | raw/compressed Image、CameraInfo、曝光观测、IMU、温度和 IMU 时钟元数据 | 不提供 RTSP、TF 或标定；发布成功不等于订阅端收到。 |
| 曝光与时间戳 | 相机曝光估计和相机／IMU 时间戳 | 不保证实际曝光时刻或物理同步精度。字段含义见[数据合同](development/data-contracts.md)。 |

IMU 采集和相机 `observer` 模式需要实时调度权限。权限不足时无法启动；请参见[故障排查](troubleshooting.md)。

(capability-verification-boundary)=
## 能力与验证边界

| 项目 | 当前结论与用户限制 |
|---|---|
| 高帧率和持续录制 | 持续吞吐取决于编码、网络、订阅负载和存储。不外推至 `60fps` 持续录制、所有组合或任意录制时长。录制到 eMMC 或 TF 时尽量不要并行运行大量写盘任务，并按[数据保存](usage/save-data-guide.md)核对实际输出及完整性。 |
| 启动自动 MP4 | 从 CLI/YAML 启动时，应正常退出应用收尾，不要从网页提前停止。需要在网页独立启停时，从网页创建会话。见{ref}`保存限制 <startup-mp4-web-stop>`。 |
| ROS2 | 默认组合的验证不覆盖跨机 DDS、持续高帧率或全部编码路径。请在订阅端检查实际接收结果。 |
| 时间戳 | 配置切换须重启应用，默认组合的验证结果不外推到其他组合。系统校时或时钟字段齐全不证明物理同步。 |
| USB/CAN | USB 默认使用 NCM，RNDIS/ECM 可手动选择，不自动回退；电脑须支持所选协议，Windows 的 NCM 兼容性尚未验证。详见 [USB 接口功能与切换](usage/usb-gadget-switch.md)。USB 模式和 CAN 的吞吐及可靠性以实际设备和使用条件为准。 |
| TF 卡 | 录制或写入时不可拔卡或断电；取卡前正常收尾并成功卸载，见 [TF 卡使用](getting-started/tf-card.md)。 |


## 已知限制

- 当前不提供TF 外参、相机内参或畸变标定。
- ROS2 不提供 RTSP；需要 RTSP 时使用 non-ROS `/root/demo`。
- 同一时间只运行一个相机采集应用。切换前先正常退出旧应用，并保持 `cam-service` 运行。
- non-ROS相机、RTSP、ROS1 bag、H.264 MP4和ROS2图像节点公开支持`25/30/40/50/60fps`，默认`30fps`；`--rotate 180` 仍只支持 `30fps`。
- 相机仅支持硬件触发。
- CameraInfo 只有宽高，IMU orientation 不可用。
- 当前相机 ABI 3.0 的 `exposure` 是逐帧冻结的最新 ISP 观测；`status=1` 只是估计，`0` 表示不可用，不保证实际生效帧、误差上界或真实曝光中点。
- 提供独立 FSYNC 诊断启用选项，不提供相机帧关联输出；共同 realtime epoch 不提供曝光/物理采样同步。
- H.265 或四路高帧率播放依赖客户端解码和渲染能力。
- UART1/UART7 逻辑电平为 `3.3V`，DEBUG_UART 为 `1.8V`；相机映射及 FOV 见对应使用指南。UART1 为 CN1 4pin，UART7 为 CN2 5pin；独立 PPS 输入默认启用，使用 `3.3V` 逻辑电平，接线与输入检查见[PPS 同步](time-sync/pps-sync.md)。UART 供电脚额定负载和热插拔条件仍待确认，默认断电接线；针号与线序见[硬件连接与安全](getting-started/hardware-and-safety.md)。相机/IMU 共触发线不自动提供样本/曝光关联。

## 授权与支持

| 项目 | 当前状态 |
|---|---|
| 文档/源码授权 | 文档、non-ROS 示例源码和 ROS2 示例源码采用 Apache-2.0；以各仓库 `LICENSE` 为准。 |
| 预编译 vendor 动态库授权 | 不属于 Apache-2.0 授权范围，保留当前产品二进制限制；随 RoboBaton 4P 产品交付，仅授权在 RoboBaton 4P 硬件和配套系统上运行，具体见 demo 仓 `LICENSE_SCOPE.md`。 |
| 技术支持入口 | 微信：189-2619-5421 |

## 问题反馈清单

提交问题时建议包含版本、使用路径、执行命令、错误文本和必要日志摘要：non-ROS 附 `manifest.sha256` 校验结果、camera ID、RTSP URL、codec/fps 和 `ffprobe` 输出；ROS2 附 launch 命令、topic 名称、`robobaton_imu_rate_monitor` 输出和 `abi_manifest.sha256` 校验结果；UART 附设备节点、baud、mode 和接线说明。不要提交真实 IP、账号、凭据、内部路径、内部日志包或未公开验证资料。
