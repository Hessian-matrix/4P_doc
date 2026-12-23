# Wi-Fi 配置

本页说明 `wifi_setup` 命令的使用方法；支持：

- **AP 模式**：把 X5 变成可选 2.4 GHz 或 5 GHz 的 Wi-Fi 热点，一次只运行一个频段（不支持同时双频），并通过 DHCP 给客户端分配地址；
- **客户端（STA）模式**：扫描可见 Wi-Fi，连接路由器并通过 DHCP 获取地址；
- 查看当前接口、连接和已保存配置状态；
- 停用 Wi-Fi；
- 可选保存当前配置，在设备开机后自动恢复。

```{warning}
切换 AP/STA 或停用 Wi-Fi 会中断当前 `wlan0` 连接，经过该接口的 SSH 终端也会断开。首次配置和恢复操作建议通过有线以太网 SSH，必要时使用 `1.8V` DEBUG_UART。连接调试串口前先关闭板卡电源、断开 USB-UART 与电脑的连接；只接 TX/RX/GND，不接 VCC，核对电平并防止反灌，详见[硬件连接与安全](hardware-and-safety.md#uart)。
```

(wifi-factory-hotspot)=
## 出厂热点与快速连接

设备首次启动时默认初始化并启用以下热点；后续开机沿用用户保存的 Wi-Fi 设置。

| 项目 | 出厂热点配置 |
|---|---|
| 热点名称（SSID） | `RoboBaton-4P` |
| 频段与信道 | 5 GHz，信道 `36`（`AP_CHANNEL=36`），20 MHz、非 DFS |
| 安全方式 | WPA2-PSK / CCMP；使用随设备提供的热点密码，不是开放热点 |
| 板端地址 | `192.168.5.1/24` |
| 客户端 DHCP 范围 | `192.168.5.2–192.168.5.254` |
| DHCP 租期 | `12` 小时，由客户端自动续租；不是连接时长上限 |

1. 等待设备与无线服务就绪，在支持 5 GHz 的电脑或手机选择 `RoboBaton-4P` 并输入随设备提供的热点密码。不支持该频段或受当地法规限制时，通过有线以太网或调试串口运行 `wifi_setup`，手动改选允许的频段和信道；不会自动回退到 2.4 GHz。
2. 客户端选择自动获取地址，确认获得上述网段地址；设备提示“无互联网”不等于本地连接失败。
3. 浏览器直接打开 `http://192.168.5.1/`，查看传感器或控制板端录包；正常使用不需要先 SSH 登录或手动启动应用。网页无身份认证，只在可信隔离网络使用，勿映射到公网。功能说明见{ref}`首次上电网页入口 <first-boot-web>`。

无既有 Wi-Fi 设置时，系统使用上述出厂热点。普通重启保留 AP/STA、所选 AP 频段/信道和停用选择；重烧 system 恢复镜像默认值，包括 5 GHz 信道 `36`，即使保留 userdata，也不恢复旧 `/userdata/wifi` 设置。出厂热点启动失败时不会变为开放热点。日常修改使用 `wifi_setup`，不要格式化 userdata 或删除录制数据。

Wi-Fi 与 USB 网卡可以共存，默认子网分别为 `192.168.5.0/24` 与 `192.168.7.0/24`。Wi-Fi AP 下发自身地址作为网关/DNS，USB 不下发网关/DNS；AP 不自动提供 NAT 或互联网共享。自定义地址时避免两个接口及客户端已有网络的子网重叠。两者当前租期均为 `12` 小时，正常自动续租可持续使用，不是到时强制断开；续租失败直至租约过期时客户端不能继续使用该租约地址。

## 1. 前置条件

