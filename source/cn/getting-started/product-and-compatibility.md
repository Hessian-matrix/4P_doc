# 产品版本与兼容性

本页说明 RoboBaton 4P V2 的 non-ROS/ROS2 demo 与配套系统的匹配关系。版本与兼容性以发布说明、公开接口、配置和运行包清单为准。

## 文档与软件版本

当前文档修订号、软件发布版本和统一版本定义见 [发布、授权与支持](../release-and-support.md#文档版本政策)。文档修订不要求软件版本同步递增。

硬件标识、软件 `2.0.0`、文档和 SO ABI 独立识别。参数受支持不等于所有模式/负载/时长已通过；当前高帧率、压力、长录及外设限制见{ref}`能力与验证边界 <capability-verification-boundary>`。

当前 IMU 公共库 ABI 为 `6.0`：库文件为 `libicm42670.so.6.0.0`，SONAME 为 `libicm42670.so.6`。使用与设备硬件匹配的配套系统及完整运行包；自行编译时，程序、公开头文件和库须成套匹配，不用跨 major 链接替代升级。`camera_timestamp_path=observer|official`（默认 `official`）与 `imu_timestamp_mode=host|tmst`（默认 `host`）可独立选择，共有四种组合；同一程序支持这些组合，切换须停止并重启，不支持热切换或失败后自动回退。`official` 优先采集可用性，`observer` 保留严格时序检查；两者的时间戳默认都是触发时间估计，不代表实际曝光时刻。IMU `host` 提供 MONOTONIC 主机时间估计，`tmst` 另提供 RAW 采样时间估计并保留 MONOTONIC；保存与 ROS2 保留原生时间及向 realtime 转换的元数据，也提供独立 FSYNC 诊断。上述选择均不保证物理同步或任意负载稳定性。具体配置与时间字段见 [non-ROS 使用](../usage/non-ros-demo.md)、[ROS2 使用](../usage/ros2-demo.md) 与[数据合同](../development/data-contracts.md)；默认组合的适用范围见{ref}`初版运行包与验证范围 <public-runtime-acceptance>`，不外推其他组合或物理精度。

| 交付物 | 用户入口 |
|---|---|
| 文档 | 本站与 `4P_doc` 仓库。 |
| non-ROS demo/运行包 | `/root/demo`，来自 `RoboBaton_4p_demo` 的 `demo/`。 |
| ROS2 package/install | `/root/ros2_demo/install`，包名 `robobaton_4p_ros2_demo`。 |


## 功能与运行目录

| 路径 | 主要能力 | 运行目录 | 备注 |
|---|---|---|---|
| non-ROS | 四路 RTSP、IMU、UART、互斥 bag/MP4 保存、IMU 时钟元数据 与曝光观测 | `/root/demo` | RTSP `554..557/PRR`，H.264 默认、H.265 可选；四路拼接示例为 `558/PRR`。 |
| ROS2 | raw/compressed 图像、CameraInfo、逐帧曝光观测、IMU、温度与IMU 时钟元数据 | `/root/ros2_demo/install` | ROS2 Humble；compressed 输出 JPEG；不提供 RTSP。 |

两条路径不要混用目录、头文件或 `.so`，同一时间只运行一个占用相机或编码资源的应用。

## 运行要求

| 项目 | 要求 |
|---|---|
| 板端平台 | X5；相机运行依赖 `cam-service`，不建议停止或重配该服务。 |
| ROS2 | Humble underlay；通过 `robobaton_ros2_env.bash` 加载环境。 |
| 交叉编译 | 只在开发机使用 X5 交叉编译包；不建议在 X5 板端原生编译。 |
| non-ROS相机配置 | 默认`1280x1088@30fps`；支持`25/30/40/50/60fps`；输出画布 `1280x1088`/`640x480`/`720x480`/`1280x720`。 |
| Trigger | 所有相机入口仅支持 `vin_lpwm`（VIN LPWM 硬件触发）；不提供 free-run 或软件 GPIO 触发。 |
| 权限与调度 | 使用配套系统及具有设备访问和实时调度权限的账号；权限不足时可能拒绝启动。`observer` 的附加要求见[数据合同](../development/data-contracts.md)。 |

相机仅完整四路或单颗诊断，不支持 2/3 路；旋转 `180` 仅支持 `30fps`。单颗诊断不代表所有模式或负载均可持续运行。

ROS2 路径不提供 RTSP；需要 RTSP 时使用 non-ROS 路径。当前不提供TF、外参、相机内参或畸变标定；CameraInfo 只有宽高，IMU orientation 不可用。

当前相机公共库 ABI 为 `3.0`，支持 frame-info 前缀尺寸读取和逐帧 `exposure` 观测。曝光观测是估计值，不证明该帧实际生效曝光；`official`（默认）和 `observer` 的触发时间语义见[数据合同](../development/data-contracts.md)。软件版本相同不证明包组成相同，须核对[发布说明](../release-and-support.md)、运行包清单、头文件与实际库。

## 出厂系统镜像与目标板兼容性

V2 配套系统镜像预装 non-ROS、ROS2 Humble 和所需系统依赖，仅 non-ROS 默认自启。当前固件支持按住 SW1 上电或复位，再通过 USB3 Fastboot 使用 XBurn 烧录，无需连接调试串口，具体操作见[系统烧录](../ops/system-flashing.md)。镜像下载：[4P_V2.0.0_image.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/4P_V2.0.0_image.tar.gz)；发布包 SHA-256 与适用硬件须在烧录前向产品支持核对。烧录前备份数据，不要将未确认兼容的镜像写入设备。

## 版本查询与整包匹配

```bash
/root/demo/cam_demo --version
/root/demo/sensor_demo --version
/root/ros2_demo/install/robobaton_ros2_env.bash \
  /root/ros2_demo/install/lib/robobaton_4p_ros2_demo/robobaton_sensors_node --version
/root/ros2_demo/install/robobaton_ros2_env.bash \
  /root/ros2_demo/install/lib/robobaton_4p_ros2_demo/robobaton_imu_rate_monitor --version
```

部署时按整包更新和校验：non-ROS使用`manifest.sha256`，ROS2 install使用archive checksum和runtime `abi_manifest.sha256`。不要只替换单个可执行文件或单个`.so`；运行包中的程序、头文件和运行库应来自同一经验证的软件包，不能根据文档修订号判断软件或 ABI 是否匹配。

系统镜像与出厂设备提供配套应用运行包和系统工具，默认时区为 `Asia/Shanghai`（UTC+08:00）。支持范围与限制见{ref}`初版运行包与验证范围 <public-runtime-acceptance>`。
