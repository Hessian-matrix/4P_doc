# TF Card (microSD) Usage

## 1. Purpose and Safety Boundaries

A TF card can serve as a data disk on an already flashed system; this does not require reflashing or change the system boot medium.

```{warning}
Do not remove the card or cut power during recording or writes. Before removal, finish every application writing to the card normally, wait for finalization, sync, and successfully unmount. Back up existing data first. Never partition, format, repair, or write raw data to an unidentified device, especially the system eMMC.
```

**No manual mount is needed with the matching system and Web UI.** At boot or on insertion, the system checks one SD card (whole-disk filesystem or single partition) and mounts it at `/mnt/sdcard` if it passes. It never formats or repairs the card automatically. Prefer exFAT for large files. Wait for the Web UI to report ready and check the filesystem and available capacity before selecting TF. Capture works without a card; TF recording never falls back to eMMC.

**Removal:** Stop recording, wait for finalization, and check the outcome. Close applications using the card and confirm safe ejection in the Web UI. Remove the card only when explicitly told it is safe, not on request acceptance, timeout, or a busy indication. Reinsert the card to mount it automatically again.

**Make a short trial recording first:** Use the same camera count, resolution, frame rate, and recording format planned for the longer session. Select TF, start recording, and observe the recording state and written size. Stop normally, wait for finalization, and check the final result and output path. Confirm the files are on the card and readable before starting a long recording. A short trial can reveal mounting, format, or write problems; it does not establish sustained performance or loss-free long recordings.

The terminal steps below are for troubleshooting or systems without automount. Skip manual mounting and unmounting in sections 4 and 6 for a managed card. Use the actual mountpoint in section 5 and do not run a second capture application concurrently.

Check each step separately: whether the card is seated, whether an SD block device is detected, whether its filesystem is mounted, and whether recording succeeds. Creating a directory or seeing `/media` does not establish a TF mount: `/media` itself may be tmpfs. Continuing after a failed mount can write into RAM or the system disk.

## 2. Check Detection Without Writing

Run in a board terminal:

```sh
cat /proc/partitions
lsblk -o NAME,MAJ:MIN,RM,SIZE,RO,TYPE,FSTYPE,MOUNTPOINT
for d in /sys/class/block/mmcblk*; do
    [ -f "$d/device/type" ] || continue
    printf '%s: ' "${d##*/}"
    cat "$d/device/type"
done
cat /proc/mounts
```

Distinguish devices by type, not only their name or the `RM` column:

| Observation | Meaning and next step |
|---|---|
| Whole-disk `device/type` is `MMC` | Usually onboard eMMC; cross-check the root partition and mounts. Do not format it as a TF card. |
| Whole-disk `device/type` is `SD`, with `/dev/mmcblkN` present | The TF card has enumerated; check its partitions, filesystem, and mounts next. The number is not guaranteed to remain fixed. |
| `/dev/mmcblkNp1` exists | The first partition was parsed; this does not establish a mount or writability. |
| Only MMC, without any SD block device | The card has not enumerated, rather than merely being unmounted. Follow section 7 before mounting or formatting. |
| The only additional MMC-bus device is `SDIO` | This may be a wireless module, not a TF storage disk. |

For example, if `/dev/mmcblk0p9` is mounted as `/` and `mmcblk0/device/type` is `MMC`, that device is the system disk. A capacity near 32GB does not make it the inserted card.

## 3. Select the Device and Filesystem

**Continue only after section 2 has identified an SD device.** These variables are examples and must match your actual system. Run subsequent blocks in the same board shell:

```sh
TF_DISK=mmcblk1             # replace with the whole disk whose type is SD
TF_DEV=/dev/mmcblk1p1       # replace with the card's actual filesystem partition
TF_MOUNT=/media/tfcard      # dedicated mountpoint, not an existing business directory
cat "/sys/class/block/$TF_DISK/device/type"
lsblk -o NAME,MAJ:MIN,SIZE,RO,TYPE,FSTYPE,MOUNTPOINT "/dev/$TF_DISK"
blkid -p "$TF_DEV"
findmnt -rn -S "$TF_DEV" -o SOURCE,TARGET,FSTYPE,OPTIONS
cat /proc/filesystems
```

