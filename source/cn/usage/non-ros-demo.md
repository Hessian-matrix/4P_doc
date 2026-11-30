# non-ROS Demo 使用

[`RoboBaton_4p_demo`](https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main) 是面向用户的 V2 non-ROS 公开源码仓库。联合入口 `sensor_demo` 提供四路 SC132 相机网页预览、ICM-42670-P 六轴/温度、惯性姿态预览，以及 ROS1 bag / H.264 MP4 录制；另有独立相机 RTSP、四路拼接 RTSP、IMU、UART 和 SocketCAN CAN 示例。

参数支持范围不等于任意负载下的持续吞吐或零丢失保证。请分别检查最终状态与实际数据，见{ref}`能力与验证边界 <capability-verification-boundary>`。

## 1. 目录和运行包

常用入口：

```text
<non-ros-demo-root>/
├── demo/                    # 可直接部署到 X5 /root/demo 的运行包
│   ├── cam_demo
│   ├── sensor_demo
│   ├── mosaic_rtsp_demo
│   ├── imu_reader_demo
│   ├── serial_port_demo
│   ├── can_demo
│   ├── start_sensor_demo.sh     # sensor_demo 启停、重启与开机自启动管理
│   ├── env.sh
│   ├── config/sensor_config.yaml
│   ├── bin/
│   └── lib/
├── config/sensor_config.yaml
├── include/
├── lib/
├── scripts/
└── src/
```

部署时完整复制 `demo/` 目录内容。顶层 `cam_demo`、`sensor_demo`、`mosaic_rtsp_demo`、`imu_reader_demo`、`serial_port_demo` 和 `can_demo` 是启动脚本，会设置运行所需的 `LD_LIBRARY_PATH`；真实 ELF 位于 `bin/`。

网页功能随 `sensor_demo` 启动，不是单独运行的 Demo。使用网页功能须部署完整匹配运行包，不只复制网页、单个可执行文件或动态库。

网页提供四路视频、六轴遥测、录制控制与应用启停。关闭网页不停止相机、原生 IMU 或设备录制，也不保证进程内存占用归零。更新时按[部署流程](../development/deployment-and-upgrade.md)校验并替换完整匹配运行包，再正常重启应用；自行编译见[源码编译](../development/open-source-build.md)。

## 2. 运行联合入口 `sensor_demo`

### 开机网页入口

随板预烧录的发布版系统已配置开机自动启动 `sensor_demo`。正常预览和录包不需要先 SSH 登录，也不要重复启动另一份程序：

1. 按{ref}`首次上电 <first-boot-web>`完成供电与网络连接，在同一可信局域网浏览器打开 `http://192.168.1.12/`；已修改地址时使用 `http://<设备IP>/`。
2. 等待设备连接，确认 CAM1～CAM4 画面持续更新、六轴遥测有效，再查看姿态或开始录制。页面连接成功不等于保存完整或硬件同步通过。
3. 需要录包时使用同一首页的“录制与保存”；停止录制后相机、IMU 与网页继续运行。切换应用或修改启动参数时，才按{ref}`启停与开机自启动 <non-ros-autostart>`正常停止整个应用。

```{figure} ../../image/4P_overview.png
:alt: RoboBaton 4P non-ROS 网页，包含四路相机、惯性姿态、六轴遥测和录制控制
:width: 100%
:align: center

non-ROS 联合入口的网页工作台（中文界面示例）。画面、数值、源参数与录制状态以当前设备为准。
```

网页可离线使用，不需要互联网、插件或摄像头/麦克风权限。默认开启 Web、关闭 RTSP；两种输出可同时启用，原生 IMU 采集不受网页预览开关影响。

**移动端效果预览**：手机或平板接入与板卡互通的同一局域网后，可直接用浏览器打开上述设备地址，无需安装 App 或 SSH 登录。窄屏面板纵向排列，可滚动查看四路相机、姿态与六轴数据；自动播放受限时点击“点击播放”。网络、WebRTC/H.264 解码支持和移动设备性能会影响流畅度，不保证任意手机四路同时流畅。连接步骤见{ref}`首次上电 <first-boot-web>`。网页录制仍保存到板端，不是手机本机录像。

**选择预览网口**：USB、有线和 Wi-Fi 客户端分别打开对应网口的板端 IPv4 地址。连接板卡热点后，可在板端用 `ip -4 addr show wlan0` 查看地址。默认监听 `0.0.0.0`，支持服务启动后配置的地址。新版 Web 运行包只在接收 HTTP 请求的板端地址上提供该会话的 WebRTC UDP 和被动 TCP 候选，不自动跨网口切换；更换网络或地址后，用新地址重新打开页面。显式绑定单个地址时只服务该地址。需要同时放通 TCP `80` 和 UDP/TCP `8189`，仅用于可信隔离网络。
UDP 媒体经该板端地址所属的接口发出；HTTP 和被动 TCP 仍使用系统路由。默认最多 8 路 WebRTC 视频会话，每颗相机最多 2 路，因此三个网页不能同时各看四路。

