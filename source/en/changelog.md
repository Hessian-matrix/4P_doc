# Changelog

## Unreleased

- WebRTC preview offers only the board IP that accepted the page request. If the UDP send buffer is temporarily unavailable, only the unsubmitted packet is retried, within the original frame deadline.
- UDP preview leaves through the interface that owns the session's board address, so the default route does not send Wi-Fi preview through another interface.

## V2.0.0 · Initial Release

The first public release of RoboBaton 4P V2 provides:

- Four-camera and six-axis IMU capture, with timestamps and FSYNC event information.
- A Chinese/English Web dashboard for live four-camera preview, IMU visualization, and recording control.
- A non-ROS demo with RTSP streaming and joint recording of all four cameras and the IMU in bag or MP4 format.
- A ROS2 demo publishing images, CameraInfo, IMU, temperature, and timing topics.
- NTP/PPS/PTP time synchronization and configuration tools for USB networking and other interfaces.
