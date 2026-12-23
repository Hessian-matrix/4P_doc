# 时间同步

**录制前要校准设备时间，请先检查 [NTP 同步](ntp-sync.md)。** 设备默认通过公网 NTP 服务器校时，显示时区为 `Asia/Shanghai`（UTC+08:00）。没有互联网时，可指定局域网时间服务器。

## 如何选择

| 目标 | 使用方法 | 注意事项 |
|---|---|---|
| 校准 X5 系统时钟 | [NTP](ntp-sync.md)：开机自动运行 `ntpd` | 需要网络和 UDP 123，使用域名时还需要 DNS。没有可信参考的局域网服务器只能统一设备时间，不能确保 UTC 准确。 |
| 接收外部秒脉冲 | [PPS](pps-sync.md)：通过 UART7 的独立输入脚接收，默认启用 | 脉冲不包含日期，也不会自动校准系统时钟。请按实际枚举结果选择设备节点，不要假定是 `/dev/pps2`。 |
| 给外部设备授时 | [PTP](ptp-sync.md)：由 X5 作为 IEEE 1588v2 主时钟，示例从设备为 Livox Mid-360 | 此配置只向外提供时间，不反向校准 X5。 |

## 配置前的注意事项

- NTP 首次校时可能使系统时间跳变。修改 NTP 或 PTP 配置前，请先停止录制，退出采集程序、ROS2 节点和其他依赖时间戳的任务，保持 `cam-service` 运行。需要 UTC 时，每次开机后先确认时间源和同步状态，再开始录制。
- 只允许一个服务校准系统时钟。PTP 示例的授时方向为 `CLOCK_REALTIME → phc2sys → eth0 PHC → ptp4l → 从设备`。NTP 手动恢复脚本会停止 `phc2sys`。如需恢复 PTP，请先确认授时方向，再启动并检查 PHC 和 PTP。不要并行运行两个配置脚本，也不要让 PHC 和 NTP 同时校准系统时钟。
- PPS 接线前请断电，按接线图核对 5 针接口的线序、电平和共地要求。

## 如何理解图像和 IMU 时间戳

系统时钟一致，不代表相机曝光和 IMU 采样发生在同一时刻。

- 相机 `official` 时间戳估算的是触发时间，不是实际曝光时刻。`SC132_GROUP_TIMING_VALID=0` 和不确定度 `UINT32_MAX` 表示无法确定物理时间误差，不表示图像无效。
- IMU `host` 是基于 MONOTONIC 的样本时间，与 `burst_complete_raw_ns` 属于不同的时钟域，不能直接相减。保存文件和 ROS2 消息包含原生时间、转换后的 REALTIME 时间及转换不确定度。bag 写入时间单独读取系统时钟，可能随校时回退。各字段和 ROS `header.stamp` 的含义见[数据说明](../development/data-contracts.md)。

## 三种同步方式

```{toctree}
:maxdepth: 1

ntp-sync
pps-sync
ptp-sync
```
