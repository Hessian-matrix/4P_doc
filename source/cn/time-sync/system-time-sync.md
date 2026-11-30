# 时间同步

本章统一说明 RoboBaton 4P 当前公开的时间相关配置方法。不同方法解决的问题不同：系统时钟校准、外部 PPS 边沿接入和外部设备 PTP 同步不能混为同一个“同步”。

## 当前方法总览

| 方法 | 主要目的 | 当前公开入口 | 关键边界 |
|---|---|---|---|
| NTP | 通过公网或自建局域网服务器校准 X5 `CLOCK_REALTIME`，使用 `ntpd` 开机自动授时；支持板端更换服务器与手动恢复 | [NTP 同步](ntp-sync.md) | 需要到时间源的网络和 UDP 123；域名源才需要 DNS，不强制互联网；首次校正可能跳变 |
| PPS | 经 UART7 5pin 接口的独立 IO 接入 Linux PPS，系统默认启用 | [PPS 同步](pps-sync.md) | 不自动纪律系统时钟 |
| PTP | 让 X5 作为 LinuxPTP master，由 X5 系统时间经 PHC 为外部 PTP slave 提供时间 | [PTP 同步](ptp-sync.md) | 当前页面以 X5 master + Livox Mid-360 slave 为示例 |

系统默认通过公网 NTP 服务器自动校时，默认显示时区为 `Asia/Shanghai`（UTC+08:00）。时间源配置、时区检查和同步状态确认见 [NTP 同步](ntp-sync.md)。

## 如何选择

- X5 能访问公网或自建局域网 NTP server，目标是校准系统时间：使用 **NTP**。自建服务器无可信上游时只能统一设备时钟，不能认证 UTC；完全无网络时 NTP 不适用。
- 外部设备提供物理 PPS 信号，目标是让 Linux 捕获该边沿：使用 **PPS**。
- 外部 LiDAR 等设备需要 X5 提供 IEEE 1588v2 PTP master：使用 **PTP**。

## 共通安全边界

1. 当前 PTP 示例的时间方向是 `CLOCK_REALTIME -> phc2sys -> eth0 PHC -> ptp4l master -> PTP slave`；PTP 不会反向校准 X5 的 `CLOCK_REALTIME`。
2. NTP 可以作为 X5 `CLOCK_REALTIME` 的上游时间源，不应与反向 PHC 授时等其他系统时钟 owner 竞争。手动恢复脚本会停止 `phc2sys`。之后如需由 X5 提供 PTP master，必须另行确认系统→PHC方向、启动并验证 PHC/PTP 链路，不直接恢复反向写系统时间的 owner；不要把两个脚本未经检查地并行运行。
3. PPS 页面只负责外部边沿进入 Linux PPS；节点按系统枚举识别，不固定 `/dev/pps2`。没有额外 PPS consumer/clock discipline 时，不自动校准 `CLOCK_REALTIME`。
4. 执行 NTP/PTP 配置前，应先退出 demo、ROS2 节点和其他时间戳敏感任务；保持 `cam-service` 运行。
5. PPS 接线前确认 5pin 线序、电平和共地，断电操作。
6. 系统时间同步不等于采样同步。相机、IMU、PPS、PTP 和 ROS `header.stamp` 属于不同层次，字段语义见[数据合同](../development/data-contracts.md)。
7. `camera_timestamp_path=observer|official` 与 `imu_timestamp_mode=host|tmst` 独立选择，默认相机 `official` + IMU `host`；同一程序支持四种组合，切换须停止并重启，无热切换或失败回退。`official` 优先采集可用性，不按 observer 的严格时序窗口停止，但不保证有限物理精度；有界 timing validity `0`、uncertainty `UINT32_MAX` 不表示图像无效或已物理同步。显式 `observer` 保留 `500µs` 捕获检查与 `200µs` 时间转换准入，超过限制会停止。实际设备、传输、元数据或时钟错误仍可能导致失败。配置与具体字段见 [non-ROS 使用](../usage/non-ros-demo.md)、[ROS2 使用](../usage/ros2-demo.md) 与[数据合同](../development/data-contracts.md)。
8. 两种 IMU 模式均保留 MONOTONIC 时间字段 `sample_monotonic_ns` 与 `observation_monotonic_ns`；`burst_complete_raw_ns` 属于独立 RAW 时间域，不能跨域直接作差。host 的 RAW sample 为零、不确定度未知；tmst 另提供 RAW `sample_raw_ns` 采样时间估计，其 `200µs` 计算边界不是物理精度。保存与 ROS2 将 host MONOTONIC 或 tmst RAW 时间转换为 realtime，分别保留 `bridge_monotonic_ns`/`bridge_raw_ns` 和桥括号半宽。bag record time 独立读取 realtime，保留墙钟回拨，不合成递增时间；采集前先校时。独立 FSYNC 诊断不提供样本对齐保证。所有模式均须使用与硬件和运行包匹配的配套系统。
9. 这些采集时间语义不证明 RTC 断电保持、绝对 UTC 或物理同步。开机自动 NTP 仍依赖可达时间源，开始录制前须检查；其他限制见{ref}`能力与验证边界 <capability-verification-boundary>`。

## 三种同步方式

```{toctree}
:maxdepth: 1

ntp-sync
pps-sync
ptp-sync
```