An unmounted device normally gives no output and a nonzero status from `findmnt -S`. If already mounted, first identify its purpose and use the confirmed mountpoint; do not mount it again or cover it. If the card has a whole-disk filesystem without partitions, use the whole disk for `TF_DEV` only after `blkid -p /dev/mmcblkN` confirms it. Do not guess or create `p1`. If `blkid` cannot identify a filesystem, back up and inspect the card on a computer rather than formatting it immediately.

| Filesystem | Guidance |
|---|---|
| ext4 | Prefer for long Linux acquisition sessions; Windows does not read it natively. Confirm that the supplied system supports the chosen ext4 features when preparing a card. |
| exFAT | Convenient for exchanging large files with a computer; confirm support in the supplied system. Computer readability alone does not establish board support. |
| FAT32 (`vfat`) | Maximum individual file size is `4GiB−1` bytes. Unsuitable for bags or individual MP4 files that may exceed it. Do not assume the recorder automatically splits files. |

Match card capacity, speed class, and model to the actual board, BSP, and acquisition load. Check device detection, mounting, and writability separately before use. Before preparing a new card on a computer, back up its contents and confirm the selected device is the TF card, then use appropriate partitioning and formatting tools. Never reuse a system-disk device name blindly.

## 4. Mount Manually

These are user-initiated mounting steps that change mount state. Continue only with an enumerated card, a healthy filesystem, and a free mountpoint. Any failed step stops the subshell:

```sh
(
    set -eu
    test "$(cat "/sys/class/block/$TF_DISK/device/type")" = SD
    test -b "$TF_DEV"
    if [ "$TF_DEV" != "/dev/$TF_DISK" ]; then
        test "$(lsblk -ndo PKNAME "$TF_DEV")" = "$TF_DISK"
    fi
    if findmnt -rn -S "$TF_DEV"; then
        echo 'Device is already mounted; identify its purpose first.' >&2
        exit 1
    fi
    if mountpoint -q "$TF_MOUNT"; then
        echo 'Mountpoint is in use; identify its purpose first.' >&2
        exit 1
    fi
    mkdir -p "$TF_MOUNT"
    FSTYPE=$(blkid -p -s TYPE -o value "$TF_DEV")
    case "$FSTYPE" in
        ext4|exfat|vfat) ;;
        *) echo 'Filesystem is unidentified or outside this example.' >&2; exit 1 ;;
    esac
    mount -t "$FSTYPE" -o rw,nosuid,nodev,noexec "$TF_DEV" "$TF_MOUNT"
    findmnt -rn -M "$TF_MOUNT" -o SOURCE,TARGET,FSTYPE,OPTIONS
    df -h "$TF_MOUNT"
)
```

Before writing, confirm that SOURCE is the selected TF filesystem device, the filesystem type is correct, and OPTIONS contains `rw`. This data-only mount uses `noexec`, not execution of programs stored on the card. Mounting hides existing files beneath the mountpoint, so use a dedicated empty directory.

For viewing existing files only, replace `rw,nosuid,nodev,noexec` with `ro,noload,nosuid,nodev,noexec` for ext4 or `ro,nosuid,nodev,noexec` for exFAT/FAT32. For ext4, `ro` alone may still replay the journal and write to the card. `noload` skips journal recovery: an uncleanly unmounted card can expose inconsistent data. Do not begin normal writing directly in that state. Back up important or damaged data before handling the unmounted filesystem.

Manual mounts do not automatically survive reboot. Check again after every boot or card replacement. Do not copy a generic `/etc/fstab` entry blindly: the supplied system's mount timing, missing-card handling, UUID uniqueness, and application startup prerequisites require separate confirmation.

## 5. Save Acquisition Data to the Card

First follow [Data Saving](../usage/save-data-guide.md) for runtime-package, camera/IMU, `cam-service`, tool, and capacity checks. Keep `cam-service` running and avoid concurrent camera applications. Merely changing the default path to an unmounted directory is insufficient.

