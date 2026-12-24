# Changelog

## V2.0.0 · Initial Release

RoboBaton 4P V2 comes with the capture application installed. No compilation or flashing is required. Follow [First boot](getting-started/first-boot.md) to connect via the device hotspot, Ethernet or USB networking. On a trusted network, open the device page to see all four feeds and six-axis IMU data.

### Preview and recording

- **Chinese and English web interface:** view all four feeds in landscape mode on a phone. Defaults are 1280 × 1088 at 30 fps per camera and 800 Hz for the IMU. If Wi-Fi playback stutters, use Ethernet or USB networking.
- **Start recording manually** to eMMC or a [TF card](getting-started/tf-card.md). The system mounts the card automatically after checking it. After stopping, wait for saving to finish, select safe eject and wait for confirmation before removing the card.
- **Choose one format per recording:** ROS1 bag for offline calibration, or MP4 for playback. MP4 sessions include one H.264 video per camera, with separate IMU data and timestamps. See [Saving data](usage/save-data-guide.md) to check and extract a recording.

### Development and calibration

- The [non-ROS demo](usage/non-ros-demo.md) supports H.264/H.265 RTSP streaming, disabled by default. The [ROS2 Humble demo](usage/ros2-demo.md) publishes images, CameraInfo, exposure estimates, IMU, temperature and timing data on the device, without RTSP. Stop recording and exit the current capture application before switching.
- The [4P Calibration Workbench](usage/calibration-workbench.md) reads ROS1 `.bag` files in a desktop browser, not ROS2 recordings. Load the downloaded `calibration.yaml` in your application. The device does not apply it automatically.
- The system supports NTP, PPS and PTP clock synchronization. Camera and IMU timestamps and FSYNC diagnostics do not establish actual exposure or physical sampling times. See [Data formats](development/data-contracts.md) and [Limitations](release-and-support.md).
