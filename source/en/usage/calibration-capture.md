# Recording Calibration Data

**Decide what to move, then choose your layout.** Numbers identify cameras. Green marks the cameras to watch. The motion and preview diagrams are illustrations, not recorded frames. Use the [actual AprilGrid](calibration-target.md), not the figures on this page.

## 1. Choose a route for your layout

```{figure} ../../image/calibration-mounts.png
:alt: Top views: A faces forward, B fans out, C faces four directions.

Arrows indicate viewing directions, not fields of view. Choose a motion for your layout.
```

- {ref}`A · Forward-facing <capture-forward>`: Translate the rig and check both outer cameras.
- {ref}`B · Fan <capture-fan>`: Sweep through neighboring pairs, then reverse.
- {ref}`C · Surround <capture-surround>`: Alternate a direct view in one camera with a shared view in two.
- {ref}`Mounted on a robot <capture-fixed>`: Check whether the assembly can move safely before choosing a method.

Secure the final mount and cables, leaving slack for movement. Use the intended resolution, crop and rotation. Keep lenses clear and the board flat and evenly lit. Open the [four previews](../getting-started/first-boot.md) and note the direction of CAM1–CAM4. Numbering need not follow physical order. For irregular mounts, follow the actual neighbors.

## 2. Decide what moves and find shared views

- **Cameras only:** Move the whole rig in front of a fixed board, or move one rigid board in front of a stationary rig. Deselect the IMU when solving.
- **Joint camera–IMU calibration:** Fix the board. Move all cameras and the IMU as one rigid unit. Never adjust individual lenses or shake the IMU separately.

Skip this step for one camera. Find a position where two previews show **the same board at the same time**. They need not show identical tags or the entire board, but several complete tags should be clear in each. Vary the angle to find more than one such pose.

```{figure} ../../image/calibration-overlap.png
:alt: Cameras 1 and 2 see the board together. The lower chain lacks a link between 2 and 3.

A solid line indicates shared observations. The lower example needs views that connect the groups.
```

For example, 1+2, 2+3 and 3+4 connect all four cameras. They need not see the full board simultaneously. If you have only 1+2 and 3+4, find a view linking the groups first. Use previews to rehearse and confirm valid observations in the recording.

## 3. Start a ROS1 bag

1. Follow [First Power-On](../getting-started/first-boot.md) to connect to the device. Open the preview page on a trusted network. Check that all four views and IMU readings keep updating.
2. Under **Recording and Saving**, select **ROS bag** and choose eMMC or a mounted TF card with enough free space. **Do not select MP4.** The workbench needs images, exposure data, and IMU readings in the same bag.
3. Click **Start Recording**. Wait for the recording state and check that elapsed time and bytes written increase before starting the motions.

Keep all motions and camera pairs for one joint solve in **one complete ROS1 bag**. Do not split it by zone. The three timings are practice examples for joint calibration, not pass criteria. Rehearse first and allow for space to move, storage and computer memory.

(calibration-capture-technique)=
## 4. Basic motions: coverage and orientation

### Frame coverage and distance

Face the board and hold the mount with both hands. In the preview, guide the pattern from the center to a corner, around all four edges and back to the center. Repeat at a tilt instead of staying face-on. Check for clear corners near the edges of each image, not necessarily at the same instant.

```{figure} ../../image/calibration-coverage.png
:alt: Nine successive target positions on the left, three framing distances on the right.

Left: successive positions of one board. Right: near to far, roughly 80%, 60% and 40% of image height. These are examples.
```

Move closer and back two or three times. Stay in focus at the nearest point and keep the black and white cells distinct at the farthest. Move closer if tags are too small. Improve the lighting and slow down if edges smear. For cameras alone, vary the viewing angle too. You can omit the IMU motions below.

### Joint calibration: rotate and translate the rig

Fix the board and clear obstacles and cables. Practice each motion separately. Turn left and right, nod up and down, then tilt toward each shoulder. Repeat each in both directions. Start small and reverse smoothly without jolts.

```{figure} ../../image/calibration-rotation.png
:alt: A: yaw seen from above. B: pitch from the side. C: roll from the front.

A · Yaw, B · Pitch, C · Roll. Dashed lines indicate the starting pose.
```

