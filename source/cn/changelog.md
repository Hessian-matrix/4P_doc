# 版本更新记录

## V2.0.0 · 首次发布

RoboBaton 4P V2 已预装采集应用，首次使用无需编译或烧录。按[首次上电](getting-started/first-boot.md)连接设备热点、有线网络或 USB 网络，在可信网络中打开设备网页，即可查看四路画面和六轴 IMU 数据。

### 预览与录制

- **中英文网页**支持手机横屏同时查看四路画面。默认每路 1280 × 1088、30 fps，IMU 采样率为 800 Hz。无线预览卡顿时，建议使用以太网或 USB 网络。
- **手动录制**到 eMMC 或 [TF 卡](getting-started/tf-card.md)。TF 卡通过系统检查后自动挂载。停录后等待保存完成，点击“安全弹出”，确认可取卡后再拔卡。
- **两种保存格式任选其一**：离线标定选 ROS1 bag；直接播放选 MP4，每路一个 H.264 视频文件，另存 IMU 数据和时间戳。如何检查录制结果和提取数据，见[数据保存](usage/save-data-guide.md)。

### 开发与标定

- [non-ROS Demo](usage/non-ros-demo.md) 支持 H.264/H.265 RTSP 推流，默认关闭。[ROS2 Humble Demo](usage/ros2-demo.md) 在设备上发布图像、CameraInfo、曝光估计、IMU、温度和时间信息，不提供 RTSP。切换前先停录并退出当前采集应用。
- [4P 标定工作台](usage/calibration-workbench.md) 在电脑浏览器中读取 ROS1 `.bag`，不支持 ROS2 录包。将下载的 `calibration.yaml` 加载到自己的程序中；设备不会自动应用标定结果。
- 系统支持 NTP、PPS 和 PTP 校时。相机与 IMU 提供时间戳及 FSYNC 诊断信息，不能据此确定实际曝光和物理采样时刻。详见[数据格式](development/data-contracts.md)及[使用限制](release-and-support.md)。
