# Product Introduction

```{figure} ../_static/main_en.jpg
:alt: RoboBaton 4P four-camera system, coaxial cables, and X5 main board, with English labels
:width: 100%
:align: center

RoboBaton 4P V2 four-camera system and X5 main board.
```

RoboBaton 4P V2 is a four-camera product for the X5 platform. Use its browser interface to preview four cameras, view IMU data, and record, or integrate it into your application through non-ROS RTSP/IMU/UART examples or ROS2 image and IMU topics.
This page covers product contents, specifications, and installation. See [Product Version and Compatibility](product-and-compatibility.md) for system and software compatibility requirements.

## Browser Workspace

```{figure} ../_static/4P_overview_en.png
:alt: RoboBaton 4P English browser workspace with four cameras, attitude, six-axis telemetry, and recording controls
:width: 100%
:align: center

English browser workspace: four cameras, attitude, six-axis telemetry, and recording controls share one homepage. Images, values, and recording state are interface examples; use the current device state.
```

The supplied system starts `sensor_demo` automatically at boot to acquire camera and IMU data and provide browser preview and recording controls. It does not start recording automatically. See {ref}`First Power-On <first-boot-web>` and [non-ROS Demo Usage](../usage/non-ros-demo.md) for operation. Use the top-right `CH` / `EN` toggle to switch language. Attitude is a browser six-axis fusion preview, not an absolute-heading or hardware-synchronization measurement.

**Phone and tablet preview**: connect the mobile device to the same LAN with network access to the board, then open the device page in its browser to preview four cameras, attitude, and six-axis data. No dedicated app is required. Narrow screens stack the panels vertically; see {ref}`First Power-On <first-boot-web>` for connection steps and browser limits.

The supplied Ethernet cable is for testing and temporary connections, not reliable Gigabit transmission. See [Gigabit Ethernet](hardware-and-safety.md#gigabit-ethernet) for cable limitations and wiring.

## Product composition

````{container} product-composition
| Item | Quantity | Description |
| --- | --- | --- |
| RoboBaton 4P V2 main board | 1 | Main control and interface board |
| Camera module | 4 | Four camera inputs |
| Coaxial cable | 4 | Cables connecting the cameras to the main board |
| Accessory cables | 6 | GH1.25 8P to RJ45 cable, GH1.25 4P, GH1.25, SH1.0 2P, SH1.0 3P, and XT30 power cable with XT30 female connector |
| Power supply | 1 | DC 12 V / 1.5 A adapter |
````

## Main parameters

````{container} product-parameters
| Item | Specification and notes |
| --- | --- |
| Platform | D-Robotics X5, 8-core ARM Cortex-A55 @ 1.5 GHz |
| Memory | 4 GB (1 GB fixed for system and hardware) |
| Storage | 32 GB |
| Power input | 9~27V DC |
| Cameras | 4 RGB cameras: CAM1, CAM2, CAM3, CAM4 |
| Standard image output | NV12; native `1280x1088`, with full-frame scaling to `640x480` / `720x480` / `1280x720`; rotation `90/270` swaps external width/height |
| Camera frame rate | Default `30fps`; supports `25fps`, `30fps`, `40fps`, `50fps`, and `60fps` |
| FOV | Camera A / B: horizontal 126.6° / 96.8°, vertical 148.4° / 115.6°, diagonal 193.8° / 157.2° |
| IMU | TDK ICM-42670-P; native `25/50/100/200/400/800/1600Hz`, default `800Hz`; unsupported rates are explicitly rejected |
| USB | USB-C 3.0 |
| Ethernet | Gigabit Ethernet, GH1.25 8P connector |
| CAN | SH1.0 2P connector |
| TF card slot | Supports up to 512 GB |
| Other interfaces | User UART × 2, PPS input × 1, DEBUG UART × 1 |
| Dimensions | 55 × 40 × 23 mm |
| Main-unit weight | 65 g |
| non-ROS | Four H.264 browser previews by default, RTSP off; explicitly enabled RTSP uses ports `554..557`, path `/PRR`, with optional H.265; IMU / UART / CAN examples, mutually exclusive bag / MP4 saving, exposure and IMU timing metadata |
| ROS2 | raw / compressed images, CameraInfo, exposure observations, IMU, temperature, and IMU timing metadata; compressed output is JPEG; the node does not provide RTSP or publish TF or calibration parameters |
````

`CAM1`–`CAM4` map to software `cam0`–`cam3` in order; camera A / B FOV specifications are listed above. See [Hardware Connection and Safety](hardware-and-safety.md#camera-interface).

Cameras support only full four-camera operation or single-sensor diagnostics, not 2/3 cameras; rotation `180` requires `30fps`.

## Dimensions and mounting holes

The following drawings show dimensions and mounting-hole positions for the V2 main board and camera board. All dimensions are in millimeters. Use the annotations in the drawing for the corresponding board when locating mounting holes.

````{container} dimension-drawings
```{figure} ../../image/board_size.png
:alt: RoboBaton 4P V2 main-board dimensions and four mounting holes in millimeters
:width: 320px
:align: center

V2 main-board dimensions and mounting holes (mm).
```

```{figure} ../../image/cam_size.png
:alt: RoboBaton 4P camera-board dimensions and mounting holes in millimeters
:width: 320px
:align: center

Camera-board dimensions and mounting holes (mm).
```
````

## Complete unit 3D model downloads

````{container} model-downloads
```{figure} ../../image/machine-a-front.png
:alt: Front view of the Variant A complete unit
:width: 320px
:align: center

[Download Variant A complete unit 3D model (STEP)](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/machine_module_A.step)
```

```{figure} ../../image/machine-b-front.png
:alt: Front view of the Variant B complete unit
:width: 320px
:align: center

[Download Variant B complete unit 3D model (STEP)](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/machine_module_B.step)
```
````

## Camera 3D model downloads

````{container} model-downloads
```{figure} ../../image/camera-a-front.png
:alt: Front view of the Variant A camera, looking straight at the lens
:width: 320px
:align: center

[Download Variant A camera 3D model (STEP)](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/module_A.STEP)
```

```{figure} ../../image/camera-b-front.png
:alt: Front view of the Variant B camera, looking straight at the lens
:width: 320px
:align: center

[Download Variant B camera 3D model (STEP)](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/module_B.STEP)
```
````

## Installation

1. Read [Hardware Connection and Safety](hardware-and-safety.md) to confirm power, DEBUG_UART, UART1/UART7, and thermal requirements.
2. Install the main board and camera modules with power off.
3. Connect the camera coaxial cables and network cable with power off; camera FPC/coaxial cables do not support hot-plug. Before wiring UART, power off the board and disconnect the USB-UART adapter from the computer. Connect only TX/RX/GND, not VCC; check logic levels and prevent back-feeding.
4. After checking fixation, cables, thermal, and power, power on the device.
5. Proceed to [First Power-On](first-boot.md) and [Quick Start](../quick-start.md).
