# System Flashing

(system-flashing)=

```{warning}
**For RoboBaton 4P V2 only.** Do not use this image on first-generation 4P units or other X5 devices. For normal first use, follow [First Power-On](../getting-started/first-boot.md) without reflashing. Reflashing overwrites settings and recordings on the system partition. [Back them up to a computer](backup-and-restore.md) first.
```

## V2 Image Download and Preparation

| Item | Description |
|---|---|
| System image | V2.0.0, including capture applications, ROS2, network management, and automatic time synchronization |
| Download | [4P_V2.0.0_image.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/4P_V2.0.0_image.tar.gz) · **132,208,734 bytes** (RAR 5 format) |
| Equipment | Windows PC, XBurn and its USB driver, USB 3.0 data cable, and the supplied power supply. No debug UART required. |

**SHA-256 of the downloaded archive** (not the extracted disk image):

```text
a063a4d3a687bdf2453a63e267be5086291994c4f392d4129ad6f2a5dcc2346e
```

### Verify before extracting

Open PowerShell in the download folder. Continue only if the following commands print `Archive OK`.

```powershell
$archive = '.\4P_V2.0.0_image.tar.gz'
$expected = 'a063a4d3a687bdf2453a63e267be5086291994c4f392d4129ad6f2a5dcc2346e'
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256 -ErrorAction Stop).Hash -eq $expected) {
    'Archive OK'
} else { throw 'Archive mismatch' }
```

**The download retains the `.tar.gz` filename but contains a RAR 5 archive.** Only after the hash matches, enable file extensions in File Explorer and rename a copy to `4P_V2.0.0_image.rar`. Extract it into a **new, empty folder** using a RAR 5 compatible version of WinRAR or 7-Zip. Do not use `tar -xzf`.

Open `4P_V2.0.0_image\package`. It should contain `emmc_disk.simg`, the `uart_usb` folder, and `SHA256SUMS`. The adjacent `runtime` folder contains standalone application packages, not flashing files. The system already includes the applications. Open PowerShell in **`package`** and run the following check. Continue to XBurn only if it prints `5/5 OK`.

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

On Linux, run `sha256sum 4P_V2.0.0_image.tar.gz` in the download folder and compare the entire digest above. Only after a match, extract with a RAR 5 compatible tool and run `sha256sum --strict -c SHA256SUMS` in `package`. Expect five `OK` results.

```{important}
**Do not flash if either check fails.** An older archive may have the same filename and pass its own internal checks. Download again and start with the archive hash. If it still differs, send the file size and actual digest to [Product Support](../release-and-support.md). Renaming a file cannot fix a hash mismatch. Do not mix packages or edit the inventory.
```

## Reflashing and Data Retention

Normal reflashing retains `/userdata` only with the matching minimal package, a compatible partition layout, `Full eMMC erase` disabled, and no separate erase or format of the data partition. Applications and settings on the system partition return to their defaults. Check data retention separately if you use another image or different options.

The default browser recording directory `/root/demo/save_data` and the CLI/YAML default `/root/demo/save_mp4/` are on the system partition and will be overwritten. Copy your recordings to a computer first. A retained `/userdata/startup.sh` may still run. Startup recovery may format a severely damaged data filesystem. Reflashing is neither a backup nor a complete data wipe. See [Configuration Backup, Migration, and Reset](backup-and-restore.md).

## Button + USB Flashing

### 1. Prepare the Image and Connection

1. Prepare a Windows computer, XBurn, a USB 3.0 data cable, and a complete image package matching this board. Install the USB driver required by XBurn on the computer.
2. Confirm both checks passed. If recording to a TF card, stop recording, wait for finalization, and eject it in the Web interface. Remove it only after confirmation.
3. Finish acquisition and recording normally, back up required data, and power the device off. Connect the computer to the board's USB3 port with the data cable; the board still requires its matching power supply.
4. **Hold SW1 before applying power or resetting the board. Keep it held until the computer/XBurn recognizes the Fastboot device, then release it.** No debug-console cable is required. The USB network interface after normal startup is not a Fastboot flashing device.

### 2. Configure XBurn

The numbered highlights below identify the settings to check in order. The image path is only an example.

```{figure} ../../image/flash_config.png
:alt: XBurn button and USB flashing settings highlighting X5, USB, Fastboot, Emmc, secure, the image directory, USB 3.0, and Start Burn

Button + USB flashing configuration (XBurn v1.2.1 original window layout, 800 × 882)
```

| Number | Setting | Value or action |
|---|---|---|
| 1 | Product Type | `X5` |
| 2 | Link Type | **`USB`** |
| 3 | Download Mode | **`Fastboot`** |
| 4 | Storage | `Emmc` (eMMC) |
| 5 | Firmware Type | `secure` |
| 6 | Image Directories / Browse | Select the verified `4P_V2.0.0_image\package` folder, not its parent, the archive, or a single `.simg` file |
| 7 | Enable USB 3.0 Mode | **Checked**, for USB 3.0 flashing |
| 8 | Start Burn | Click only after the device is recognized and settings/image directory are correct |

