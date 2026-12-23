# 快速开始

## 1. 打开四路预览

按[硬件连接与安全](getting-started/hardware-and-safety.md)接线并上电。设备会自动启动 `sensor_demo`，无需安装 App 或登录 SSH。选择一种连接方式，在浏览器中打开相应地址：

| 连接方式 | 操作 | 默认预览地址 |
|---|---|---|
| 手机或电脑连接热点 | 选择 `RoboBaton-4P`，输入随设备提供的密码 | `http://192.168.5.1/` |
| 有线以太网 | 电脑与设备接入同一可信局域网，设置为同一网段 | `http://192.168.1.12/` |
| USB 直连电脑 | 使用支持 CDC NCM 的电脑，选择自动获取地址 | `http://192.168.7.2/` |

地址或端口已修改时，请使用实际值。看到四路画面和 IMU 数据持续更新，即可在网页上[开始录制](usage/save-data-guide.md)。手机横屏可同时查看四路画面。连接图示见{ref}`首次上电 <first-boot-web>`。

**只使用网页时，无需执行后面的命令。** 以下示例适合需要接入播放器或 ROS2 的用户。

| 目标 | 使用路径 | 适合场景 |
|---|---|---|
| 网页预览与录包 | 开机自启的 `sensor_demo` | 无需 SSH，直接在浏览器查看传感器并开始/停止录制。 |
| 四路 RTSP、IMU、UART 示例 | non-ROS `/root/demo` | 不接入 ROS2，最快确认视频流和传感器输出。 |
| ROS2 图像和 IMU topics | ROS2 `/root/ros2_demo/install` | 订阅 raw/compressed 图像、CameraInfo、曝光观测、IMU、温度与IMU 时钟元数据。 |

同一时间只能运行一个相机采集程序。手动启动程序前，请先[停止原程序](getting-started/first-boot.md#7-停止应用)，保持 `cam-service` 运行。网页上的“停止录制”不会退出采集程序。

## 2. 启用 RTSP 视频流（non-ROS）

仅在需要手动运行且旧相机应用已退出后，在 X5 SSH 终端执行；本节显式开启 RTSP，供后续播放器检查：

```bash
cd /root/demo
./sensor_demo --rtsp
```

`sensor_demo` 默认开启四路相机、H.264 网页预览和 IMU 采集（默认 `800Hz`）。RTSP 默认关闭，本节用 `--rtsp` 开启。默认图像为 `1280x1088@30fps`，支持 `25/30/40/50/60fps`；输出尺寸可选 `1280x1088`、`640x480`、`720x480` 或 `1280x720`。

默认不录制。请使用配套的 V2 系统和运行包。需要录制时，见[数据保存](usage/save-data-guide.md)；参数与时间戳说明见 [non-ROS Demo 使用](usage/non-ros-demo.md)。

四路 RTSP URL：

```text
CAM1 / cam0 -> rtsp://192.168.1.12:554/PRR
CAM2 / cam1 -> rtsp://192.168.1.12:555/PRR
CAM3 / cam2 -> rtsp://192.168.1.12:556/PRR
CAM4 / cam3 -> rtsp://192.168.1.12:557/PRR
```

CAM1/CAM2/CAM3/CAM4 依次对应软件 cam0/cam1/cam2/cam3。出厂地址为 `192.168.1.12/24`；如已修改地址，使用设备实际地址。

Windows 上可使用 EasyPlayer 查看四路 RTSP 画面。

```{figure} ../image/rtsp.png
:alt: EasyPlayer 显示 RoboBaton 4P 默认四路 RTSP 画面

EasyPlayer 基本上电播放示例：默认 RTSP 端口为 `554`、`555`、`556`、`557`，path 为 `/PRR`。
```

开发机检查一路：

```bash
ffprobe -v error -rtsp_transport tcp \
  -select_streams v:0 \
  -show_entries stream=codec_name,width,height,avg_frame_rate \
  -of default=noprint_wrappers=1 \
  rtsp://192.168.1.12:554/PRR
```

期望看到 `codec_name=h264`、`width=1280`、`height=1088` 和接近目标的帧率。使用 H.265 配置时，codec 期望为 `hevc`。

需要保存四路图像与 IMU 时，继续阅读 {ref}`non-ROS Demo 使用：保存四路图像与 IMU <non-ros-save>`。MP4 保存示例为 `./sensor_demo --record-mp4-dir /data/robobaton/mp4_session`，实际输出目录以 `SENSOR_MP4_RESULT path=` 为准。

## 3. 订阅 ROS2 话题

先等待现有录制收尾，再在 X5 SSH 终端正常停止开机自启的 non-ROS。仅停止成功且旧采集进程退出后继续；超时或失败时不要启动 ROS2，保持 `cam-service` 运行：

```bash
cd /root/demo && ./start_sensor_demo.sh stop
```

然后加载 ROS2 环境并启动：

```bash
source /root/ros2_demo/install/robobaton_ros2_env.bash
ros2 launch robobaton_4p_ros2_demo robobaton_sensors.launch.py
```

默认 FastDDS profile 仅启用 SHM，限本机，不提供跨电脑 UDP 发现或传输。另开一个 X5 终端，加载同一环境后检查：

```bash
source /root/ros2_demo/install/robobaton_ros2_env.bash
ros2 topic list --no-daemon --include-hidden-topics
ros2 topic hz /robobaton/cam0/image_raw
ros2 topic hz /robobaton/cam0/image_raw/compressed
ros2 topic echo /robobaton/cam0/camera_info --once
ros2 run robobaton_4p_ros2_demo robobaton_imu_rate_monitor
```

每条 `ros2 topic hz` 命令会持续显示频率，按 `Ctrl+C` 后再执行下一条。话题列表应包含四路 `image_raw`、`image_raw/compressed`、`camera_info` 和 `exposure`，以及 `/robobaton/imu/data`、`/robobaton/imu/temperature` 和 `/robobaton/imu/timing`。

`exposure` 是曝光估计值。`timing` 包含主机估算的采样时间和时间转换信息，不能据此判断曝光与 IMU 采样是否发生在同一时刻。订阅参数及 QoS 见 [ROS2 Demo 使用](usage/ros2-demo.md)。

## 4. 停止程序

前台程序按 `Ctrl+C` 停止。开机自动启动的后台程序请执行 `/root/demo/start_sensor_demo.sh stop`，等待命令成功返回，不要强制结束进程。用以下命令检查是否仍有采集程序在运行：

```bash
pgrep -af 'sensor_demo|cam_demo|robobaton_sensors_node|ros2 launch|ros2 run' || true
```

不要通过停止 `cam-service` 来切换 demo。若命令无输出、topic 无数据或 RTSP 无法拉流，先看 [故障排查](troubleshooting.md)；需要单颗相机、IMU、UART 或 YAML 参数细节时，再进入 [non-ROS Demo 使用](usage/non-ros-demo.md) 或 [ROS2 Demo 使用](usage/ros2-demo.md)。

## 具体使用

```{toctree}
:maxdepth: 1

usage/non-ros-demo
usage/save-data-guide
usage/ros2-demo
usage/usb-gadget-switch
```
