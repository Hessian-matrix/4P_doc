# Changelog

## V2.0.1 · Documentation Revision

- Removed internal implementation details while retaining usage steps, compatibility requirements, and public interfaces.
- Kept API table headers containing code identifiers on one line, with horizontal scrolling within tables on narrow screens.

## V2.0.0 · Initial Release

The first public release of RoboBaton 4P V2 provides:

- Four-camera and six-axis IMU capture, with timestamps and FSYNC event information.
- A Chinese/English Web dashboard for live four-camera preview, IMU visualization, and recording control.
- A non-ROS demo with RTSP streaming and joint recording of all four cameras and the IMU in bag or MP4 format.
- A ROS2 demo publishing images, CameraInfo, IMU, temperature, and timing topics.
- NTP/PPS/PTP time synchronization and configuration tools for USB networking and other interfaces.