```{warning}
Leave `Full eMMC erase`, `Enable partition backup/restore function`, and `Burn specified partition image` unchecked. Data retention also depends on the image, partition layout, and filesystem conditions above. Keep power and USB connected during writing. Do not press reset.
```

### 3. Flash and Restart

1. Click **Start Burn** and wait for XBurn to report success. A progress bar or some completed partitions do not establish successful flashing of the full package.
2. `Reboot after burning` is checked in the example, so the device restarts automatically after success. If unchecked, restart as prompted by the tool after flashing succeeds. **Do not hold SW1 for normal startup**, or the board will enter Fastboot again.
3. Wait for the system to boot, then check networking, preinstalled applications, and versions per [First Power-On](../getting-started/first-boot.md). Use the image's defaults after reflashing. Check retained data against the scope above; do not reuse old network settings or automatically import old configuration.
4. If no device is recognized, check power, USB data cable/port, USB driver, and the order of holding SW1 before power-on. If it still fails, stop writing and contact [Product Support](../release-and-support.md).


## Identify the System and Check Defaults

After flashing, run these read-only commands in the device terminal. `/etc/version` identifies the system image. Check each application separately for its software version:

```bash
cat /etc/version
cat /etc/os-release
uname -r
cat /root/demo/VERSION
/root/demo/start_sensor_demo.sh status
```

For this image, `/etc/version` ends in `4P-V2-release-2.0.0-7d61aabac8f9d2e5`. After boot, expect `autostart=enabled` and `sensor_demo=running`. Connect to the hotspot, open `http://192.168.5.1/`, and check that all four views and IMU readings keep updating. If the version differs, verify the download and XBurn directory first. Do not erase the entire disk to troubleshoot.

| Component | Defaults on the matching system |
|---|---|
| Network and login | Factory Ethernet IP is `192.168.1.12/24`, with account/password `root` / `root`. Use the actual address after changing it; that does not change other devices' factory defaults |
| non-ROS | `sensor_demo` starts at boot from `/root/demo`. Defaults: four cameras at `1280x1088@30fps`, IMU at `800Hz`, browser preview on, RTSP off, and no automatic recording. Camera `official` timestamps estimate trigger time. IMU `host` timestamps estimate sample time. Neither measures synchronization accuracy. See [Time Synchronization](../time-sync/system-time-sync.md). |
| ROS2 | `/root/ros2_demo/install` and `/opt/ros/humble` are preinstalled without first-boot extraction or automatic acquisition. Use the package environment script and gracefully exit non-ROS before running ROS2 |
| System dependencies | The image supplies Python `3.10.12`, C++/SDK runtime libraries, Wi-Fi, debug-console policy, fan control, and USB management tools. Copying only the two application directories does not supply these components |
| USB | The factory default is USB3 Device/CDC NCM. Board USB address `192.168.7.2/24` is independent of Ethernet. The computer must support CDC NCM. You can select ECM manually; there is no automatic fallback. See [USB Usage and Switching](../usage/usb-gadget-switch.md) |
| Wi-Fi | Without existing Wi-Fi settings, the default is the `RoboBaton-4P` WPA2 hotspot on 5 GHz channel `36` (20 MHz, non-DFS), using the supplied password. Board: `192.168.5.1/24`; DHCP: `192.168.5.2–192.168.5.254`, renewable `12`-hour lease. Connect and open `http://192.168.5.1/`. AP supports selectable 2.4/5 GHz, one band at a time, without automatic fallback; use channels permitted by the device and local regulations. Normal reboot preserves AP/STA, band/channel, or disabled choices; reflashing system restores the image's 5 GHz default without restoring old userdata configuration. It can coexist with USB networking. See {ref}`Factory Hotspot and Quick Connection <wifi-factory-hotspot>` for channels and limits |
| System time | Defaults to `Asia/Shanghai` (UTC+08:00), with boot-started `ntpd` automatically synchronizing from public NTP servers. Without a reachable source, it waits for network connectivity. Check [NTP Sync](../time-sync/ntp-sync.md) before recording |
| Saved settings | Normal reboots keep your settings. Reflashing resets Wi-Fi, serial login, application autostart, USB, DNS, Ethernet, and application settings. It does not automatically restore old settings from `/userdata`. See [Backup and Restore](backup-and-restore.md) to migrate settings. You do not need to manually delete bag files, MP4 files, or logs. |

Follow [First Power-On](../getting-started/first-boot.md) to use the preinstalled applications. Do not reinstall them or start a second instance.

## Runtime Package Updates

To update only the non-ROS or ROS2 application, follow [Deployment, Upgrade, and Rollback](../development/deployment-and-upgrade.md). You do not need to reflash the system.
