# 产品版本与兼容性

本页说明 RoboBaton 4P V2 的 non-ROS/ROS2 demo 与配套系统的匹配关系。选择或更新软件时，请核对发布说明、接口、配置和运行包清单。

(文档与软件版本)=
## 软件与运行库兼容性

软件发布信息见 [发布、授权与支持](../release-and-support.md)。确认兼容性时，分别核对硬件型号、已安装的软件和运行库 ABI（应用二进制接口），不能只比较软件版本号。

IMU 库 ABI 为 6.0：库文件为 `libicm42670.so.6.0.0`，SONAME 为 `libicm42670.so.6`，符号版本为 `ICM42670_X5_6.0`。自行编译应用时，头文件、运行库和系统镜像必须配套；跨 ABI 主版本更新时须成套重新编译，不保留混用的旧库，也不能用符号链接把旧主版本伪装成新主版本。

默认使用相机 `official` 与 IMU `host` 时间戳：相机时间估计触发时刻，IMU 时间来自 MONOTONIC 主机时钟，不是传感器实际物理采样时刻。这些时间戳不保证物理精度或采样同步；需要 UTC 时应先确认系统授时。保存文件和 ROS2 输出保留原生时间及其时钟转换元数据，便于正确解释数据。使用方法及详细时间语义见 [non-ROS 使用](../usage/non-ros-demo.md)、[ROS2 使用](../usage/ros2-demo.md) 与[数据合同](../development/data-contracts.md)。

| 内容 | 使用入口 |
|---|---|
| 文档 | 本站与 `4P_doc` 仓库。 |
| non-ROS demo/运行包 | `/root/demo`，来自 `RoboBaton_4p_demo` 的 `demo/`。 |
| ROS2 package/install | `/root/ros2_demo/install`，包名 `robobaton_4p_ros2_demo`。 |


## 功能与运行目录

| 路径 | 主要能力 | 运行目录 | 备注 |
|---|---|---|---|
| non-ROS | 四路 RTSP、IMU、UART、互斥 bag/MP4 保存、IMU 时钟元数据 与曝光观测 | `/root/demo` | RTSP `554..557/PRR`，H.264 默认、H.265 可选；四路拼接示例为 `558/PRR`。 |
| ROS2 | raw/compressed 图像、CameraInfo、逐帧曝光观测、IMU、温度与IMU 时钟元数据 | `/root/ros2_demo/install` | ROS2 Humble；compressed 输出 JPEG；不提供 RTSP。 |

两套示例均已预装：non-ROS 的 `sensor_demo` 开机自启，提供网页预览与录制控制；ROS2 不自启，供需要 topic 的应用使用。切换前先停止录制、等待收尾，再正常停止当前相机应用，保持 `cam-service` 运行。两条路径不要混用目录、头文件或 `.so`，同一时间只运行一个占用相机或编码资源的应用。

## 运行要求

| 项目 | 要求 |
|---|---|
| 板端平台 | X5；相机运行依赖 `cam-service`，不建议停止或重配该服务。 |
| ROS2 | Humble underlay；通过 `robobaton_ros2_env.bash` 加载环境。 |
| 交叉编译 | 只在开发机使用 X5 交叉编译包；不建议在 X5 板端原生编译。 |
| non-ROS相机配置 | 默认`1280x1088@30fps`；支持`25/30/40/50/60fps`；输出画布 `1280x1088`/`640x480`/`720x480`/`1280x720`。 |
| Trigger | 所有相机入口仅支持 `vin_lpwm` 硬件触发；不提供 free-run 或软件 GPIO 触发。 |
| 权限与调度 | IMU 采集需要实时调度权限，权限不足时拒绝启动；详见[数据合同](../development/data-contracts.md)。 |

相机仅完整四路或单颗诊断，不支持 2/3 路；旋转 `180` 仅支持 `30fps`。

需要 RTSP 时请使用 non-ROS。ROS2 不发布 TF 或标定参数，`CameraInfo` 仅含宽高，IMU 不提供姿态。需要相机内参、畸变参数或外参时，请按[离线标定指南](../usage/calibration-workbench.md)采集数据，并在自己的程序中加载标定结果。

相机库 ABI 为 3.0，支持按前缀尺寸读取 frame-info 结构。逐帧 `exposure` 是曝光观测值，不保证就是该帧实际生效的曝光；`official` 时间戳估计触发时刻，不是实际曝光时刻。即使软件版本相同，也须核对[发布说明](../release-and-support.md)、manifest、头文件与实际加载的库，确认包内文件配套。

## 出厂系统镜像与目标板兼容性

使用配套预装系统时，无需重新安装 non-ROS 或 ROS2。需要烧录时，按[系统烧录](../ops/system-flashing.md)确认适用硬件、镜像组成与 SHA-256，备份数据后再操作；不能只凭文件名判断兼容性。

## 版本查询与整包匹配

```bash
/root/demo/cam_demo --version
/root/demo/sensor_demo --version
/root/ros2_demo/install/robobaton_ros2_env.bash \
  /root/ros2_demo/install/lib/robobaton_4p_ros2_demo/robobaton_sensors_node --version
/root/ros2_demo/install/robobaton_ros2_env.bash \
  /root/ros2_demo/install/lib/robobaton_4p_ros2_demo/robobaton_imu_rate_monitor --version
```

部署时按整包更新和校验：non-ROS 使用 `manifest.sha256`，ROS2 install 使用压缩包校验和与运行目录内的 `abi_manifest.sha256`。不要只替换单个可执行文件或单个 `.so`；运行包中的程序、头文件和运行库应来自同一个匹配的软件包。
