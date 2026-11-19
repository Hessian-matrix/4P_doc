# 版本更新记录

本文件记录 RoboBaton 4P 公开交付的用户可见更新，版本定义统一遵循 [文档版本政策](release-and-support.md#文档版本政策)。本页文档修订号不自动改变软件版本，也不等于 SO 的 SONAME/ABI 版本。

## 1.3.4 - 2026-11-17

软件补丁候选版本 `1.3.4` 汇总以下修复，尚未正式发布；文档修订独立选定为 `1.3.4`，两者同号不改变各自的版本政策。既有版本化下载 URL 和工件不变，旧下载包不因此包含这些修复。

### 改进与修复

- ICM real SO 为 `libicm42688.so.2.1.2`，SC132 real SO 为 `libsc132.so.2.0.2`；SONAME 分别仍为 `libicm42688.so.2`/`libsc132.so.2`，ICM ABI 2.1、SC132 ABI 2.0 及符号节点均不变。PRRTSP 修复 H.264 access unit 末包 marker，文件名仍为 `libprrtsp.so.2.0.0`、SONAME/ABI 不变；文件名不变不表示 ELF 字节未变。
- UART 正常停止时正确处理 `EINTR`，恢复原 termios 并清理 fd；断连仍返回失败。
- ROS2 环境 hooks 补齐 X5 ISP/媒体依赖库搜索路径；默认 FastDDS 每 participant 的 SHM segment 从 `512 MiB` 减至 `256 MiB`，topic QoS 不变。
- X5 JPEG 输出只移除紧随 SOI 的已知私有 APP9 段，保留其他元数据和编码图像数据，解码像素不变。逐相机图像 buffer 复用减少重复分配。
- IMU 修复 deque 事件生命周期、`CLOCK_MONOTONIC`/`CLOCK_MONOTONIC_RAW` 桥接的前后夹取读时与不确定度处理、旧锚点退役、会话重置和 GPIO 请求失败时的 fd 清理；不放宽时序或精度检查。
- SC132 修复 pipeline 所有权和失败路径清理；输出缩放先使用 VSE channel 0 的合法降采样，再由 Nano2D 完成剩余缩放和旋转，原生 `90` 度输出不再重复交换宽高。缩放仍覆盖整幅图像、不改变 FOV。
- 联合采集固定先启动相机、再启动 IMU，不再提供启动顺序选择；停止时反序（先 IMU、后相机），不把相机初始化负载计入 IMU 采集阶段。仅预览模式也在相机阻塞销毁前等待 IMU owner 退出，保持保存模式原有的 recorder 排空顺序。
- 相机触发统一为 `software_gpio`：non-ROS `--trigger-mode`、ROS2 `camera.trigger_mode` 和 producer `SC132_TRIGGER_MODE` 只接受该值；其他显式值在访问硬件前被拒绝，无别名或回退。ROS2 即使禁用相机也在任一硬件 owner 启动前校验此参数；producer 环境变量未设置或为空时使用默认值 `software_gpio`。同步中英文触发配置、时间戳合同和故障排查说明；GPIO417 脉冲、frame-set skew/timeout、载荷、QoS 和 SHM 合同不变。
- 自研运行库交付改为一份真实 ELF 加两级同目录相对符号链接；同步、non-ROS 打包与 ROS2 install 保留链接，verifier 严格检查文件类型和精确链接目标。链接布局本身不改变 ELF 内容或 SONAME/ABI。
- non-ROS 公开包保留版本、文件和精确链接绑定及来源摘要，不含构建路径；manifest 仍兼容 `sha256sum -c`。部署前使用 `--artifact-only`，工件检查不等于来源或签名认证。见 [部署、升级与回滚](development/deployment-and-upgrade.md)。
- ROS2 安装包移除交叉构建机路径；搬迁时仍须保留符号链接，并在目标板加载 ROS Humble 环境。
- 明确相机参数、数据完整性判据和故障诊断信息的使用说明，见 [保存数据](usage/save-data-guide.md) 与 [故障排查](troubleshooting.md)。

## 1.3.3 - 2026-10-21

本次为 1.3 系列内的软件补丁和文档修订，修复 IMU 采集链路问题，各软件版本与文档修订独立管理。

### 改进与修复

- non-ROS Demo 和 ROS2 package 更新为软件补丁版本 `1.3.3`，修复 IMU 采集链路问题，不新增公开功能或改变 ABI。
- ICM real SO 更新为 `libicm42688.so.2.1.1`；SONAME 仍为 `libicm42688.so.2`，ABI 2.1 不变。
- IMU 运行库调整 GPIO/FIFO 逐样本配对，避免积压触发不必要的整批重同步；FIFO 数据暂未就绪时限时等待，避免实时线程忙轮询；TMST 首次满足既有拟合要求后结束初始化。真实 GPIO 断序、配对超时、FIFO 溢出与时间戳精度检查仍保留，不保证硬件丢样或长期消费不足时零空洞。
- ROS2 将 IMU/温度发布移至独立线程，避免慢 publisher 阻塞采集回调；队列满或发布异常显式失败。`source` 指标按采集回调计数，不因发布积压而隐藏输入。
- ROS2 正常停止（含 `SIGINT`/`SIGTERM`）先停止采集并排空已接收样本，再关闭 ROS context。消息时间戳仍来自采集样本，不改为发布时刻；SensorDataQoS 不保证订阅端收到每条消息。
- Git 发布不自动更新目标板，也不替代目标板验收。

## 1.3.2 - 2026-10-10

本次为 1.3 系列内的构建与文档修订，各软件版本号保持不变。

### 改进与修复

- 修正 ROS2 显式工具链参数优先级及运行库来源，支持从独立 non-ROS 仓库生成并验证运行包。
- 补充 Ubuntu 22.04 x86_64 主机准备、五个 non-ROS 示例和 ROS2 节点/插件的完整构建步骤，见 [公开 Demo 源码编译](development/open-source-build.md)。构建与包验证不替代板端硬件验收。
- 统一文档版本定义与维护约束；文档修订号独立于软件版本，中英文构建从 `4P_doc/VERSION` 读取同一修订号。

## 20261009 工具链 - 2026-10-10

- 发布 [x5_4cam_cross_toolchain_20261009.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/x5_4cam_cross_toolchain_20261009.tar.gz)，补齐目标 ROS Humble、image_transport/pluginlib 及环境入口，固定包内编译器和 sysroot 查找路径。大小、SHA-256 和用法见 [公开 Demo 源码编译](development/open-source-build.md)。

## 1.3.1 - 2026-09-20

### 新增

- 运行包新增 `sensor_demo` 开机自启动脚本 `start_sensor_demo.sh`：无参数前台启动，`enable`/`disable`/`status` 管理开机自启动。自启动通过板端 `/userdata/startup.sh` 实现（系统 `S99auto_startup` 在 `/userdata` 挂载后执行），脚本只追加/删除自己带标记的块，可与 `wifi_setup.sh` 等内容共存；用法见{ref}`non-ROS Demo 使用：开机自启动 <non-ros-autostart>`。
- 发布板端软件 `v1.3.0` 配套的出厂系统镜像与烧录工具，支持出厂系统恢复和系统版本升级；镜像获取、烧录步骤与验收见{ref}`修复和升级：系统烧录 <system-flashing>`。

## 1.3.0 - 2026-09-16

### 新增

- 发布 non-ROS `mosaic_rtsp_demo`：把四路 SC132 `1280x1088` NV12 帧在 CPU 内合成为 `2560x2176` 单帧，经 `libprrtsp` 输出固定 H.264 RTSP；公开帧率集合 `25/30/40/50/60fps`，默认 `30fps`，固定地址 `rtsp://<X5_IP>:558/PRR`。应用细节、退出统计与资源占用见{ref}`non-ROS Demo 使用：四路拼接 RTSP（mosaic_rtsp_demo） <non-ros-mosaic>`。

### 改进与修复

- 发布更新版 SC132GS ISP 调优参数 `patch/sc132gs_tuning.json`，改善部分光照场景下的图像质量表现；使用方法与回滚见{ref}`修复和升级：ISP 图像质量修复 <isp-image-quality-fix>`。

## 1.2.0 - 2026-09-14

### 新增

- non-ROS `cam_demo`/`sensor_demo` 支持 VSE 硬件整幅缩放输出画布：`640x480`、`720x480`、`1280x720`，两种轴向写法均合法；缩放不改变 FOV，软件旋转（180/270）在缩放之后由 Nano2D 完成，外部旋转 `90/270` 的交付画布宽高交换。
- ROS2 图像节点帧率扩展到 `25/30/40/50/60fps`（默认 `30fps`），与 non-ROS/RTSP 公开集合对齐。
- `libsc132` real SO 从 `libsc132.so.2.0.0` 升级为 `libsc132.so.2.0.1`；SONAME 仍为 `libsc132.so.2`，ABI 节点 `LIBSC132_2.0` 不变。
- 文档增加 NTP、PPS 输入/UART7 IO 复用及 X5 master + Mid-360 slave 的 PTP 参考配置；PPS 固定使用当前产品组合中的 `/dev/pps2`。
- 更新部署校验、公开 API、版本兼容入口和时间同步边界。保存模式逐帧率的完整性与压力（stress）边界统一以{ref}`数据保存：帧率与压力边界 <persistence-fps-boundary>`为准。

## 1.1.1 - 2026-09-08


### 新增

- 相对v1.0.0，non-ROS `sensor_demo` 新增ROS1 bag v2.0保存，包含四路同步JPEG图像、相机信息、帧元数据、独立IMU和session状态。
- non-ROS `sensor_demo` 新增互斥的H.264 MP4 session保存模式，输出四路MP4、四路精确timestamp CSV、独立IMU CSV、相机参数、session status和publication receipt。
- 新增MP4 session到时间戳命名JPEG的Host离线转换工具，支持complete与recovery源且不会把partial升级为complete。
- ICM real SO从`libicm42688.so.2.0.0`提升为`libicm42688.so.2.1.0`，ABI minor为2.1；SONAME继续为`libicm42688.so.2`。既有函数保留`ICM42688_X5_2.0`节点，新增`icm42688_get_runtime_health()`使用`ICM42688_X5_2.1`节点，sample/config布局不变。
- 新增[保存数据](usage/save-data-guide.md)，覆盖整包校验、ROS1 bag/MP4配置、优雅退出、验收、离线转换和恢复。
- non-ROS 公开仓新增交互式 `scripts/wifi_setup.sh`，支持板载 Wi-Fi AP/STA 配置、状态查看、停用和可选开机恢复；新增[Wi-Fi 配置](getting-started/wifi-configuration.md)使用说明。

### 改进与修复

- 强化ROS1 bag和MP4的临时写入、partial/quarantine、原子no-replace发布、receipt、目录耐久化和崩溃恢复。
- 强化SC132、RTSP、IMU、writer和外部工具的停止顺序、callback ownership、超时进程组清理及错误传播。
- MP4 complete严格绑定完整四路inventory、四路等量非零帧、IMU final health和status/receipt identity。

### 已知限制

- ROS1 bag与MP4当前只能选择一种保存模式，不能在同一进程同时开启。
- MP4只支持H.264完整四路，不支持frame skip；板端需要`ffmpeg`，离线提取需要Host完整`ffmpeg`/`ffprobe`。
- v1.1.1 non-ROS相机与RTSP的公开帧率集合为`25/30/40/50/60fps`，默认`30fps`；ROS2图像节点为`25/30fps`。IMU支持`25/50/100/200/500/1000/2000Hz`。保存后端的参数接受、完整性和压力边界见{ref}`数据保存：帧率与压力边界 <persistence-fps-boundary>`。
- 当前相机触发合同只支持 `software_gpio`。
- non-ROS ROS1 bag 与 H.264 MP4 的完整保存判据和逐帧率边界见[保存数据](usage/save-data-guide.md)。

## v1.0.0 - 2026-08-06


### 新增

- non-ROS四目相机H.264/H.265 RTSP示例，默认四路`1280x1088@30fps`。
- 初始版本暴露`25/30/40/50/60fps`离散相机与RTSP配置。
- camera ID 0/1/2/3单路诊断、0/90/180/270度旋转及配置前置校验。
- ICM-42688 FIFO/TMST时间戳、`25/50/100/200/500/1000/2000Hz`离散ODR和non-ROS联合`sensor_demo`。
- ROS2 四路 NV12 raw、X5 硬件 JPEG compressed image 和 IMU topic 发布。
- ROS2 运行环境脚本、FastDDS SHM 配置、发布率指标和 IMU 频率检查工具。
- ROS2 install 根目录环境脚本 `robobaton_ros2_env.bash`，统一加载 underlay、overlay、FastDDS SHM profile 和日志缓冲设置。
- 所有自研SO提供`*_get_version()` C ABI；交付可执行文件提供无需硬件的`--version`。
- UART1/UART7 3.3V 硬件通信已通过 V1 验收；两个 UART 3.3V 供电脚对外设供电合计额定边界为 `500 mA`。

### 已知限制

- 40/50/60fps可用，但是当系统CPU压力过高的时候，可能会出现掉帧的情况，尤其是60fps。
- V1 稳定性和正式交付默认使用四路 `30fps`。
- 四路 `trigger` 只支持 `software_gpio`。
- `180`度旋转只在`30fps`配置下受支持。
