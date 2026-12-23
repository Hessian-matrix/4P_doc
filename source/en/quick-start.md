# Quick Start

## 1. Preview All Four Cameras

Follow [Hardware Connection and Safety](getting-started/hardware-and-safety.md) before powering on. The device starts `sensor_demo` automatically. You do not need an app or SSH. Choose a connection and open the corresponding address in your browser:

| Connection | What to do | Default preview address |
|---|---|---|
| Hotspot on a phone or computer | Select `RoboBaton-4P` and enter the supplied password | `http://192.168.5.1/` |
| Ethernet | Connect your computer and the device to the same trusted LAN and subnet | `http://192.168.1.12/` |
| USB to a computer | Use a computer with CDC NCM support and automatic IP configuration | `http://192.168.7.2/` |

If you changed the address or port, use the new value. Once all four views and the IMU readings update, you can [start recording](usage/save-data-guide.md). Rotate your phone to landscape to see all four views together. For illustrations, see {ref}`First Power-On <first-boot-web>`.

**For browser use only, skip the commands below.** Follow the examples if you want to use a video player or ROS2.

| Goal | Usage path | Suitable scenario |
|---|---|---|
| Browser preview and recording | Boot-started `sensor_demo` | View sensors and start/stop recording directly in the browser, without SSH. |
| Four-channel RTSP, IMU, UART examples | non-ROS `/root/demo` | Not using ROS2; fastest way to confirm video streams and sensor output. |
| ROS2 image and IMU topics | ROS2 `/root/ros2_demo/install` | Subscribe to raw/compressed images, CameraInfo, exposure observations, IMU, temperature, and IMU timing metadata. |

Run only one camera application at a time. [Stop the running application](getting-started/first-boot.md#7-stop-the-application) before starting another one. Leave `cam-service` running. Stop Recording in the browser does not stop acquisition.

## 2. Enable RTSP Streaming (non-ROS)

Only when a manual run is needed and the previous camera application has exited, run in the X5 SSH terminal. This command explicitly enables RTSP for the player checks below:

```bash
cd /root/demo
./sensor_demo --rtsp
```

`sensor_demo` enables all four cameras, H.264 browser preview, and IMU capture at `800Hz` by default. RTSP is off by default; use `--rtsp` to enable it. The default image is `1280x1088@30fps`. Available frame rates are `25/30/40/50/60fps`; available output sizes are `1280x1088`, `640x480`, `720x480`, and `1280x720`.

Recording is off by default. Use the matching V2 system and runtime package. See [Saving Data](usage/save-data-guide.md) for recording and [non-ROS Demo Usage](usage/non-ros-demo.md) for parameters and timestamps.

Four-channel RTSP URLs:

```text
CAM1 / cam0 -> rtsp://192.168.1.12:554/PRR
CAM2 / cam1 -> rtsp://192.168.1.12:555/PRR
CAM3 / cam2 -> rtsp://192.168.1.12:556/PRR
CAM4 / cam3 -> rtsp://192.168.1.12:557/PRR
```

CAM1/CAM2/CAM3/CAM4 map to software cam0/cam1/cam2/cam3 respectively. The factory address is `192.168.1.12/24`; use the actual device address if it has been changed.

On Windows you can use EasyPlayer to view the four RTSP streams.

```{figure} ../image/rtsp.png
:alt: EasyPlayer showing the RoboBaton 4P default four-channel RTSP streams

EasyPlayer basic playback example: default RTSP ports are `554`, `555`, `556`, `557`, path `/PRR`.
```

Check one stream from the host:

```bash
ffprobe -v error -rtsp_transport tcp \
  -select_streams v:0 \
  -show_entries stream=codec_name,width,height,avg_frame_rate \
  -of default=noprint_wrappers=1 \
  rtsp://192.168.1.12:554/PRR
```

Expect `codec_name=h264`, `width=1280`, `height=1088`, and a frame rate close to the target. With H.265 configuration, the codec is expected to be `hevc`.

To save four-channel images and IMU, continue reading {ref}`non-ROS Demo Usage: Saving Four-Channel Images and IMU <non-ros-save>`. The MP4 save example is `./sensor_demo --record-mp4-dir /data/robobaton/mp4_session`; the actual output directory is given by `SENSOR_MP4_RESULT path=`.

## 3. Subscribe to ROS2 Topics

Wait for any existing recording to finalize, then gracefully stop boot-started non-ROS in the X5 SSH terminal. Continue only after a successful stop and exit of the old acquisition process. Do not start ROS2 after a timeout or failure; keep `cam-service` running:

```bash
cd /root/demo && ./start_sensor_demo.sh stop
```

Then load the ROS2 environment and launch:

```bash
source /root/ros2_demo/install/robobaton_ros2_env.bash
ros2 launch robobaton_4p_ros2_demo robobaton_sensors.launch.py
```

The default FastDDS profile is SHM-only and same-host, without cross-computer UDP discovery or transport. Open another X5 terminal, load the same environment, then check:

```bash
source /root/ros2_demo/install/robobaton_ros2_env.bash
ros2 topic list --no-daemon --include-hidden-topics
ros2 topic hz /robobaton/cam0/image_raw
ros2 topic hz /robobaton/cam0/image_raw/compressed
ros2 topic echo /robobaton/cam0/camera_info --once
ros2 run robobaton_4p_ros2_demo robobaton_imu_rate_monitor
```

Each `ros2 topic hz` command runs continuously. Press `Ctrl+C` before entering the next command. Look for `image_raw`, `image_raw/compressed`, `camera_info`, and `exposure` for each camera, plus `/robobaton/imu/data`, `/robobaton/imu/temperature`, and `/robobaton/imu/timing`.

`exposure` is an estimate. `timing` contains host estimates of sample times and clock conversion details. These fields do not establish that exposure and IMU sampling occurred at the same instant. See [ROS2 Demo Usage](usage/ros2-demo.md) for subscription settings and QoS.

## 4. Stop the Program

Press `Ctrl+C` to stop a foreground program. For the background application started at boot, run `/root/demo/start_sensor_demo.sh stop` and wait for success. Do not force the process to exit. Check for remaining acquisition processes with:

```bash
pgrep -af 'sensor_demo|cam_demo|robobaton_sensors_node|ros2 launch|ros2 run' || true
```

Do not stop `cam-service` to switch demos. If a command produces no output, a topic has no data, or RTSP cannot be pulled, see [Troubleshooting](troubleshooting.md) first; for single-camera, IMU, UART, or YAML parameter details, enter [non-ROS Demo Usage](usage/non-ros-demo.md) or [ROS2 Demo Usage](usage/ros2-demo.md).

## Detailed Usage

```{toctree}
:maxdepth: 1

usage/non-ros-demo
usage/save-data-guide
usage/ros2-demo
usage/usb-gadget-switch
```