- 使用 `root` 登录 X5；
- X5 已识别板载 Wi-Fi 接口，默认接口名为 `wlan0`；
- 使用配套系统提供的 `wifi_setup` 与 Wi-Fi 工具；
- 保存或修改设置需要系统分区可写；配置目录由可信 root 管理；
- Wi-Fi 配置不要求 userdata 已挂载；
- 不要同时使用其他工具管理无线连接，也不要让其他接口与本工具共享无线/客户端服务；停用 Wi-Fi 不会停止配套 USB 网卡的 DHCP。

## 2. 使用入口

系统内置 `wifi_setup` 并支持开机恢复，正常使用无需额外上传或安装脚本。可在板端检查命令、开机入口和配置写入权限，并查看帮助：

```bash
command -v wifi_setup
test -x /etc/init.d/S99wifi_setup
test -w /etc
wifi_setup --help
```

## 3. 启动交互配置

需要保留交互式终端，因此推荐使用 `ssh -t`：

```bash
X5_IP='BOARD_IP'  # 将 BOARD_IP 替换为实际板卡地址
ssh -t root@${X5_IP} "wifi_setup"
```

也可以先登录板端再运行：

```bash
X5_IP='BOARD_IP'  # 将 BOARD_IP 替换为实际板卡地址
ssh root@${X5_IP}
wifi_setup
```

主菜单：

```text
1) AP 模式：把板子变成热点
2) 客户端模式：扫描并连接路由器 WiFi
3) 查看状态
4) 停用 WiFi（停止服务并关闭 wlan0）
5) 退出
```

## 4. 配置 AP 热点

在主菜单输入 `1`。以下是**手动创建 AP** 的交互默认值，不是上文的出厂热点配置；交互不会自动沿用出厂 SSID 或密码。脚本依次询问：

| 参数 | 手动配置默认值 | 说明 |
|---|---|---|
| AP SSID | `RoboBaton-X5` | 客户端扫描时看到的热点名称。 |
| AP 密码 | 空 | 留空会建立开放热点；WPA2 密码必须为 8–63 个字符，并需要再次确认。 |
| AP 频段 | `5` | 输入 `2.4` 或 `5`，然后选择该频段的信道；一次只启用一个频段。 |
| AP 信道 | 5 GHz 为 `36`；2.4 GHz 为 `1` | 2.4 GHz 允许 `1–13`；5 GHz 仅允许 `36`、`40`、`44`、`48`、`149`、`153`、`157`、`161`、`165`。 |
| AP IP | `192.168.5.1` | 固定使用 `/24` 掩码。 |
| DHCP 起始地址 | `192.168.5.2` | 分配给 Wi-Fi 客户端。 |
| DHCP 结束地址 | `192.168.5.254` | 分配给 Wi-Fi 客户端。 |

直接按 Enter 可以接受方括号中的默认值。除隔离调试环境外，不建议使用空密码开放热点。

AP 与 STA 均使用 `CN` 国家码。5 GHz 仅支持上述 20 MHz、非 DFS 信道，不支持 DFS 或 40/80 MHz；信道 `36–48` 按适用法规限室内使用。应以设备实际允许的信道与当地法规为准。信道不可用或热点启动失败时会报错，不自动换信道或回退频段；使用独立的有线/串口入口手动重新配置。

保存配置通过 `AP_CHANNEL` 表示 AP 频段/信道：`1–13` 对应 2.4 GHz，上述 5 GHz 信道对应 5 GHz。普通重启恢复保存的信道，不自动切换频段。

启动成功时终端会显示类似：

```text
AP 已启动：SSID=RoboBaton-X5, 信道=36, IP=192.168.5.1, DHCP=192.168.5.2-192.168.5.254
```

客户端连接热点后，确认获得 `192.168.5.0/24` 网段地址，并测试板端 AP 地址：

```bash
ping 192.168.5.1
```

```{note}
AP 模式只配置本地热点、板端地址和 DHCP，不配置 NAT、IP forwarding 或上游互联网共享。客户端能连接热点不代表能够通过 X5 访问 Internet。
```

## 5. 配置客户端（STA）模式