This example creates the output directory and starts MP4 recording only after confirming that the selected TF card is mounted and writable. First follow [Stop the Application](first-boot.md#7-stop-the-application) to gracefully stop the boot-started `sensor_demo`; stopping recording in the browser alone does not release camera resources.

```sh
(
    set -eu
    test "$(cat "/sys/class/block/$TF_DISK/device/type")" = SD
    test -b "$TF_DEV"
    if [ "$TF_DEV" != "/dev/$TF_DISK" ]; then
        test "$(lsblk -ndo PKNAME "$TF_DEV")" = "$TF_DISK"
    fi
    EXPECTED=$(lsblk -dnro MAJ:MIN "$TF_DEV")
    test -n "$EXPECTED"
    test "$(findmnt -rn -M "$TF_MOUNT" -o MAJ:MIN)" = "$EXPECTED"
    case ",$(findmnt -rn -M "$TF_MOUNT" -o OPTIONS)," in
        *,rw,*) ;;
        *) echo 'TF mount is not writable; stop saving.' >&2; exit 1 ;;
    esac
    df -h "$TF_MOUNT"
    mkdir -p "$TF_MOUNT/robobaton"
    cd /root/demo  # replace with the actual full runtime package directory
    ./sensor_demo --fps 30 --codec h264 \
        --sample-rate-hz 800 --print-rate-hz 0 \
        --record-mp4-dir "$TF_MOUNT/robobaton/run_mp4"
)
```

For a ROS1 bag, replace the final `--record-mp4-dir ...` with `--record-bag "$TF_MOUNT/robobaton/run.bag"`; do not enable both modes together. With YAML, set `save_data.save_path` to an absolute path under the confirmed TF mount and still check mount identity before starting.

Use `Ctrl+C` to finish foreground recording normally, then wait for finalization. Check the exit status, `SENSOR_MP4_RESULT` or `SENSOR_BAG_RESULT`, and final health counters as described in Data Saving. File presence, playable RTSP, and a successful mount are not substitutes for complete-save criteria. Before a production-length session, validate sustained throughput, free capacity, and data integrity under the actual acquisition load; card-label speed ratings do not guarantee zero loss.

## 6. Unmount and Remove

1. Finish every application writing to the card normally and wait for recorder finalization. Stopping `cam-service` is not a substitute for stopping recording.
2. Move the current and other terminals outside the mountpoint, then sync and unmount:

   ```sh
   cd /
   sync
   umount "$TF_MOUNT"
   findmnt -rn -M "$TF_MOUNT"
   ```

3. Unmounting is complete only if `umount` succeeds and the last command reports no mount record. For `target is busy`, inspect users with `fuser -m "$TF_MOUNT"` and exit each application through its own normal protocol. Do not kill unknown processes or bypass the problem with forced/lazy unmounting.
4. Remove the card only after successful unmount and confirmation that no users remain. Never remove it or cut power during recording or writes; after reinsertion, repeat enumeration and mount-identity checks from section 2.

## 7. Troubleshooting

| Symptom | Checks |
|---|---|
| Card inserted but no SD block device | Check orientation and seating. Inspect the card with a reader or try a known-good card. After reinsertion, inspect `dmesg`, `/sys/class/mmc_host/`, and `device/type`. Formatting does not solve failure to enumerate. |
| MMC host exists but no SD device | A host alone does not establish TF detection. Read `/sys/kernel/debug/mmcN/ios` if available, record `dmesg` and device-detection results, and contact product support. `0 Hz` or `power mode: off` alone does not identify the cause. Do not arbitrarily change hardware configuration, toggle GPIO, unbind drivers, rescan, or format. |
| SD device exists but no `p1` | The card may lack a partition table or it was not parsed. Inspect with `lsblk`/`blkid` without writing, then back up before changes. |
| `unknown filesystem type` / `wrong fs type` | Cross-check the partition, `blkid`, and filesystems supported by the supplied system; filesystem damage is another possibility. Do not repeatedly force mounting, repair a mounted filesystem, or immediately format. |
| `Read-only file system` / I/O error | Inspect mount options, the `lsblk` RO column, and errors in `dmesg`. Stop saving and back up first; do not force a remount to hide media errors. |
| Failure near 4GiB per file | Check for FAT32; after backup, consider ext4/exFAT supported by the supplied system. |
| Directory survives reboot but the card is unmounted | Manual mounts are not persistent. Repeat sections 2–4. A directory or free space reported by `df` does not mean data will be written to the TF card; verify the exact mountpoint and device number. |

See [Linux mount(8)](https://man7.org/linux/man-pages/man8/mount.8.html) for mount options and ext4 read-only journal behavior.
