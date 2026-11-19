# 配置备份、迁移与恢复默认设置

本页说明哪些设置需要备份、如何迁移，以及如何通过重刷配套镜像恢复系统默认设置。应用程序升级使用[部署、升级与回滚](../development/deployment-and-upgrade.md)。

## 存储与重刷范围

```{list-table}
:header-rows: 1
:widths: 24 46 30
:class: configuration-table storage-scope

* - 内容
  - 位置
  - 重刷配套镜像后的行为
* - 系统和预装应用
  - 系统及应用分区，包括：

    - `/etc`
    - `/root/demo`
    - `/root/ros2_demo`
    - `/app`
  - 镜像覆盖范围内恢复为镜像内容
* - 网络、Wi-Fi、USB、自启及接口测试设置
  - - `/etc/network/interfaces`
    - `/etc/4p/`
    - `/etc/4p-usb-default.json`
    - `/etc/4p-usb-network.json`
  - 恢复镜像默认；Wi-Fi 无保存状态时初始化出厂热点
* - DNS、温控及时间设置
  - - `/etc/default/x5-dns`
    - `/etc/default/x5-fanctl`
    - `/etc/ntp.conf`
    - `/etc/default/ntpd`
    - `/etc/timezone`
    - `/etc/localtime`
  - 恢复镜像默认
* - 应用参数
  - - `/root/demo/config/`
    - `/root/ros2_demo/install/share/robobaton_4p_ros2_demo/config/`
  - 恢复镜像默认
* - 独立数据分区
  - `/userdata`
  - 正常保留，前提见下文
* - 自定义开机脚本
  - `/userdata/startup.sh`
  - 随数据保留；具有执行权限时仍可能在开机运行
```

配套最小烧录包的写入范围在 `private` 和 `userdata` 分区之前结束，不含这两个分区的写入载荷。正常保留的前提是使用匹配镜像、不启用 `Full eMMC erase`、不另外擦除或格式化数据分区，并保持分区布局兼容；其他镜像或烧录选项须单独核对。启动脚本会检查数据分区文件系统，修复后仍有严重错误时可能自动格式化，数据保留不能替代备份。

```{warning}
网页“运行目录 / eMMC”保存位置是 `/root/demo/save_data`，CLI/YAML 默认保存位置是 `/root/demo/save_mp4/`，都位于系统分区，重刷会覆盖。只有实际存放在 `/userdata` 的文件属于上述保留范围。TF 卡数据位于外部介质；先正常停止录制并按[TF 卡使用](../getting-started/tf-card.md)卸载，再取卡。重要配置与录制数据均应另存到电脑，不能只在设备里留一份。
```

可在设备上只读确认实际挂载，不按目录名称猜测分区：

```bash
findmnt -T /
findmnt -T /userdata
findmnt -T /root/demo
```

## 备份配置

在板端以 root 执行。备份期间不要修改配置；先在网页正常停止录制并等待收尾，再进行维护。以下命令只打包列出的设置和启动脚本，不包含录制文件、应用运行包或系统镜像。自行增加且未列出的程序、配置及数据需另行备份。备份目录权限受限，但配置内可能含 Wi-Fi 密码，勿公开上传。

```bash
(
    set -eu
    umask 077
    backup_root=/userdata/config-backups
    mkdir -p "$backup_root"
    backup_dir=$(mktemp -d "$backup_root/4p-config-XXXXXX")
    for path in \
        etc/network/interfaces \
        etc/4p \
        etc/4p-usb-default.json \
        etc/4p-usb-network.json \
        etc/default/4p-wifi-ap \
        etc/default/x5-dns \
        etc/default/x5-fanctl \
        etc/ntp.conf \
        etc/default/ntpd \
        etc/timezone \
        etc/localtime \
        root/demo/config \
        root/ros2_demo/install/share/robobaton_4p_ros2_demo/config \
        userdata/startup.sh
    do
        if [ -e "/$path" ] || [ -L "/$path" ]; then
            printf '%s\n' "$path"
        fi
    done > "$backup_dir/files.list"
    tar -C / -czf "$backup_dir/config.tar.gz" -T "$backup_dir/files.list"
    {
        uname -r
        cat /etc/version
        cat /etc/timezone
        sha256sum /root/demo/manifest.sha256
    } > "$backup_dir/system-info.txt"
    (
        cd "$backup_dir"
        sha256sum config.tar.gz files.list system-info.txt > SHA256SUMS
        sha256sum -c SHA256SUMS
    )
    sync
    printf 'Backup directory: %s\n' "$backup_dir"
)
```

缺失的可选文件会跳过；某些策略以文件缺失表示默认行为，不要随意创建空文件替代。`/etc/resolv.conf` 是运行态解析文件，应备份生成它的 DNS 设置，而不是把运行态文件当作持久配置。

