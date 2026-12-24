# Calibration FAQ

Keep the original `.bag` and configuration. Fix settings and rerun first. Record again when the file lacks the observations you need.

## The engine or file will not load

- **Engine unavailable:** Open the [workbench](calibration-workbench.md) in a desktop browser with internet access. Load the components before selecting a file. No new recording is needed.
- **Import fails:** Choose a completed ROS1 `.bag`, not MP4, a ROS2 directory or a `.partial.bag`. Compare file sizes and copy the original again before recording a replacement.

## Missing topics or exposure data

- **Missing images or IMU:** Select the complete original `.bag`. Importing a configuration restores only settings, not the recording.
- **Missing exposure data:** Check the topic indices. Each `camera_timestamp_ns` must match the corresponding image's `header.stamp`, not the write time. `exposure.status=1` indicates an ISP estimate and `exposure.duration_ns` must be positive. For status `0`, zero duration, or unmatched frames, inspect the bag and record again if needed. See [Timing and exposure fields](../development/data-contracts.md).

## No target or corners on only some cameras

- **No target detected:** Check focus, tag family, black border, IDs, and orientation. Do not combine IDs from different boards into a single planar target.
- **`camera observation graph is disconnected`:** Some cameras lack shared observations. Record additional overlapping views that connect the camera groups. Two separate pairwise solutions are not a joint four-camera solution.

Check the [target settings](calibration-target.md) and selected cameras first. For blur or missing overlap between groups, [record a complete new bag](calibration-capture.md) including the connecting views. If no shared views are possible, you can estimate individual intrinsics but not the full set of relative poses this way.

## Out of memory or no convergence

- **Low memory or no convergence:** For low memory, reduce CPU worker threads or select **兼容模式 · CPU** (Compatibility Mode) under **配置 → 计算** (Configuration → Compute). If the solver does not converge, check target coverage, timestamps, and motion before changing any tolerances.

Level turns or straight motion at constant speed may leave some axes poorly constrained. If safe, keep the target still and record again with pitch, roll and changes of speed in several directions.

## Small errors but wrong distances or orientations

Remeasure active width. Check units, crop, camera IDs and [transform direction](calibration-results.md). Correct settings and rerun if needed. If the mount shifted during capture, secure it and record again. Moving an individual camera or the IMU after calibration also requires recalibrating the affected extrinsics.

Back to: [Calibration Overview](calibration-overview.md)
