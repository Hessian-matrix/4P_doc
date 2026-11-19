# Configuration Backup, Migration, and Reset

This page explains which settings to back up, how to migrate them, and how to restore system defaults by reflashing the matching image. For application upgrades, use [Deployment, Upgrade, and Rollback](../development/deployment-and-upgrade.md).

## Storage and Reflash Scope

```{list-table}
:header-rows: 1
:widths: 24 46 30
:class: configuration-table storage-scope

* - Contents
  - Location
  - Behavior after reflashing the matching image
* - System and preinstalled applications
  - System and application partitions, including:

    - `/etc`
    - `/root/demo`
    - `/root/ros2_demo`
    - `/app`
  - Locations covered by the image return to image contents
* - Network, Wi-Fi, USB, autostart, and interface-test settings
  - - `/etc/network/interfaces`
    - `/etc/4p/`
    - `/etc/4p-usb-default.json`
    - `/etc/4p-usb-network.json`
  - Return to image defaults; Wi-Fi initializes the factory hotspot without saved state
* - DNS, fan control, and time settings
  - - `/etc/default/x5-dns`
    - `/etc/default/x5-fanctl`
    - `/etc/ntp.conf`
    - `/etc/default/ntpd`
    - `/etc/timezone`
    - `/etc/localtime`
  - Return to image defaults
* - Application parameters
  - - `/root/demo/config/`
    - `/root/ros2_demo/install/share/robobaton_4p_ros2_demo/config/`
  - Return to image defaults
* - Separate data partition
  - `/userdata`
  - Normally retained, subject to the conditions below
* - Custom boot script
  - `/userdata/startup.sh`
  - Retained with data; may still execute at boot if executable
```

The matching minimal flash package ends before the `private` and `userdata` partitions and contains no write payload for either partition. Retention requires a matching image, `Full eMMC erase` disabled, no separate data-partition erase or format, and a compatible partition layout. Check other images and flash options separately. Boot scripts check the data filesystem and may automatically format it if serious errors remain after repair; retention does not replace a backup.

```{warning}
The Web dashboard's runtime-directory / eMMC destination is `/root/demo/save_data`; the CLI/YAML default is `/root/demo/save_mp4/`. Both reside in the system partition and are overwritten by reflashing. Only files actually stored in `/userdata` fall within the retention scope above. TF-card data is on external media; stop recording normally, follow [TF Card Usage](../getting-started/tf-card.md) to unmount, and then remove the card. Keep another copy of important configuration and recordings on a computer.
```

Use these read-only commands on the device to inspect actual mounts rather than inferring partitions from directory names:

```bash
findmnt -T /
findmnt -T /userdata
findmnt -T /root/demo
```

## Back Up Configuration

Run as root on the device. Do not change settings during backup. Stop recording from the Web dashboard and wait for finalization before maintenance. The commands below archive only the listed settings and boot script, excluding recordings, application runtime packages, and system images. Back up any additional programs, configuration, and data not listed here separately. Backup-directory access is restricted, but configuration may contain Wi-Fi passwords; do not publish it.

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

Missing optional files are skipped. Some policies use absence to select defaults; do not replace absence with arbitrary empty files. `/etc/resolv.conf` is a runtime resolver file: back up the DNS settings that generate it instead.

Run the following on the computer to copy the entire backup directory, replacing the address and directory as indicated. Copy recordings separately per [Saving Data](../usage/save-data-guide.md); an MP4 recording requires its complete session directory.

```bash
X5_IP=192.168.1.12             # Replace with the current board IP.
BACKUP_NAME=4p-config-ABCDEF   # Replace with the directory printed above.
scp -r "root@${X5_IP}:/userdata/config-backups/${BACKUP_NAME}" .
```

## Selective Restore and Migration

To recover settings after reflashing, copy the complete backup directory back to the device, verify `SHA256SUMS`, and extract into a review directory. Use only trusted backups you created; do not extract directly into `/`:

```bash
BACKUP_DIR=/userdata/config-backups/4p-config-ABCDEF  # Replace with the backup directory.
(cd "$BACKUP_DIR" && sha256sum -c SHA256SUMS)
RESTORE_DIR=$(mktemp -d /root/4p-config-review-XXXXXX)
tar -xzf "$BACKUP_DIR/config.tar.gz" -C "$RESTORE_DIR"
printf 'Review directory: %s\n' "$RESTORE_DIR"
```

1. Compare `system-info.txt` with the current software and confirm hardware, parameter-schema, and runtime-library compatibility. When migrating to another device, assign appropriate IP addresses and check network and installation differences; do not clone all of `/etc`, account files, or SSH host keys.
2. Select the settings you need from the review directory. Do not overwrite the root directory with the entire backup or automatically execute the archived `/userdata/startup.sh`.
3. Apply settings individually using the table below, retaining root ownership and original permissions. Wi-Fi profiles and enable markers, UART policy, and application autostart have related state; do not restore them by overlaying `/etc/4p/`.

```{list-table}
:header-rows: 1
:widths: 24 76
:class: configuration-table restore-methods

* - Setting
  - Restore method
* - Wired networking
  - Refer to the backup and edit existing settings per [First Power-On](../getting-started/first-boot.md); prepare an independent management path before applying
* - Wi-Fi
  - Recreate mode, network, and autostart choices through `wifi_setup` per [Wi-Fi Configuration](../getting-started/wifi-configuration.md)
* - USB
  - Restore function and addressing through `switch_usb_gadget` per [USB Configuration](../usage/usb-gadget-switch.md); immediate application may disconnect the link
* - UART login and application autostart
  - Set through `uart-autologin` and `start_sensor_demo.sh` per [First Power-On](../getting-started/first-boot.md) and [Application Lifecycle](../usage/non-ros-demo.md)
* - Application YAML, DNS, fan control, NTP, and timezone
  - Compare and restore needed parameters individually; see [NTP Sync](../time-sync/ntp-sync.md) for time settings. Do not replace programs, libraries, or boot scripts
```

For example, after confirming parameter compatibility, restore non-ROS YAML in the same device shell session used above. This normally stops and restarts acquisition without managing `cam-service`:

```bash
cd /root/demo
./start_sensor_demo.sh stop
cp -p "$RESTORE_DIR/root/demo/config/sensor_config.yaml" config/sensor_config.yaml
./start_sensor_demo.sh restart
```

After restoration, check all four previews, IMU, networking, recording destinations, time, and autostart. Verify a new recording per [Saving Data](../usage/save-data-guide.md). Reachability alone does not establish correct configuration; changing paths does not migrate existing recordings.

## Restore Factory Settings by Reflashing, Retaining the Data Partition

The initial release uses [System Flashing](system-flashing.md) to restore image defaults; there is no separate one-command factory reset:

1. Copy configuration and required recordings to a computer and verify the backups, especially recordings in the system partition.
2. Review retained `/userdata/startup.sh` and the custom programs it invokes; they may still take effect after reflashing. Disable only custom entries whose ownership is confirmed, without deleting the entire data directory.
3. Use the complete image package matched to the hardware and the normal flash workflow. Leave `Full eMMC erase` unchecked and do not separately format `userdata`.
4. Boot using image-default networking and parameters: wired `192.168.1.12/24`, USB `192.168.7.2/24`. See [First Power-On](../getting-started/first-boot.md) for Wi-Fi and application defaults, and recheck initial time synchronization.
5. To keep defaults, do not import the old settings. For migration, follow the selective-restore procedure above.

This restores system and application settings covered by the image. It retains the data partition and its custom state, and does not securely erase data. Contact Product Support for a separate complete-erasure procedure; full-disk erasure is not the routine way to restore defaults.