右上角语言按钮用 `CH` / `EN` 表示切换目标：中文页面显示 `EN`，英文页面显示 `CH`；默认中文，本浏览器允许本地存储时记住选择，存储被禁用时仍可在当前页面切换。切换更新文案、动态状态和无障碍提示，不刷新页面、不打断视频或遥测，不重置录制选项、设备录制或已接受的陀螺零偏。刷新仍按下文恢复选项默认值并清除校准，但会保留可存储的语言选择。“在线文档 / Online Docs”随当前语言在新标签页打开[中文文档](https://4p-docs.readthedocs.io/zh-cn/4pv2.main/)或[英文文档](https://4p-doc-en.readthedocs.io/en/4pv2.main/)；访问在线文档需要互联网，设备页面和切换不依赖互联网。会话 ID、输出路径、API 状态码和设备原始错误保留原值。

### 首页功能与操作

所有功能集中在**同一首页**，无需在相机、IMU、诊断和录制页面之间切换。

| 首页区域 | 功能与操作 |
| --- | --- |
| 顶部实时摘要 | 查看相机连接数、源采集状态、原生/预览采样率和传感器温度；连接与采集状态分别判断。 |
| 相机 | CAM1～CAM4 以 2×2 网格显示，标题旁显示源分辨率、帧率和编码；双击画面放大/还原。 |
| 惯性姿态 | 查看板体坐标示意、Roll/Pitch/相对 Yaw、自动静置零偏估计状态；可手动“静置校准零偏”或“重置相对航向”。只影响浏览器预览。 |
| 六轴原始遥测 | 查看 X/Y/Z 加速度（`m/s²`）、角速度（`rad/s`）与最近 1 秒趋势；底部显示原生/预览采样率、样本序号和温度。 |
| 录制与保存 | 选择 ROS bag 或 MP4、运行目录/eMMC 或 TF，开始/停止录制、查询状态，查看设备计时时长和已写入量；展开详情查看输出路径和最终结果。 |
| 运行诊断 | 在工作区下方展开源状态、各路浏览器接收/解码、帧率与丢包信息；浏览器未报告的字段显示 `unknown`。 |

宽屏 **≥1440px**（CSS 像素）时，相机、姿态、六轴、录制四列等高并排；**1100–1439px** 时录制位于前三列下方，**768–1099px** 时相机/录制各占整行、姿态/六轴并排，小于 **768px** 时全部堆叠。宽度 **≥1440px** 且高度 **≥680px** 时工作区紧凑铺满视口、面板内部滚动；其余窗口正常页面滚动。

相机网格和单路放大按源比例完整显示，不裁剪或拉伸，源画面黑边保留。键盘聚焦画面后按 Enter/空格也可放大或还原；`Esc` 只返回网格，不停止录制。若浏览器阻止自动播放，点击画面中的“点击播放”。界面 CAM1～CAM4 对应 `camera_id` 0～3，API、录制文件名和索引使用这些 ID；并排画面不证明显示同步或 FSYNC 精度。

切换语言、放大画面、展开/折叠高级选项、详情或诊断都不打断视频、遥测或姿态预览，不改变设备录制，也不清除当前页面已接受的零偏。**刷新恢复浏览器本地录制选项默认值并清除姿态零偏，但不会停止设备录制**；重新打开后查询真实状态。网页不提供相机分辨率、帧率、曝光或 IMU 原生采样率控制；这些启动参数在 YAML/CLI 配置后重启应用生效。独立 FSYNC 诊断可通过启动配置控制，不提供相机帧关联。

### 网页控制录制

使用首页常驻的“录制与保存”卡片，无需重启应用即可连续录制多个会话：

1. **选择格式和存储**：ROS bag 保存 JPEG 图像消息、相机信息及原生 IMU；MP4 保存四路 H.264 视频、时间戳索引、原生 IMU CSV 和 sidecar，不是网页屏幕录像。运行目录/eMMC 和 TF 均写在设备端，不是浏览器下载目录。
2. **按需调整高级选项**：普通录制可保持默认值。bag 可设置图像隔帧和最小丢组间隔，MP4 不支持隔帧；约束见下文。
3. **开始并观察**：点击“开始录制”，等待设备确认，查看实际录制状态、设备计时时长和已写入量。表单会检查实时状态与设备能力；状态缺失/过期、命令待确认或结果不确定、设备不允许开始时，不可开始录制。
4. **停止并核对**：点击“停止录制”后等待排空和封装，展开“录制详情与使用说明”核对输出路径、最终结果及完整性。停止请求被接受不等于文件完成，不要在收尾期间断电。

“已写入”使用十进制 MB 显示，达到 1 GB 后自动切换为 GB，保留两位小数（1 MB = 1,000,000 B，1 GB = 1,000,000,000 B）。仅显示单位换算；设备统计和 API 的原始字节计数不变。

“高级选项”默认折叠，内含图像隔帧与最小丢组间隔（默认分别为 0 和 10）；需要修改时再展开。另一默认折叠的“录制详情与使用说明”包含可用空间、丢弃组数/编码帧数、最终结果、会话 ID、实际格式/存储、设备输出路径、完整性/清理、健康范围及使用边界。**实际错误、命令结果不确定和停止排空/封装提示始终位于折叠区外**，不需要展开才能看到。隐藏的高级值无效时，会展开“高级选项”并显示校验提示。折叠不重置选项；选择仅保留在当前页面，**刷新后恢复页面默认值，不会持久化**。

要停止录制，在常驻卡片中点击“停止录制”，随后等待设备排空和封装；只有设备最终返回 `published_complete`、`data_complete=true` 和 `cleanup_complete=true` 才表示本次会话完整发布，可展开“录制详情与使用说明”查看最终结果及完整性字段。录制停止后相机、IMU 与预览继续，可再次开始另一会话。

网页不能指定任意路径：“运行目录 / eMMC”固定使用绝对路径 `/root/demo/save_data`，不从可执行文件位置推导；bag 为 `/root/demo/save_data/session-<id>.bag`，MP4 为 `/root/demo/save_data/session-<id>`。TF 仍固定为已挂载的 `/mnt/sdcard/recordings`；会话名由设备分配。MP4 要求四路 H.264 编码且不支持隔帧；bag 保留严格丢组间隔，隔帧为 1 时间隔必须为 2。同一时间只能运行一个 bag 或 MP4 会话。

TF 必须实际挂载在 `/mnt/sdcard`，缺卡或未挂载会明确失败，**不会退回 eMMC**。开始时要求至少 64 MiB 可用空间，不保证整个录制期间空间充足；先在详情中检查空间。网页固定路径不受 YAML `save_data.save_path` 改写；需要自定义路径时使用命令行或 YAML 启动录制。

CLI/YAML 的 `save_data.save_path` 及默认 `/root/demo/save_mp4/` 不变。已有数据保留在原目录，不会自动移动或删除；固定目录仍受既有符号链接安全检查约束，不能用符号链接绕过路径限制。

关闭网页或断网不会停止录制；重新打开页面并查询实际状态。命令超时不代表设备未执行，不要盲目重发。录制/存储故障结束本次会话并报告失败或 partial，源故障仍可能停止采集。保存读取原生 IMU，不使用网页降频/姿态滤波数据；动态 MP4 的健康范围 `callback_window` 只覆盖本次录制，不证明整个应用会话均无损。启动参数 `--record-bag`、`--record-mp4-dir` 和 YAML `save_data` 自动录制保留；启动自动 MP4 应正常退出应用收尾，不要通过网页提前停录，见{ref}`数据保存 <startup-mp4-web-stop>`。

**此页面没有身份认证。** 能访问设备的局域网用户可以开始写盘或停止会话；同源校验不是用户认证。仅用于可信隔离 LAN，不要暴露到公网或不可信网络。更新需成套重建运行包并正常重启应用；不能只替换网页或单个 ELF。

### 六轴预览与运行诊断

相机、IMU 遥测和保存分别观察：网页能打开但无视频时，检查是否使用 H.264、TCP `80` 与 UDP/TCP `8189` 是否可达，以及每路播放/连接状态；页面报连接或遥测过期时先查设备状态。不要通过停止 `cam-service` 或重复启动应用来恢复网页。需要维护时按{ref}`启停与开机自启动 <non-ros-autostart>`检查本包状态和日志。

- 六轴为设备坐标系 X/Y/Z，单位 `m/s²` 和 `rad/s`，不是姿态角。预览最多 `50Hz`，不改变原生采样或保存；主动抽取不是源丢样。超过 `500ms` 无新遥测标记失效；预览序号缺口不能单独归因为源丢样。页面并排播放不证明四路显示或相机/IMU 同步，趋势图不用于频谱/标定。
- 趋势固定显示最近 **1 秒**，无时间窗下拉选项。加速度与角速度分别成图，每张图的 X/Y/Z 共用时间轴和纵坐标；纵轴上下限随当前窗口的三轴数据统一自动调整，标注数值刻度，保留原始绝对值，单位见加速度 `m/s²` / 角速度 `rad/s` 标题；横轴为距浏览器当前时刻的秒数。没有均值平滑、扣重力或扣零偏；接收间隔超过 `250ms` 时断线，不外推缺口。只改变有界预览，不改变采样、保存、姿态或连接。紧凑桌面空间不足时在遥测面板内滚动。
- 趋势图保留完整刻度；空间不足时在遥测面板内滚动，不裁剪视频或曲线。
- 姿态卡片使用最多 `50Hz` 的滤波六轴输入，显示 Roll/Pitch/相对 Yaw 与设备正轴；原始六轴显示、原生采样和保存数据不变。姿态不可用时显示明确状态，六轴和视频可继续；静置零偏校准与精度边界见下文。预览输入字段见[数据合同](../development/data-contracts.md#web-姿态预览输入)。
- 硬件解码取决于浏览器、操作系统、驱动和可用解码资源；`unknown` 表示浏览器未报告解码方式，不保证所有浏览器或客户端负载均兼容。
- 页面无身份认证，所有可达用户可能看到视频/IMU；仅用于可信隔离 LAN。HTTP 页面、信令与遥测无传输真实性保护，SRTP 不保护 HTTP 信令；公网或不可信网络须另行配置 HTTPS、认证与访问控制。

### 姿态预览与静置零偏校准

姿态预览使用低通滤波减少高频振动抽样混叠；默认 `800→50Hz` 时约有 `64ms` 低频延迟，运动响应不等于原生采样响应。原始数值和趋势不变，静置检查仍会拒绝强振动或无效数据，不外推缺失样本。字段与时间连续性说明见[数据合同](../development/data-contracts.md#web-姿态预览输入)。

世界 +Z 向上，姿态按当前重力初始化；运动加速度超出重力范围时，倾角修正受限。首次使用、进入新数据源会话或刷新页面后，将**实际设备保持完全静止**，页面会在约 **3 秒**连续、稳定的遥测后自动初始化三轴陀螺零偏，无需先点击按钮。检测到运动、强振动、数据稀疏或时间缺口时会重新等待静置，检测到运动期间不学习。

已有零偏后，自动更新要求完整约 3 秒静置窗口的**平均残余角速度向量模长 ≤0.002 rad/s（约 0.11°/s）**，并继续通过上述质量检查。更新采用 **6 秒时间常数**的指数跟踪以跟随缓慢零偏变化；接受自动估计不重置航向、不使姿态跳变。温度变化后可先让设备静置等待跟踪，也可手动重估。

噪声过大时会延后自动跟踪更新，不冻结航向。无效六轴、姿态输入或时间字段会中断尚未完成的自动估计和手动校准，同一会话已接受的零偏保留。

姿态状态区提示自动静置估计的等待/采集进度及已估计/跟踪状态；这些状态只表示检查结果，不证明设备确实静止或绝对航向准确。Yaw 始终只是相对航向，精度边界见下文。

“静置校准零偏”按钮仍可显式手动重估：

1. 将**实际设备保持完全静止**，不要旋转或移动设备；仅让网页模型看起来静止不够。
2. 点击“静置校准零偏”，继续保持设备静止约 **3 秒**，直到页面报告成功或拒绝。
3. 若因运动、不稳定或数据稀疏被拒绝，保持静止、等待遥测稳定后重试。强振动也可能导致拒绝；失败不会覆盖此前已接受的零偏。

手动重估同样要求连续、稳定的静置数据；不合格时保留此前已知零偏。**姿态会扣除已接受的三轴零偏，但不会冻结静止时的 Yaw 或将小角速度直接置零。** 自动跟踪只在完整合格的静置窗口后更新零偏。

“重置相对航向”按当前重力重新初始化姿态，不把倾斜归零，在同一应用会话内保留已接受的零偏。超过 `500ms` 无有效姿态时冻结模型；重连或时间戳不递增/间隔超过 `250ms` 后重新对齐。时间不连续会取消尚未完成的候选窗口/手动校准并重新初始化姿态，但同一数据源会话内已接受的零偏保留；新数据源会话或刷新页面会清除零偏，之后静置约 3 秒可自动重新估计。

六轴数据无法完全区分零偏与匀速慢转：自动跟踪可能吸收低于上述门限的缓慢残余转动；首次估计或手动校准同样必须确保设备真实静止，不能仅靠质量检查判断静止，也不保证完美运动检测或保留任意慢转。校准后 ≥0.005 rad/s（约 0.29°/s）的真实转动仍应可测，不应被当作零偏消除。没有磁力计等外部航向参考，Yaw 不可观测且仍会漂移；不提供绝对或无漂移航向，不用于导航，也不代替完整传感器标定。运动加速度、振动、剩余偏置与遥测抽取均影响精度；此功能仅供预览。

修改网页或姿态预览源码后，请按[源码编译指南](../development/open-source-build.md)重建并成套更新运行包，再正常重启应用。

应用更新后按运行包清单核验版本与配置。


### 手动运行与网络输出

以下为 SSH 维护和参数覆盖用法，不是开机网页使用的前置步骤。手动启动前正常停止本包后台实例，保持 `cam-service` 运行：

```bash
cd /root/demo
./start_sensor_demo.sh stop
./sensor_demo
```

下列命令是互相独立的启动示例；每次先在前台按 Ctrl-C 正常退出上一实例，或按上述脚本停止后台实例：

```bash
./sensor_demo --sample-rate-hz 1600
./sensor_demo --print-rate-hz 50 --print-metrics
./sensor_demo --diagnostics
```

```bash
./sensor_demo --no-web --rtsp    # 仅 RTSP，端口/路径保持原合同
./sensor_demo --web --rtsp       # 同时开启 Web 与 RTSP
./sensor_demo --no-web --no-rtsp  # 关闭两种网络输出，保存仍独立生效
./sensor_demo --web-port 8080    # 显式备用 HTTP 端口，访问 IP:8080
```

- 默认 HTTP 为 TCP `80`，WebRTC 媒体为 UDP/TCP `8189`；仅放通 HTTP 不能保证视频可达。RTSP 开启后使用原端口与路径。`cam_demo`、拼接 demo 和 ROS2 默认不受此切换影响。
- `rtsp.bps/codec` 同时适用于 Web 与 RTSP；Web 视频仅支持 H.264。H.265 显示 unsupported、不静默转码，HTTP/IMU 可继续。MP4、bag 与 tee 不受网络开关控制；两种网络输出关闭后，仍采集相机与 IMU。
- 端口冲突、Web 退出或慢客户端只使 Web 降级，不抢占服务、不把 RTSP 当隐藏兜底、不降低原有保存完整性要求。源采集故障仍执行原失败策略。网络恢复自动建立新会话，等待真实关键帧；仅停止的画面不能证明源已停止。
- 网络拥塞可能导致受影响的预览丢帧并等待下一关键帧，持续不可达可能触发重连，不改变设备录制。
- 关闭备用连接不影响仍在使用的媒体连接，关闭活动连接可能触发重连。每个 WebRTC 会话最多接纳 64 个不同的远端协议/地址端点，达到上限后拒绝新端点，不驱逐已接纳端点或其他会话。这不表示支持 64 个网页，也不保证无重连或长期零丢帧。

退出时会输出 IMU 摘要：

```text
SENSOR_IMU_RESULT samples=... invalid=... timestamp_duplicates=... timestamp_regressions=... set_odr_hz=... timestamp_hz=... acquisition_hz=... acquisition_valid=...
```
相机 realtime 与保存/ROS2 输出时间允许墙钟回拨；IMU 独立 CLI 统计使用原生 MONOTONIC，不能将两者混用。另查序号、最终健康摘要及实际载荷，不用赋时频率代替采样/完整性判断。

`--imu-sample-drop-policy allow-counted` 为默认策略：六轴载荷无效时计数丢弃，继续采集；`strict` 遇无效载荷即失败。设备、数据格式或时间诊断不一致以及硬件错误在两种策略下均停止。host 无物理误差上界；tmst 的 `200µs` 时间映射准入上限不是物理精度保证。`--imu-start-order camera-first|imu-first` 只控制启动顺序，默认 `camera-first`，不改变时间戳合同。

(non-ros-yaml)=
## 3. YAML 配置

`sensor_demo` 启动时读取 `DEMO_DIR` 目录下的 `config/sensor_config.yaml`；未设置该环境变量时以当前目录为基准。命令行参数优先于 YAML。

默认配置结构：

```yaml
camera_timestamp_path: official
imu_timestamp_mode: host
camera:
  # width/height: 1280x1088（默认）、640x480、720x480 或 1280x720，任一轴向
  width: 1280
  height: 1088
  fps: 30
  rotate: 0
  auto_exposure: true
  exposure_time_us: 2000
  test_exposure_midpoint: false
rtsp:
  enabled: false
  bps: 4000
  codec: h264
  url: /PRR
web:
  enabled: true
  listen_address: 0.0.0.0
  port: 80
  imu_push_hz: 50
  max_video_sessions: 8
  max_imu_clients: 2
imu:
  sample_rate_hz: 800
  print_rate_hz: 10
  print_metrics: false
save_data:
  save: false
  format: mp4
  save_path: /root/demo/save_mp4/
  skip: false
  drop_min_interval: 10
```

边界：

- 顶层 `camera_timestamp_path` 接受 `official`（默认）或 `observer`；顶层 `imu_timestamp_mode` 接受 `host`（默认）或 `tmst`，不能放在 `camera`/`imu` 下。CLI `--camera-timestamp-path`、`--imu-timestamp-mode` 覆盖 YAML。切换必须停止后重启，无热切换或失败回退；非法值在硬件启动前拒绝。

- `camera.width` / `camera.height` 支持 `1280x1088`（默认）、`640x480`、`720x480`、`1280x720`，两种轴向写法均合法，其余值在启动相机前拒绝。
- 完整四目路径固定为四路；单颗 sensor 诊断使用 `cam_demo --camera-id`。
- non-ROS公开帧率集合为25/30/40/50/60fps；默认`30`，其他值在启动相机前拒绝。
- `camera.auto_exposure` 是布尔值，默认 `true`：忽略曝光时长，使用自动曝光。设为 `false` 后使用 `camera.exposure_time_us`（默认 `2000`），各路增益固定 `1x`，适合需要固定曝光设置的采集。
- `camera.exposure_time_us` 必须是 `1..4294967295` 的整数微秒值；零、负数、小数、溢出和尾随文本均拒绝。实际可用范围取决于配套系统，相机配置失败即启动失败，不静默回退自动曝光。仅启动时生效，修改后须停止并重启。
- `camera.test_exposure_midpoint` 默认 `false`；改为 `true` 并重启 `sensor_demo`，图像时间戳使用“触发时间＋半曝光时长”的估算曝光中点。显式 YAML 值优先于 `SC132_TEST_EXPOSURE_MIDPOINT`；配置省略此字段时沿用环境变量（未设置则关闭）。不影响 IMU 时间戳或 bag record time。ROS1 bag 对齐读取图像 `header.stamp`，不要再加半曝光。曝光不可用时停止采集，不宣称已校准的真实曝光中点，详见 {ref}`数据合同 <test-exposure-midpoint>`。
- `rtsp.codec` 支持 `h264` 和 `h265`。
- `web.enabled`、`rtsp.enabled` 独立，CLI `--web/--no-web`、`--rtsp/--no-rtsp` 优先。Web 限额为每 camera 最多 2、全局最多 8 视频会话与最多 2 SSE 订阅；`imu_push_hz` 为 `1..50`，低 ODR 不补点；配置在重启应用后生效，不提供网页硬件控制。
- IMU 原生采样率支持 `25/50/100/200/400/800/1600Hz`，默认 `800Hz`；其他值明确拒绝，不会重采样。
- `save_data.format` 默认是 `mp4`，同时支持 `rosbag`；保存路径必须是绝对路径。

`save_data.save: false` 表示启动时不自动录制，不会禁用网页录制。改为 `true` 时按 YAML 指定的格式与绝对路径开始会话；网页可请求停止，但{ref}`启动自动 MP4 的提前停录限制 <startup-mp4-web-stop>`仍适用。YAML 的自动录制设置与网页固定存储选择是两套入口，网页选择不会写回 YAML。

### 手动曝光示例

在现有 `camera` 段中修改以下两项后重启 `sensor_demo`；恢复自动曝光设为 `auto_exposure: true`：

```yaml
camera:
  auto_exposure: false
  exposure_time_us: 2000
```

相机采集支持启动环境变量 `SC132_AUTO_EXPOSURE=1|0` 和十进制 `SC132_EXPOSURE_TIME_US`；`sensor_demo` 的 YAML 显式值或默认值始终覆盖继承环境。手动曝光与 `camera.test_exposure_midpoint` 独立，不改变时间戳模式，也不证明实际生效帧或真实曝光中点。详见 {ref}`手动曝光合同 <manual-exposure>`。

### 四种时间戳组合

四种组合使用同一应用，只改变相机与 IMU 的时间戳选择。每次只运行一条，正常退出后再选择另一条：

```bash
./sensor_demo --camera-timestamp-path observer --imu-timestamp-mode host
./sensor_demo --camera-timestamp-path observer --imu-timestamp-mode tmst
./sensor_demo --camera-timestamp-path official --imu-timestamp-mode host
./sensor_demo --camera-timestamp-path official --imu-timestamp-mode tmst
```

使用 YAML 时，从下表选择一行，在 `config/sensor_config.yaml` 设置两个顶层键，再运行不带 selector 覆盖的 `./sensor_demo`：

| 组合 | `camera_timestamp_path` | `imu_timestamp_mode` |
|---|---|---|
| 默认：Official + host | `official` | `host` |
| Official + sensor TMST | `official` | `tmst` |
| Observer + host（显式诊断／精度） | `observer` | `host` |
| Observer + sensor TMST（显式诊断／精度） | `observer` | `tmst` |

直接使用相机库时，可在启动前通过 `SC132_TIMESTAMP_PATH=official|observer` 选择，未设置时默认 `official`。official 提供同帧触发时间估计；有界 timing validity 为 `0`、uncertainty 为 `UINT32_MAX` 表示精度未知，不表示图像无效或已物理同步。显式 observer 是诊断／精度选项，要求满足 `500µs` 捕获窗口与 `200µs` 输出投影准入上限，超出时停止；这些限制不用于终止 official 采集。host 保留 MONOTONIC 主机时间估计，物理误差未知；tmst 另提供 RAW 样本时间映射，保留原始 MONOTONIC，其 `200µs` 映射准入上限也不是物理精度保证。时间信息无效、设备或传输故障仍会失败，不自动回退，不承诺任意负载无退出。所有组合均提供独立 FSYNC 诊断，但不提供自动相机帧关联。字段与时钟域见[数据合同](../development/data-contracts.md)。

**每种组合的系统前提：**使用与本运行包兼容的配套交付系统；升级应用不会升级系统。启动前核对运行包与配置，启动后确认 IMU 数据持续更新；报告系统不兼容时保留完整错误，按[兼容性说明](../getting-started/product-and-compatibility.md)核对。支持的组合不等于任意负载或时长已验证，见{ref}`初版运行包与验证范围 <public-runtime-acceptance>`。

(non-ros-save)=

## 4. 保存四路图像与 IMU

正常开机使用优先按上面的[网页控制录制](#网页控制录制)操作。完整整包校验、ROS1 bag/MP4 互斥配置、优雅退出、结果验收、离线转换和恢复流程见[保存数据](save-data-guide.md)。下面是需要自定义路径或无人值守启动时的命令行用法，执行前先正常停止已有 `sensor_demo`。

ROS bag 保存适合保留 JPEG 图像帧、相机参数和 IMU 数据：

```bash
cd /root/demo
./start_sensor_demo.sh stop
./sensor_demo --record-bag /root/save_demo/record.bag
```

MP4 保存四路 H.264 视频和 IMU CSV，无需开启 RTSP 网络输出：

```bash
cd /root/demo
./start_sensor_demo.sh stop
./sensor_demo --record-mp4-dir /root/save_demo/mp4_session
```

MP4 模式要求 `rtsp.codec: h264`、完整四路 camera mask `0x0f`，且不能同时启用 `--record-bag` 或 `record-frame-skip`。配置的 final 输出目录不得以 `.partial` 结尾；如果目标目录或同名 `.partial` 已存在，程序会自动写入同级 `<目录名>-YYYYMMDDTHHMMSSZ[-NNNN]`，退出摘要 `SENSOR_MP4_RESULT path=` 给出真实目录。

当前 MP4 session 包含 `camera0.mp4`～`camera3.mp4`、四路 `cameraN_timestamps.csv`、扩展 `imu.csv`、`exposure.jsonl`、`camera_params.yaml`、`session_status.json` 和 `publication_receipt.json`。FSYNC 诊断列保存在 `imu.csv`，不生成独立 sidecar。图像 CSV 是微秒量化的 realtime 组时间；逐路输入观测见 exposure sidecar。IMU CSV 的 `sample_realtime_ns` 来自输出桥，同时保留 MONOTONIC、RAW、burst/sequence/generation、来源及桥基点/半宽；见[数据合同](../development/data-contracts.md)。`.partial` 仅用于恢复。

离线转换 JPEG 数据集时，在开发机使用公开 demo 仓中的脚本：

```bash
python3 scripts/rosbag_extract.py /root/save_demo/record.bag /data/record_dataset
python3 scripts/mp4_extract.py /root/save_demo/mp4_session /data/mp4_dataset
```

## 5. 单独运行相机 RTSP

自启系统上先执行 `./start_sensor_demo.sh stop` 正常停止联合入口，再运行独立相机 Demo；不要停止 `cam-service`。

```bash
cd /root/demo
pgrep -a cam-service
./cam_demo
```

默认行为：四路、`1280x1088`、`30fps`、H.264、RTSP path `/PRR`。

常用参数：

```text
--fps <25|30|40|50|60>
--codec <h264|h265>
--rotate <0|90|180|270>
--bps <kbps>
--url <path>
--trigger-mode vin_lpwm
--camera-timestamp-path <observer|official>
--diagnostics
--max-skew-ns <ns>
--frame-timeout-ms <ms>
```

Trigger 模式状态：

| 模式 | 当前状态 |
|---|---|
| `vin_lpwm` | 唯一支持的模式，VIN LPWM 硬件触发；其他值拒绝。 |

限制：`--width/--height` 接受 `1280x1088`（默认）、`640x480`、`720x480`、`1280x720`，两种轴向写法均合法，其余组合拒绝；缩放覆盖完整画面，不改变 FOV。`--rotate 180`只支持`30fps`，不支持`25fps`、`40fps`、`50fps`和`60fps`。对外 NV12/RTSP 画布在旋转 `0/180` 时宽高不变（如 `1280x1088`、`640x480`），旋转 `90/270` 时宽高交换（如 `1088x1280`、`480x640`）。相机、RTSP、ROS1 bag和H.264 MP4使用同一`25/30/40/50/60fps`公开帧率集合。

默认四路 RTSP：

```text
CAM1 / cam0 -> rtsp://192.168.1.12:554/PRR
CAM2 / cam1 -> rtsp://192.168.1.12:555/PRR
CAM3 / cam2 -> rtsp://192.168.1.12:556/PRR
CAM4 / cam3 -> rtsp://192.168.1.12:557/PRR
```

其中 CAM1/CAM2/CAM3/CAM4 是板上物理丝印，cam0/cam1/cam2/cam3 是软件相机 ID。
以上使用出厂默认 IP；板卡地址已修改时替换 URL 中的地址。

单颗 sensor 诊断：

```bash
./cam_demo --camera-id 0 --diagnostics
./cam_demo --camera-id 1 --diagnostics
./cam_demo --camera-id 2 --diagnostics
./cam_demo --camera-id 3 --diagnostics
```

每次只运行一个 `cam_demo`。该模式用于排查单颗 sensor、FPC、供电、I2C 和 MIPI/VIN 链路，不代表 2 路或 3 路组合能力。

`cam-service` 是相机运行依赖，保持其运行。切换 `sensor_demo`、`cam_demo` 或用户自研相机应用前，先正常退出旧相机应用，避免 camera/VIO/编码资源冲突。

(non-ros-mosaic)=

## 6. 四路拼接 RTSP（mosaic_rtsp_demo）

`mosaic_rtsp_demo` 将四路 SC132 `1280x1088` 画面拼成一张 `2560x2176` 图像，并输出固定 H.264 RTSP 视频。

```bash
cd /root/demo
./mosaic_rtsp_demo
./mosaic_rtsp_demo --fps 40
./mosaic_rtsp_demo --fps 50
```

固定 RTSP 地址：

```text
rtsp://<x5-ip>:558/PRR
```

该程序为固定形态，不提供相机分辨率、码率、编码或 RTSP 端口/路径配置：

- 固定四路、H.264、8000kbps、正装方向，输出 `2560x2176`，RTSP 端口 `558`、path `/PRR`。
- `--fps` 支持 `25|30|40|50|60`，默认 `30`。

退出时输出运行统计：

```text
queue_full_drop=... invalid_group=... copy_failure=... send_failure=...
retain_release_balance=... copy_duration_avg_ms=... send_duration_avg_ms=...
```

- `retain_release_balance=0` 表示退出时没有尚未归还的帧；非零时保留日志排查。
- `queue_full_drop`、`invalid_group`、`copy_failure`、`send_failure` 为 `0` 表示运行期间无队列丢弃、无无效帧组、无合成或发送失败。
- `copy_duration_avg_ms`、`send_duration_avg_ms` 为合成与 RTSP 发送的帧耗时均值，用于判断档位余量。

与 `cam_demo`/`sensor_demo` 一样，`mosaic_rtsp_demo` 独占四路相机资源，运行前先退出其他相机应用，并保持 `cam-service` 运行。

## 7. 单独运行 IMU

先正常停止 `sensor_demo` 等已占用 IMU 的应用，再运行独立 IMU Demo；停止网页录制不会释放 IMU 设备。

```bash
cd /root/demo
./imu_reader_demo
./imu_reader_demo --sample-rate-hz 1600 --count 10000
./imu_reader_demo --imu-timestamp-mode tmst --print-metrics
```

默认按 `10Hz` 打印抽样记录；程序仍消费全部 IMU 样本。需要看指标时使用：

```bash
./imu_reader_demo --print-metrics
```

正常停止后，`imu_reader_demo` 输出一条 `IMU_RUNTIME_HEALTH final=yes`，包含会话有效性、采集与应用接收样本数、输出丢弃和最终采集诊断计数。日志输出为尽力输出，缺失摘要不能判定健康通过。`--print-rate-hz 0` 只关闭样本打印，不关闭最终摘要；字段判读见[数据合同](../development/data-contracts.md#imu)。

关键字段：

- `sample_monotonic_ns`：MONOTONIC 主机时间估计，独立 CLI 不转 Unix 时间；`sample_seq` 为序号。`TIME_BASE domain=monotonic` 明确本地时钟域。
- `timestamp_mode`、`fifo_tmst`、`sample_raw_ns`、`timestamp_uncertainty_ns`：模式和原始 FIFO low16；host 的 RAW sample 为零、不确定度 `UINT32_MAX`，tmst 增加映射 RAW sample 与计算不确定度，不覆盖 MONOTONIC。独立输出两模式均不转 Unix 时间。
- `accel_mps2`：加速度，单位 `m/s^2`。
- `gyro_rps`：角速度，单位 `rad/s`。
- `--print-metrics` 输出 generation、evidence、source、packet/burst flags、MONOTONIC 观测、独立 RAW burst 完成值、估计周期与 MONOTONIC 差值；RAW 与 MONOTONIC 不可直接作差。

V2 `accel_mps2` 按 `[X, Y, Z]` 输出；PCB 安装方向和符号尚待实板六面/旋转验证，当前不声明相对于主板或相机的正负轴及坐标变换。

公共库、独立 demo 与当前仓内默认 YAML 均为 `800Hz`；CLI 可显式覆盖 YAML。不要把硬件支持档位、默认值与现场修改后的实际配置混为同一值。

IMU 缓冲容量默认 `4096`，接受 `256..8192` 的 2 次幂；watermark 固定 `1`。两种时间戳模式均支持上述七档原生采样率与独立 FSYNC 诊断。使用与应用兼容的配套交付系统，不要混装其他来源的系统组件。


启动因权限或系统配置失败时，保留完整错误，核对配套系统与运行权限，不自行更改中断或系统调度设置。时间戳不保证物理精度或零丢样。

## 8. 串口 Demo


UART1/UART7 逻辑电平为 `3.3V`，设备节点为 `/dev/ttyS1`、`/dev/ttyS7`；DEBUG_UART 为 `1.8V`，不适用于 `serial_port_demo`。UART1 为 CN1 GH1.25 4pin，UART7 为 CN2 GH1.25 5pin；UART7 的 4 号针为独立 PPS 输入，无需切换 RX/TX。针号与线序见{ref}`接口接线示意图 <wiring-diagram>`。供电脚额定负载和热插拔条件仍待确认，默认断电接线，不接适配器 VCC，不反灌；见[硬件连接与安全](../getting-started/hardware-and-safety.md#uart)。

```bash
cd /root/demo
./serial_port_demo
```

默认配置是 `/dev/ttyS1`、`115200`、`txrx`。常用示例：

```bash
./serial_port_demo --port /dev/ttyS1 --mode tx --baud 115200 --text "hello-x5"
./serial_port_demo --port /dev/ttyS7 --mode rx --baud 115200
./serial_port_demo --port /dev/ttyS1 --mode txrx --baud 115200 --count 10 --text "ping"
./serial_port_demo --port /dev/ttyS7 --mode echo --baud 115200
```

等待串口接收时，收到 `SIGINT` 或 `SIGTERM` 会正常退出并恢复串口设置；其他信号不延长接收超时，I/O 错误会报告失败。

## 9. 验证建议


- 网页：确认四路实际画面持续更新、六轴有效、姿态状态可用；展开运行诊断检查接收与解码信息。显示 `unknown` 不代表软件或硬件解码已经通过。
- RTSP：仅在显式开启 RTSP 或运行 `cam_demo` 时用 `ffprobe`/播放器检查四路 codec、分辨率和帧率；默认网页模式不要求 RTSP 端口存在。
- 录制：按设备最终结果、完整性/清理字段与实际文件检查，不用开始/停止按钮确认或已写入量代替完整性判据，详见[数据保存](save-data-guide.md)。
- IMU：正常停止应用后检查最终健康计数、样本序号和实际载荷；跨系统校时的 realtime 回拨不能单独判为硬件时序错误。
- 运行包与资源：始终整包部署，不混用同名 `.so`；切换相机/IMU 应用前正常退出旧实例，保持 `cam-service` 运行。

(non-ros-autostart)=

## 10. 启停与开机自启动

运行包顶层脚本 `start_sensor_demo.sh` 管理 `sensor_demo` 的启停、重启和开机自启动：

随板预烧录的发布版系统已启用自启动，正常开机使用不需要再执行 `enable`。下面命令用于按需维护；手动前台启动前须先正常停止后台实例。

```bash
cd /root/demo
./start_sensor_demo.sh            # 前台启动 sensor_demo（等效 ./sensor_demo）
./start_sensor_demo.sh stop       # 正常停止本包的主进程并等待录制/Web 收尾
./start_sensor_demo.sh restart    # 停止成功后按包内配置后台启动
./start_sensor_demo.sh enable     # 安装开机自启动（需要 root）
./start_sensor_demo.sh disable    # 取消开机自启动（需要 root）
./start_sensor_demo.sh status     # 查看自启动与运行状态
```

`enable`/`disable` 管理开机自启动，不影响其他应用；普通重启保留选择，重烧系统恢复镜像默认值。开机使用包内 `config/sensor_config.yaml`，修改后下次启动生效；Wi-Fi 使用独立配置入口。若配置损坏或权限不安全而启动失败，保留错误并检查配置，不绕过安全校验。

`stop`/`restart` 仅管理本运行包的应用；其他目录中的同名进程不属于管理对象。`stop` 会正常结束应用并等待录制保存、资源释放和网页服务退出；重复停止已退出的程序也成功。默认最多等待 `1800` 秒，可通过 `SENSOR_DEMO_STOP_TIMEOUT_S` 设置正数秒；超时返回非零，不强杀，`restart` 也不会启动新实例。使用配套交付系统及 Python `3.10` 或更新版本。

`restart` 使用包内 `config/sensor_config.yaml`，不保留上次命令行参数；后台日志默认写入 `/userdata/sensor_demo_autostart.log`，可用 `SENSOR_DEMO_LOG_FILE` 指定。返回成功要求所选相机与 IMU 的数据计数连续推进至少 `5` 秒；默认启动健康检查上限为 `30` 秒，可用 `SENSOR_DEMO_START_TIMEOUT_S` 调整。这不表示 WebRTC 已连接或长期稳定性已通过，仍需检查网页和实际数据。启动失败会正常停止本次新进程并等待收尾，不自动强杀。`stop`/`restart` 不改变自启动设置、不停止或重启 `cam-service`；不要与手动启动相机应用并发执行。

开机自启动及 `restart` 会在 YAML 之上固定传入 `--print-rate-hz 0`，关闭高频 IMU 样本块（包含其 metrics）的打印，保留启动信息、错误、录制结果与退出健康摘要。这不改变 IMU 原生采样率、网页遥测或保存数据。前台 `./sensor_demo` 和无参数 `./start_sensor_demo.sh` 仍按 YAML 打印；需要详细输出时先正常停止后台实例，再前台运行 `./sensor_demo --print-rate-hz 10 --print-metrics`。日志仍为追加写入，不自动清空已有日志，也不提供容量上限。

(non-ros-can)=

## 11. CAN Demo

`can_demo` 通过 Linux SocketCAN 使用已配置的 CAN 接口。默认使用经典 CAN（载荷 `0..8` 字节）；`--fd` 显式开启 CAN FD 发送（最长 `64` 字节）或经典/FD 混合接收。两种格式均支持 11-bit 标准和 29-bit 扩展 ID；经典 CAN 可接收远程帧，FD 没有远程帧。不支持错误帧订阅或自动回包。程序不修改 bitrate 或接口状态，也不依赖相机/IMU 运行库或 `cam-service`。

### 前置条件与接口配置

- 使用支持 CAN 的配套交付系统，并确认 CAN 接口已可用。没有 `can0` 时先按[兼容性说明](../getting-started/product-and-compatibility.md)核对系统，不靠应用自动创建接口。
- 按正式 V2 标识断电连接 CAN_H、CAN_L 与参考地；不要按 UART/TTL 接线。总线两端按规范配置 `120Ω` 终端，确认既有终端后再接入，不猜测连接器针序或板载终端状态。
- 对端必须使用相同 bitrate，并处于可接收/ACK 的工作状态。下面的 `500000` 仅为示例，不是板卡固定默认值。接口名以现场枚举为准。

以下配置需 root 或网络管理权限，且会中断该 CAN 接口；先确认没有其他 CAN 应用或控制业务正在使用，再手动执行：

```bash
ip -details -statistics link show can0
ip link set dev can0 down
ip link set dev can0 type can bitrate 500000 fd off
ip link set dev can0 up
ip -details -statistics link show can0
```

使用 CAN FD 时，两端均须支持 FD，并匹配仲裁段和数据段速率、ISO/non-ISO 模式；下面 `500000` / `2000000` 只是示例。确认接口没有其他业务使用后，手动将其配置为 FD，再运行带 `--fd` 的 demo：

```bash
ip link set dev can0 down
ip link set dev can0 type can bitrate 500000 dbitrate 2000000 fd on
ip link set dev can0 up
ip -details -statistics link show can0
```

FD 接口的 MTU 应为 `72`；`--fd` 遇到经典接口 MTU `16` 会失败，不自动重配置。`--brs` 决定发送帧是否在数据段切换速率，对端需能接收对应帧。经典 CAN 默认模式也可以在 FD 接口上发送/接收经典帧，但不会接收 FD 帧。

若命令不支持 CAN 参数，需安装支持 CAN 的 iproute2；若接口未注册或处于 BUS-OFF，先检查配套系统、接线、终端、对端和 bitrate，不停止或重配 `cam-service`。程序遇到接口不存在、非 CAN 设备或未 UP 会明确失败。

### 收发示例

终端 A 接收；默认持续等待，按 Ctrl-C 正常退出：

```bash
cd /root/demo
./can_demo --interface can0 --mode rx
# 有限接收：10 帧，每次等待的空闲超时为 5 秒
./can_demo --interface can0 --mode rx --count 10 --timeout-ms 5000
```

发送示例（外部节点先准备好接收）：

```bash
cd /root/demo
./can_demo --interface can0 --mode tx --id 123 --data 0102030405060708 --count 10 --interval-ms 100
./can_demo --interface can0 --mode tx --extended --id 1ABCDE --data AABB
./can_demo --interface can0 --mode tx --id 123 --data ''
```

CAN FD 示例（先完成 FD 接口配置，外部节点先准备好接收）：

```bash
# 混合接收经典数据/远程帧与 FD 数据帧；不是只接收 FD 的过滤器
./can_demo --interface can0 --mode rx --fd --count 10 --timeout-ms 5000
# 12 字节 FD，不切换数据段速率
./can_demo --interface can0 --mode tx --fd --id 123 --data 000102030405060708090A0B
# 16 字节扩展 ID FD，开启 BRS
./can_demo --interface can0 --mode tx --fd --brs --extended --id 1ABCDE --data 000102030405060708090A0B0C0D0E0F
```

| 参数 | 语义 |
|---|---|
| `--interface <name>` | 默认 `can0`；仅操作已注册且 UP 的 CAN 设备 |
| `--mode <rx\|tx>` | 默认 `rx`；不会默认发帧 |
| `--id <hex>` | TX ID，默认 `123`；可带 `0x`，标准范围 `0..7FF`，扩展范围 `0..1FFFFFFF` |
| `--extended` | 显式选择 TX 29-bit ID；数值大小不会自动切换格式 |
| `--fd` | TX 使用 FD 帧；RX 接收经典与 FD 混合帧；要求接口启用 FD、MTU `72` |
| `--brs` | TX 数据段速率切换，必须同时使用 `--mode tx --fd`；不是 RX 过滤器 |
| `--data <hexbytes>` | TX 默认 `0102030405060708`；经典 `0..8` 字节；FD 接受 `0..8,12,16,20,24,32,48,64` 字节，其他长度拒绝且不隐式补零；偶数个 hex 字符，无分隔符，空字符串表示零载荷 |
| `--count <n>` | RX 默认 `0`（持续）；TX 默认 `1`；显式 `0` 持续运行至 Ctrl-C |
| `--interval-ms <n>` | TX 帧间等待，默认 `1000`，范围 `1..3600000` ms；不是实时发送周期保证 |
| `--timeout-ms <n>` | RX 每次等待的空闲超时，默认 `0`（无限），范围 `0..3600000` ms；不是整个会话超时 |
| `--help` / `--version` | 单独使用，不打开 CAN 硬件 |

发送专用参数要求 `--mode tx`；`--fd` 可用于收发，`--brs` 还要求 `--fd`。非法参数退出 `2`，接口/I/O/接收超时失败退出 `1`，计数完成或 SIGINT/SIGTERM 正常中断退出 `0`。经典输出不变，形如 `rx 123#0102030405060708`，扩展 ID 固定 8 位，远程帧如 `rx 123#R8`。FD 输出为 `ID##<flags><data>`，flags 是一个十六进制数字，bit 0 为 BRS、bit 1 为 ESI；例如 `rx 123##1000102030405060708090A0B` 表示 BRS 置位的 12 字节 FD 帧。ESI 由发送控制器报告，demo 不提供设置 ESI 的参数；`--extended` 只改变 ID 格式，不开启 FD。

### 验证与限制

`tx_queued=N` 只表示系统接受了 N 帧，不表示对端收到或每帧已在总线上完成。本机 SocketCAN 回环不能证明外部接线、收发器或 ACK 正常。请在第二个物理节点核对 ID、格式、载荷和计数，再反向发帧确认本板接收，同时检查 `ip -details -statistics link show can0` 的错误、丢帧和 BUS-OFF 状态。

CAN FD 应使用兼容且包含所需修复的配套交付系统；不兼容系统可能损坏长 FD 载荷。须在第二个物理节点逐字节核对长载荷、FD/BRS 标志及双向计数，不能仅凭收齐帧数、无总线错误或短帧正常认定可靠。应用支持 FD 不保证任意组合负载下的吞吐、延迟或错误恢复，见{ref}`能力与验证边界 <capability-verification-boundary>`。

单独编译使用 `scripts/build_can_demo.sh`，完整打包使用 `scripts/package_runtime.sh`，详见[公开 Demo 源码编译](../development/open-source-build.md)。

FSYNC 启动配置为 `imu.fsync_diagnostics: true`（默认），CLI `--imu-fsync-diagnostics off` 可关闭。它不校正主时间戳、不关联相机帧；字段与未解析状态见[FSYNC 数据合同](../development/data-contracts.md#fsync-独立诊断)。