Translate left/right, up/down and forward/back. Speed up and slow down before reversing. Finish with horizontal and vertical figure eights while gently varying orientation and distance. If the target often disappears, reduce the range or step back. Constant speed or level turns alone usually leave some directions poorly constrained.

```{figure} ../../image/calibration-motion.png
:alt: Move along three directions, then combine horizontal and vertical figure eights.

A · Translate in three directions. B and C · Trace horizontal and vertical eights. Exact paths are not required.
```

(capture-forward)=
## 5. A · Forward-facing: sweep across all four views

Fix the board in front of the row of cameras. Step back until both outer cameras can see several clear tags. Hold the mount with both hands. Translate first, then change orientation. **Watch the two outer views, not just the middle ones.**

```{figure} ../../image/calibration-forward-path.png
:alt: Top view of the forward-facing rig moving sideways and toward and away from a fixed board.

The board stays at the top. Orange arrows show translation. Gray outlines show the same rig at different positions.
```

1. **Sweep horizontally, then vertically.** Keep the heading steady and move the pattern from one edge through the center to the opposite edge. Raise and lower the rig and visit all four corners. Reverse smoothly.
2. **Change distance and tilt.** Check for sharp edges up close and readable tags farther away. At medium range, repeat at an angle. Brief partial views are fine.
3. **For joint calibration**, add yaw, pitch and roll, then translate at varying speeds and trace figure eights. Reduce the turn angle if the outer cameras keep losing the board.

```{figure} ../../image/calibration-forward-preview.png
:alt: Two sets of four previews, first near the center and then closer to the edges.

① Start with clear views in all four cameras. ② Sweep toward the edges, then reverse. The arrow shows image motion, not rig motion.
```

**Practice sequence · about 90 seconds**

- **0–5 s:** Hold still and confirm recording is active.
- **5–30 s:** Cover the frame for about 15 seconds and vary distance for 10.
- **30–60 s:** Spend about 10 seconds each on yaw, pitch and roll.
- **60–85 s:** Translate along three directions at varying speeds for 15 seconds, then combine motions for 10.
- **85–90 s:** Stop smoothly and hold still.

**Common miss:** Keeping the whole target in all views leaves corners clustered in the center. Check each image. Revisit any missed edge at another tilt. Continue to {ref}`saving and checks <capture-check>`.

(capture-fan)=
## 6. B · Fan: sweep three zones and return

Fix the board and leave room to move on both sides. Use the previews to find a heading for each neighboring pair. **Turn to change zones. Translate and tilt to vary the views within each zone.**

```{figure} ../../image/calibration-fan-path.png
:alt: Top view of the rig turning to bring cameras 1 and 2, 2 and 3, then 3 and 4 toward the same board.

Read left to right. Green marks the pair to watch. Orange arrows show the order, not a sideways path.
```

1. **Left pair, 1+2:** Aim the left pair at the board. Cover the center and outer edge of CAM1, then return to a pose where both views are clear. Move up, down, closer and farther. Add pitch and roll.
2. **Middle pair, 2+3:** Turn back slowly, keeping the board in CAM2 as CAM3 picks it up. Once both views are clear, move diagonally a little. Do not rush through the middle.
3. **Right pair, 3+4:** Keep CAM3 in view through the transition. Capture shared views first, then cover the center and outer edge of CAM4. Change height or distance and reverse through **3+4 → 2+3 → 1+2**.

```{figure} ../../image/calibration-fan-preview.png
:alt: Four preview columns at three successive times, highlighting pairs 1 and 2, 2 and 3, then 3 and 4.

Read the rows from top to bottom. Look for several clear tags in both green frames. Gray views are not the focus of that step. Keep all cameras recording.
```

**Practice sequence · about 120–150 seconds**

- **First 5 s:** Hold still with a clear view in the left pair.
- **Outbound, 75–90 s:** Spend about 25–30 seconds in each zone changing distance and tilt. For joint calibration, mix in small rotations about all three axes and changes in translation speed.
- **Return, 35–50 s:** Sweep back, revisiting both ends and the transitions. Add small figure eights where visibility permits.
- **Last 5 s:** Come to a smooth stop and hold still.

**Common miss:** The center cameras see the target throughout, but it only flashes past the outer ones. Turn until an outer camera faces the board, then turn back slightly to find the shared view. Keep one recording running. Continue to {ref}`saving and checks <capture-check>`.

