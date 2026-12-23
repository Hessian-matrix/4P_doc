# 系统烧录

(system-flashing)=

```{warning}
**仅适用于 RoboBaton 4P V2**，不适用于第一代 4P 或其他 X5 设备。正常首次使用无需重刷，直接按[首次上电](../getting-started/first-boot.md)操作。重刷会覆盖系统分区内的配置和录制文件，请先[备份到电脑](backup-and-restore.md)。
```

## V2 镜像下载与准备

| 项目 | 说明 |
|---|---|
| 系统镜像 | V2.0.0，含采集应用、ROS2、网络管理与自动校时 |
| 下载 | [4P_V2.0.0_image.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/4P_V2.0.0_image.tar.gz) · **132,208,734 字节**（实际格式为 RAR 5） |
| 烧录工具 | Windows 电脑、XBurn 及其 USB 驱动、USB 3.0 数据线、配套电源，无需调试串口 |

**下载压缩包的 SHA-256**（不是解压后整盘的摘要）：

```text
a063a4d3a687bdf2453a63e267be5086291994c4f392d4129ad6f2a5dcc2346e
```

### 先校验，再解压

在下载目录打开 PowerShell，执行以下命令。只有显示 `Archive OK` 才继续。

```powershell
$archive = '.\4P_V2.0.0_image.tar.gz'
$expected = 'a063a4d3a687bdf2453a63e267be5086291994c4f392d4129ad6f2a5dcc2346e'
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256 -ErrorAction Stop).Hash -eq $expected) {
    'Archive OK'
} else { throw 'Archive mismatch' }
```

**下载文件的扩展名为 `.tar.gz`，实际格式为 RAR 5。** 校验通过后，在文件资源管理器中显示扩展名，将文件副本改名为 `4P_V2.0.0_image.rar`。使用支持 RAR 5 的 WinRAR 或 7-Zip 解压到**新的空目录**，不要用 `tar -xzf`。

打开 `4P_V2.0.0_image\package`，应看到 `emmc_disk.simg`、`uart_usb` 文件夹和 `SHA256SUMS`。旁边的 `runtime` 是独立运行包，不用于烧录；整机已预装应用。请在 **`package` 目录**打开 PowerShell，执行以下命令。只有显示 `5/5 OK` 才进入 XBurn。

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $inventory = '66f0cae72d17075a70121eb6ef3cbcc0e8cf6ae106b63fd6abb011281a79bfff'
    if ((Get-FileHash -LiteralPath .\SHA256SUMS -Algorithm SHA256).Hash -ne $inventory) { throw 'Wrong inventory' }
    $rows = @(Get-Content -LiteralPath .\SHA256SUMS)
    if ($rows.Count -ne 5) { throw 'Invalid inventory' }
    foreach ($row in $rows) {
        if ($row -notmatch '^([0-9a-f]{64})  (.+)$') { throw 'Invalid checksum line' }
        $want, $file = $Matches[1], $Matches[2]
        if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $want) { throw "Mismatch: $file" }
    }
    '5/5 OK'
}
```

Linux 用户可先在下载目录运行 `sha256sum 4P_V2.0.0_image.tar.gz`，与上方完整摘要比对。匹配后用支持 RAR 5 的工具解压，在 `package` 目录执行 `sha256sum --strict -c SHA256SUMS`，应有 5 项 `OK`。

```{important}
**任一校验失败都不要烧录。** 同名文件可能是旧包，旧包自己的清单也可能全部通过。请重新下载并从压缩包校验开始；若仍不匹配，向[产品支持](../release-and-support.md)提供文件大小和实际摘要。改名不能解决摘要不符的问题。不要混用其他包或修改清单。
```

## 重刷与数据保留

使用配套的最小烧录包、分区布局兼容、未勾选 `Full eMMC erase` 且未另外擦除或格式化数据分区时，正常重刷会保留 `/userdata`。系统分区内的配置和应用则恢复为镜像默认值。使用其他镜像或烧录选项时，请重新确认哪些数据会被保留。

网页默认录制目录 `/root/demo/save_data` 和 CLI/YAML 默认目录 `/root/demo/save_mp4/` 位于系统分区，重刷时会被覆盖，请先复制到电脑。保留的 `/userdata/startup.sh` 仍可能运行。若数据文件系统严重损坏，启动恢复时可能自动格式化该分区。重刷不能替代备份，也不等同于清空全部数据。详见[配置备份、迁移与恢复默认设置](backup-and-restore.md)。

## 按键＋USB 烧录

### 1. 准备镜像与连接

1. 准备 Windows 电脑、XBurn、可传数据的 USB 3.0 线，以及匹配本板的完整镜像包。电脑须已安装 XBurn 所需的 USB 驱动。
2. 确认两级校验均通过。使用 TF 卡录制时，先停止录制并等待保存完成，在网页安全弹出，确认可取卡后再拔卡。
3. 正常结束采集和保存，备份所需数据，再关闭设备电源。用 USB 数据线连接电脑与板卡 USB3 接口；板卡仍须使用配套电源供电。
4. **先按住 SW1，再给板卡上电或复位；保持按住，直到电脑/XBurn 识别 Fastboot 设备后松开。** 不需要调试串口线。正常开机后的 USB 网卡不是 Fastboot 烧录设备。

### 2. 配置 XBurn

下图按操作顺序标出需要核对的配置项；图中路径仅作示例。

```{figure} ../../image/flash_config.png
:alt: XBurn 按键加 USB 烧录配置，突出 X5、USB、Fastboot、Emmc、secure、镜像目录、USB 3.0 和 Start Burn