在主菜单输入 `2`，按以下步骤操作：

1. 等待扫描并显示当前可见 SSID 的编号列表；
2. 输入目标 Wi-Fi 编号；
3. 输入密码，输入内容不会显示；开放网络可以留空；
4. 等待连接及 DHCP 地址获取完成，查看终端显示的 `wlan0` 地址。

SSID 选择提示中：

- 输入编号选择网络；
- 输入 `r` 重新扫描；
- 输入 `q` 退出。

交互菜单只允许选择扫描到的可见 SSID；隐藏 SSID 不在当前交互流程支持范围内。

连接成功后检查：

```bash
wifi_setup --status
ip -4 addr show dev wlan0
iw dev wlan0 link
ip route
```

脚本在关联成功但 DHCP 失败时会输出警告。此时先检查路由器 DHCP、地址池和接入控制，不要仅凭 `iw ... link` 已关联就认为网络已经可用。

## 6. 开机自动恢复

AP 或 STA 启动成功后，脚本会询问：

```text
是否保存/更新为开机自动启动当前 WiFi 配置？ [y/N]
```

配置成功后，模式和密码等连接信息保存到 `/etc/4p/wifi/current.conf`；是否开机自动恢复由上述选择单独控制。设置随普通重启保留，重烧 system 恢复镜像默认值，不恢复旧 userdata 配置。

`wifi_setup --boot` 遵循已保存的开机恢复选择。未启用时不改变接口；启用但配置缺失时会报错，不建立默认开放热点。同一次开机成功恢复后再次执行不会重置连接，但恢复成功不代表连接始终健康。本工具不提供后台断线重连或独立的 DHCP 续租服务。

首次开机使用出厂热点并启用恢复；以后沿用保存的设置，不会每次开机重置。要关闭当前 Wi-Fi 并取消后续开机恢复，运行 `wifi_setup`，选择“停用 WiFi”，再对“是否同时关闭开机自动启动 WiFi？”输入 `y`。仅执行 `--stop` / `--disable` 不取消下次开机恢复。

Wi-Fi 配置仅允许 root 访问，但密码仍以明文形式保存在板端。不要上传、分享或提交 `/etc/4p/wifi/current.conf`、`/run/4p-wifi/hostapd.conf`、`/run/4p-wifi/wpa_supplicant.conf` 或出厂密码模板。

手动验证已保存配置：

```bash
wifi_setup --apply-saved
wifi_setup --status
```

## 7. 常用命令

```bash
# 进入交互菜单
wifi_setup

# 应用已保存配置
wifi_setup --apply-saved

# 查看接口、连接、保存配置和开机启动状态
wifi_setup --status

# 停用当前 Wi-Fi 并关闭 wlan0；不取消下次开机恢复
wifi_setup --stop
wifi_setup --disable

# 显示帮助
wifi_setup --help
```

交互菜单选择“停用 Wi-Fi”后，还会询问是否同时关闭本脚本管理的开机自动启动。直接运行 `--stop` 或 `--disable` 只停用当前运行状态，不删除已保存配置，也不自动修改开机启动设置。

## 8. 文件和日志

| 路径 | 内容 |
|---|---|
| `/usr/bin/wifi_setup` | Wi-Fi 配置程序。 |
| `/etc/init.d/S99wifi_setup` | 专用开机恢复入口。 |
| `/etc/default/4p-wifi-ap` | 受保护的出厂 AP 模板，root:root、`600`；含密码，不得公开分享。 |
| `/etc/4p/wifi/autostart.enabled` | 系统分区开机启用标记，权限 `600`。 |
| `/etc/4p/wifi/current.conf` | 已保存模式和凭据，权限 `600`。 |
| `/run/4p-wifi/hostapd.conf` | AP 运行配置，重启清空。 |
| `/run/4p-wifi/wpa_supplicant.conf` | STA 运行配置，重启清空。 |
| `/run/4p-wifi/logs/hostapd.log` | 本次开机的 AP 启动日志。 |
| `/run/4p-wifi/logs/dnsmasq.log` | 本次开机的 DHCP 服务日志。 |
| `/run/4p-wifi/logs/wpa_supplicant.log` | 本次开机的 STA 连接日志。 |
| `/run/4p-wifi/boot.log` | 本次开机的自动恢复日志。 |

