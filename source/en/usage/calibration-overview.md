# Calibration Overview

Choose the parameters your application needs after mounting the cameras. **The device does not load calibration results automatically.** Record a complete ROS1 `.bag` on the device page, then process it in the [4P Calibration Workbench](https://hessian-matrix.github.io/4P_Calibration/) in a desktop browser. MP4 and ROS2 recordings are not supported.

## Choose a calibration mode

- **Single-camera intrinsics:** To correct lens distortion or project a direction onto an image, select one image topic without the IMU. Each lens has its own focal lengths, principal point and distortion parameters.
- **Multi-camera extrinsics:** To express points from different cameras in a common frame, select at least two image topics without the IMU. Shared observations of the same target must connect the cameras. Poses are relative to the selected reference camera.
- **Joint camera–IMU calibration:** To combine images and inertial measurements, select at least two image topics and `/imu/data`. Keep the target fixed and move the cameras and IMU together to estimate their relative positions and orientations.

## Where to start

New to calibration? [Prepare the target](calibration-target.md) and [record data for your mounting layout](calibration-capture.md). With an existing bag, go straight to [workbench import](calibration-workbench.md). With `calibration.yaml`, [review the results and Python example](calibration-results.md). If something goes wrong, [check whether you need to record again](calibration-faq.md).

## When to recalibrate

Secure the assembly in its intended configuration. Moving an individual camera or the IMU requires recalibrating the affected extrinsics. Relocating the entire rigid assembly preserves internal poses, but its transform to the robot body must be determined separately. Recheck intrinsics after replacing or refocusing a lens. If resolution, crop, scale or rotation changes, transform the pixel coordinates correctly or recalibrate.

Next: [Preparing the Target](calibration-target.md)
