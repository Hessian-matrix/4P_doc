# Preparing the Target

## Use the default workbench target

{download}`Download the original AprilGrid (PNG) <../../image/aprilgrid-6x6-tag36h11.png>`. Open the image by itself. Do not photograph the manual page or the workbench configuration screenshot.

```{figure} ../../image/aprilgrid-6x6-tag36h11.png
:alt: Six-by-six AprilGrid with ID 0 at the bottom left, ID 35 at the top right and a white margin on all sides
:width: 480px

Front view. IDs increase from left to right in each row, from 0–5 in the bottom row to 30–35 in the top row.
```

- **Try it on a monitor:** Show the static image full-screen on a flat display. Preserve the aspect ratio and all four white margins. Check the camera preview for glare, banding and moiré. If the pattern is unclear or you need precise measurements, use a rigid physical target with verified dimensions.
- **Print it:** Print without stretching or cropping the margins. Mount the print flat on a rigid, matte backing. At the default scale, the entire image including margins measures **836 × 836 mm**. You can print it smaller, but you must adjust the settings to match the measured size.

## Measure the target and enter the dimensions

```{figure} ../../image/calibration-measure.png
:alt: Measure W across the outside black edges. The detail shows tag side S and white gap G.

W excludes the margins. S includes the black border. G is the clear gap. Photograph the original above, not this diagram.
```

After displaying or printing the image, measure the active width `W` in millimeters with a ruler, from the **outer left edge of the leftmost black border** to the **outer right edge of the rightmost black border**. Exclude the white margins. Measure the active height the same way. If the two differ, correct the stretching first. Measure again after zooming or switching displays.

Under **配置 → 标定板** (Configuration → Target), keep `tag36h11`, a `2`-bit black border, `6 × 6` tags, the default ID layout and decoded corner 0 at `2 · 右下` (bottom right, mapping `2,3,0,1`). **Use the default dimensions only if the active area measures 660 × 660 mm.**

| Active width of this image | Tag side (m) | Gap between tags (m) |
|---|---|---|
| 660 mm (default) | `0.088` | `0.0264` |
| 300 mm (scaled example) | `0.040` | `0.012` |
| Other width `W` (mm) | `W ÷ 7500` | `W ÷ 25000` |

The gap is the white space between adjacent black borders. Enter the distance **in meters**, not the ratio `0.3`. Incorrect dimensions can distort the estimated camera spacing even when the reprojection error is small.

**Using your own AprilGrid?** Skip the table. Check the tag family, black border width, row and column counts, front-view IDs and corner orientation against your target. Measure the tag side and gap and convert both to meters.

Next: [Recording Calibration Data](calibration-capture.md)