运行配置与日志在重启后清空；旧 userdata 中的日志不自动删除。排查问题时可读取日志，对外提供副本前应遮盖 SSID、密码、IP 和其他现场网络信息，不要因此删除原始日志。

## 9. 故障排查

### 提示缺少命令

脚本启动时会检查全部 AP/STA 依赖。出现 `缺少命令` 时，说明当前系统不包含完整 Wi-Fi 用户态工具；不要从未知来源覆盖系统命令，应记录缺失命令和系统版本并联系产品支持。

### STA 未扫描到 SSID

检查：

```bash
ip link show wlan0
iw dev wlan0 info
iw dev wlan0 scan
```

确认天线、距离、路由器广播和频段兼容性。当前交互流程不能手工输入隐藏 SSID。

### STA 认证失败

重新运行脚本并确认 SSID、密码和信号；查看：

```bash
cat /run/4p-wifi/logs/wpa_supplicant.log
```

### STA 已关联但没有 IP

检查：

```bash
iw dev wlan0 link
ip -4 addr show dev wlan0
ip route
```

确认路由器 DHCP 已启用且地址池未耗尽。脚本不会在 DHCP 失败后自动配置静态地址。

### AP 无法启动或客户端获取不到地址

检查：

```bash
wifi_setup --status
cat /run/4p-wifi/logs/hostapd.log
cat /run/4p-wifi/logs/dnsmasq.log
```

确认信道属于所选频段的允许范围：2.4 GHz 为 `1–13`，5 GHz 仅为 `36`、`40`、`44`、`48`、`149`、`153`、`157`、`161`、`165`；同时核对设备实际允许的信道、`CN` 国家码和适用的室内限制。5 GHz 使用 20 MHz、非 DFS，不自动回退；通过有线/串口手动改选允许的信道或频段。确认客户端支持该频段，AP IP 和 DHCP 地址在同一 `/24` 网段，并避免与板端其他接口或当前网络重复。

### 上电后没有看到出厂热点

通过有线以太网或调试串口运行 `wifi_setup --status`，检查 `/etc/4p/wifi` 与本次开机日志。出厂默认是 5 GHz 信道 `36`，确认客户端支持且当地法规允许使用；不支持时手动配置 2.4 GHz，不自动回退。普通重启不会覆盖已保存设置；设备可能正在使用 STA、不同 SSID/频段/信道或已关闭开机恢复。重烧 system 则恢复镜像默认值，不读取旧 userdata 配置。使用交互菜单明确配置 AP 和是否开机恢复，不删除录制数据，不对外发送模板、凭据或带密码日志。天线和连接问题仍按 AP 排障处理。

### 开机后没有恢复 Wi-Fi

检查：

```bash
ls -l /etc/4p/wifi/autostart.enabled /etc/4p/wifi/current.conf
cat /run/4p-wifi/boot.log
wifi_setup --status
```

未启用恢复时没有 `boot.log` 属正常。检查保存配置、开机启用状态与当前连接是否一致；使用 `wifi_setup` 重新选择是否开机恢复。静态有线网口断开时，其 IPv4 路由不应妨碍 Wi-Fi；该行为不改变有线地址、网关或 metric，也不能处理上游故障或 IPv6 路由问题。

### 停止 Wi-Fi

通过有线以太网或 `1.8V` DEBUG_UART 登录后执行：

```bash
wifi_setup --disable
```

该命令停用当前 `wlan0`，不会改动有线网络配置，也不取消下次开机恢复。