(capture-surround)=
## 7. C · Surround: alternate direct and shared views

Fix one board to a wall. Leave room for the rig and cables to turn. Face one camera toward the board, then turn the assembly until two neighbors see it clearly. **Capture the shared view on the way to each new camera.** Follow the previews rather than a fixed angle. A full turn in one direction is unnecessary.

```{figure} ../../image/calibration-surround-path.png
:alt: Top views: 1, 1+2, 2 and 2+3, followed by 3, 3+4, 4 and 4+1.

Read each row left to right, top row first. A single number marks the camera to watch. A plus sign marks a pair. The same board stays fixed throughout.
```

1. **Direct view:** Face CAM1 toward the board. Shift sideways, raise and lower the rig, approach and retreat. Cover the center, corners and edges. Watch one view but keep all four recording.
2. **Shared view:** Turn slowly until CAM2 sees several clear tags while CAM1 still sees the board. Move back and forth a little here, changing height, tilt and distance. If overlap is narrow, reduce the motion to keep complete tags in both views.
3. **Continue alternating:** Face CAM2 toward the board, then find 2+3 and repeat. Add 4+1 to close the loop if possible. This last pair is optional if all cameras are already connected. Change distance and reverse. Retrace the path before cables tighten; do not wind them around the rig.

```{figure} ../../image/calibration-surround-preview.png
:alt: Three rows show CAM1 facing the target, CAM1 and CAM2 sharing the target, then CAM2 facing it.

① Check CAM1 coverage. ② Look for several sharp tags near the edges of both images. ③ Focus on CAM2. Without the middle step, this pair has no direct shared view.
```

**Practice sequence · about 180–240 seconds**

- **First 5 s:** Hold still with a clear view in the first camera.
- **Alternate direct and shared views for 120–160 s:** Allow 15–20 seconds per position in the eight-step example, including transitions. For joint calibration, mix in pitch, roll and speed changes in different directions. Do not just spin horizontally.
- **Return for 50–70 s:** Revisit the hardest transitions first, adding small figure eights or diagonal passes.
- **Last 5 s:** Come to a smooth stop, then {ref}`save and check the bag <capture-check>`.

**No shared view?** Change distance or height, or try a larger board and measure it again. If groups still cannot connect, you can estimate intrinsics separately, but this method cannot recover all four relative poses. Do not place duplicate boards on different walls and solve as if they were one target.

(capture-fixed)=
## 8. What if the rig is mounted on a robot?

**Stationary robot, cameras only:** Carry one flat rigid board with the printed face toward the lenses. Do not move a monitor. For a forward-facing row, move the board sideways, up and down, closer and farther, and tilt it. For a fan, walk an arc in front of the robot, changing tilt at each pair. For surround cameras, walk around the perimeter. At every corner confirm a shared view before continuing to the next side. Avoid blocking the board.

**Joint calibration:** Keep the board still. Move the robot or the complete rigid sensor assembly only if safe, following the corresponding route without changing the camera-to-IMU mounting geometry. Driving and steering on level ground usually lack pitch and roll. Do not tip a robot to create motion. If the motions are unsafe, calibrate the cameras only. That result does not give the camera-to-IMU transform.

(capture-check)=
## 9. Save and check the recording

Click **Stop Recording** and wait for saving to finish. Expand the recording details. Check that the final outcome is `published_complete` and both **Data complete** and **Cleanup complete** show Yes. Use the displayed device path to copy the entire `.bag` to your computer via SCP or a file transfer tool. Do not use a `.partial.bag` or a file still being written.

For screenshots, storage paths, and copy commands, see {ref}`Record and Save from Web <web-recording-workflow>`.

Before leaving the scene, check three things in the [workbench](calibration-workbench.md):

- **Inspection:** The expected image and exposure topics are present. For joint runs, `/imu/data` spans the same motion.
- **Compute Monitor:** Samples are sharp for each camera, with corners away from the center as well. For a consistently empty view, check obstructions and target size.
- **Shared views and motion:** Check the outer views for a forward-facing rig, all three transitions for a fan and the shared views between neighbors for surround cameras. Confirm all groups connect. Joint recordings should include rotations and changing translation speeds in all three directions. For missing motions, see [when to record again](calibration-faq.md).

Next: [Using the Calibration Workbench](calibration-workbench.md)