在电脑执行以下命令，将完整备份目录取回；按注释修改实际地址和目录名。录制数据另外按[保存数据](../usage/save-data-guide.md)复制，MP4 须取回完整会话目录。

```bash
X5_IP=192.168.1.12             # Replace with the current board IP.
BACKUP_NAME=4p-config-ABCDEF   # Replace with the directory printed above.
scp -r "root@${X5_IP}:/userdata/config-backups/${BACKUP_NAME}" .
```

## 选择性恢复与迁移

重刷后需要取回原配置时，先把完整备份目录复制回设备，再核对 `SHA256SUMS` 并解包到审阅目录。只使用自己生成、来源可信的备份，不直接解压到 `/`：

```bash
BACKUP_DIR=/userdata/config-backups/4p-config-ABCDEF  # Replace with the backup directory.
(cd "$BACKUP_DIR" && sha256sum -c SHA256SUMS)
RESTORE_DIR=$(mktemp -d /root/4p-config-review-XXXXXX)
tar -xzf "$BACKUP_DIR/config.tar.gz" -C "$RESTORE_DIR"
printf 'Review directory: %s\n' "$RESTORE_DIR"
```

1. 对照 `system-info.txt` 和当前软件，确认硬件、应用参数格式及配套库兼容。跨设备迁移重新分配 IP、检查网络与安装差异，不整包复制 `/etc`、账号文件或 SSH 主机密钥。
2. 从审阅目录选择需要恢复的设置；不要把所有备份文件覆盖回根目录，也不要自动执行备份中的 `/userdata/startup.sh`。
3. 按下表逐项应用，保留 root 所有权和原有文件权限。Wi-Fi 的配置及启用标记、串口策略和应用自启存在关联，不通过直接叠加 `/etc/4p/` 恢复这些状态。

```{list-table}
:header-rows: 1
:widths: 24 76
:class: configuration-table restore-methods

* - 设置
  - 恢复方式
* - 有线网络
  - 参考备份，按[首次上电](../getting-started/first-boot.md)修改现有配置；应用前准备独立管理链路
* - Wi-Fi
  - 按[Wi-Fi 配置](../getting-started/wifi-configuration.md)通过 `wifi_setup` 重建模式、网络与自启选择
* - USB
  - 按[USB 配置](../usage/usb-gadget-switch.md)通过 `switch_usb_gadget` 恢复功能和地址；立即应用可能断开连接
* - 串口登录与应用自启
  - 按[首次上电](../getting-started/first-boot.md)及[应用启停](../usage/non-ros-demo.md)使用 `uart-autologin` 和 `start_sensor_demo.sh` 设置
* - 应用 YAML、DNS、温控、NTP 与时区
  - 逐项比较并恢复需要的参数；NTP 与时区见[NTP 同步](../time-sync/ntp-sync.md)，不替换程序、库或启动脚本
```

例如，确认参数格式兼容后，在上文同一个板端会话恢复 non-ROS YAML；该操作会正常停止并重启采集，不管理 `cam-service`：

```bash
cd /root/demo
./start_sensor_demo.sh stop
cp -p "$RESTORE_DIR/root/demo/config/sensor_config.yaml" config/sensor_config.yaml
./start_sensor_demo.sh restart
```

恢复后检查四路预览、IMU、网络、保存位置、系统时间与自启状态；按[数据保存](../usage/save-data-guide.md)确认新录制结果。设备可访问不等于全部配置正确，旧录制文件也不会因修改路径自动迁移。

## 恢复出厂设置：重刷镜像，保留数据分区

首版通过[系统烧录](system-flashing.md)恢复镜像默认设置，没有独立的一键恢复出厂命令：

1. 将配置和需要的录制文件复制到电脑，并核对备份；尤其检查系统分区内的录制目录。
2. 审查保留的 `/userdata/startup.sh` 及其调用的自定义程序；它们可能在重刷后继续生效。需要停用时只处理已确认归属的自定义入口，不删除整个数据目录。
3. 使用适配硬件的完整镜像包，按正常烧录流程操作；不勾选 `Full eMMC erase`，不单独格式化 `userdata`。
4. 启动后使用镜像默认网络与参数：有线 `192.168.1.12/24`、USB `192.168.7.2/24`；Wi-Fi 与应用默认行为见[首次上电](../getting-started/first-boot.md)。首次校时须重新确认。
5. 希望维持默认设置时不要再导入旧配置；需要迁移时按上文选择性恢复。

该方式恢复的是镜像覆盖范围内的系统和应用设置，不清除数据分区及其自定义状态，也不是数据安全擦除。需要彻底清空设备时先向产品支持确认单独流程，不把全盘擦除作为日常恢复默认设置的方法。