按键＋USB 烧录配置（XBurn v1.2.1 原始窗口布局，800 × 882）
```

| 图中编号 | 配置项 | 设置或操作 |
|---|---|---|
| 1 | Product Type | `X5` |
| 2 | Link Type | **`USB`** |
| 3 | Download Mode | **`Fastboot`** |
| 4 | Storage | `Emmc`（eMMC） |
| 5 | Firmware Type | `secure` |
| 6 | Image Directories / Browse | 选择刚才校验过的 `4P_V2.0.0_image\package` 目录，不选上级目录、压缩包或单个 `.simg` 文件 |
| 7 | Enable USB 3.0 Mode | **勾选**，使用 USB 3.0 烧录模式 |
| 8 | Start Burn | 确认设备已识别、配置与镜像目录无误后点击 |

```{warning}
请保持 `Full eMMC erase`、`Enable partition backup/restore function` 和 `Burn specified partition image` 三项未勾选。保留数据还需满足上文所列的镜像、分区和文件系统条件。写入期间请保持电源和 USB 连接稳定，不要拔线或按复位键。
```

### 3. 烧录与重新启动

1. 点击 **Start Burn**，等待 XBurn 报告烧录成功；未成功时不要将进度条或部分分区完成当作整包成功。
2. 图示已勾选 `Reboot after burning`，成功后设备会自动重启。若未勾选，则在烧录成功后按工具提示重新启动；**正常启动时不要按住 SW1**，否则会再次进入 Fastboot。
3. 等待系统启动，按[首次上电](../getting-started/first-boot.md)检查网络、预装应用和版本。重新烧录后使用镜像默认配置；按上文范围检查保留的数据，不沿用旧网络设置，也不自动导入旧配置。
4. 未识别设备时，先核对供电、USB 数据线/接口、USB 驱动及“先按住 SW1 再上电”的顺序；仍失败时停止写入并联系[产品支持](../release-and-support.md)。


## 识别系统与查看配套默认设置

烧录后，在设备终端执行以下只读命令。`/etc/version` 标识系统镜像，应用版本请分别查看对应程序的输出：

```bash
cat /etc/version
cat /etc/os-release
uname -r
cat /root/demo/VERSION
/root/demo/start_sensor_demo.sh status
```

本包的 `/etc/version` 以 `4P-V2-release-2.0.0-7d61aabac8f9d2e5` 结尾。正常启动后应看到 `autostart=enabled` 和 `sensor_demo=running`。连接热点后打开 `http://192.168.5.1/`，确认四路画面和 IMU 数据持续更新。若版本不符，先核对下载文件和 XBurn 目录，不要通过全盘擦除排查。

| 组成 | 配套系统默认设置 |
|---|---|
| 网络与登录 | 有线出厂 IP 为 `192.168.1.12/24`，账号/密码为 `root` / `root`；修改地址后使用实际地址，不改变其他设备的出厂默认值 |
| non-ROS | `/root/demo` 已预装，开机自动启动 `sensor_demo`。默认四路 `1280x1088@30fps`、IMU `800Hz`，开启网页预览，关闭 RTSP，不自动录制。相机 `official` 估算触发时间，IMU `host` 估算采样时间。二者不能直接表示实际同步精度，详见[时间同步](../time-sync/system-time-sync.md) |
| ROS2 | `/root/ros2_demo/install` 与 `/opt/ros/humble` 已预装，不依赖首次启动解压，不自动启动采集；使用包内环境脚本，运行前先正常退出 non-ROS |
| 系统依赖 | 镜像提供 Python `3.10.12`、C++/SDK 运行库，以及 Wi-Fi、调试串口策略、温控与 USB 管理工具；不是仅复制两个应用目录即可补齐的内容 |
| USB | 出厂开机默认是 USB3 Device/CDC NCM。板端 USB 地址 `192.168.7.2/24` 与有线独立；电脑须支持 CDC NCM。可手动选择 ECM，不自动回退。详见 [USB 使用与切换](../usage/usb-gadget-switch.md) |
| Wi-Fi | 无既有 Wi-Fi 设置时，默认提供 `RoboBaton-4P` WPA2 热点，5 GHz 信道 `36`（20 MHz、非 DFS），使用随设备提供的密码；板端 `192.168.5.1/24`，DHCP `192.168.5.2–192.168.5.254`、租期 `12` 小时并自动续租，连接后打开 `http://192.168.5.1/`。AP 可选 2.4/5 GHz，一次一个频段，不自动回退；以设备允许的信道与当地法规为准。普通重启保留 AP/STA、频段/信道与停用选择，重烧 system 恢复镜像的 5 GHz 默认值，不恢复旧 userdata 配置；可与 USB 网卡共存。信道与限制详见{ref}`出厂热点与快速连接 <wifi-factory-hotspot>` |
| 系统时间 | 默认 `Asia/Shanghai`（UTC+08:00），开机启动 `ntpd`，通过公网 NTP 服务器自动校时；无可达时间源时等待网络恢复，录制前按 [NTP 同步](../time-sync/ntp-sync.md) 检查 |
| 配置保留 | 普通重启保留手动设置。重刷系统会重置 Wi-Fi、串口登录、应用自启、USB、DNS、有线网络和应用参数，不会自动从 `/userdata` 恢复旧设置。请按[备份与恢复](backup-and-restore.md)迁移配置，无需手动删除 bag、MP4 或日志。 |

按[首次上电](../getting-started/first-boot.md)使用预装应用，无需重复安装或启动第二个实例。

## 运行包更新

如果只更新 non-ROS 或 ROS2 应用，无需重刷系统，请按[部署、升级与回滚](../development/deployment-and-upgrade.md)操作。
