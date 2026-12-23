# Building the Public Demo Source

This page explains how to cross-compile the example code in the public demo repositories on the host. Each public repository can be cloned and built independently, without other product source repositories. The X5 device only runs the compiled programs; native compilation on the device is not recommended.

Scope:

- [`RoboBaton_4p_demo`](https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main): non-ROS four-camera RTSP, IMU, UART, and SocketCAN CAN examples.
- [`RoboBaton_4P_ROS2_demo`](https://github.com/Hessian-matrix/RoboBaton_4P_ROS2_demo/tree/V2_main): ROS2 four-camera NV12/raw+compressed images, CameraInfo, exposure observations, IMU, temperature, and IMU timing metadata topic examples.

**Choose what to build first.** Select `V2_main` explicitly in both repositories rather than downloading the default branch. To use the preinstalled applications without compiling anything, see [Quick Start](../quick-start.md).

| Goal | Steps in order | Deployable directory |
|---|---|---|
| Browser preview, recording, RTSP and other non-ROS examples | Common steps in section 2 → prepare Web dependencies in section 3 → package in section 4. No ROS installation required. | `RoboBaton_4p_demo/demo/` |
| ROS2 nodes and image plugin | Section 2 including ROS2 host tools → section 5. No Rust or Zig required. | `RoboBaton_4P_ROS2_demo/1.ros2_build/install/` |

The initial dependency installation, toolchain download and repository clones require Internet access. After the dependency checks, you can build offline on the same host under the same user account. If a command fails, stop and see section 6.

## 1. Build Boundary

The public demo repositories build the user-side example programs:

```text
RoboBaton_4p_demo
├── cam_demo
├── mosaic_rtsp_demo
├── sensor_demo
├── imu_reader_demo
├── serial_port_demo
└── can_demo

RoboBaton_4P_ROS2_demo
├── robobaton_sensors_node
├── robobaton_imu_rate_monitor
└── robobaton_nv12_compressed_image_transport (shared plugin)
```

The public demo repositories already carry the public headers and matching precompiled runtime libraries required for building:

- non-ROS: `include/`, `lib/libicm42670.so*`, `lib/libsc132.so*`, `lib/libprrtsp.so*`; also requires matching X5 SDK media headers such as `hbn_api.h`, `libhbmem.so`, and `libmultimedia.so` from the cross-compilation package.
- ROS2: `include/robobaton_4p_ros2_demo/`, `lib/libicm42670.so*`, `lib/libsc132.so*`; building also requires the target-side ROS2, `hb_media_codec.h`, `libmultimedia.so.1`, `libhbmem.so.1`, and `libalog.so.1` provided by the X5 cross-compilation package.

Use the precompiled ICM42670, SC132, and PRRTSP runtime libraries supplied in the repository. Without the X5 cross-compilation toolchain, you cannot recompile the example source and can only use the repository's `demo/` or a pre-generated install package for deployment.

The system USB camera program `x5-uvc-mosaic` is not a root CMake target listed above. Its source, standalone build, and offline installer are under [`scripts/env_setup/x5_usb/`](https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main/scripts/env_setup/x5_usb) in public `RoboBaton_4p_demo`. This build does not need the Web service's Rust toolchain, but requires the matching X5 SDK and SC132 ABI3 library. Editing other non-ROS mosaic or JPEG examples does not update the system USB camera. See {ref}`USB Development Entry Points <usb-uvc-development>` for source entry points, standalone commands, offline `--package` installation, and safe updates on an existing board.

Each library family has one regular `libNAME.so.M.m.p` file and two exact same-directory relative links: `libNAME.so.M -> libNAME.so.M.m.p`, `libNAME.so -> libNAME.so.M`. Non-ROS uses ICM42670, SC132, and PRRTSP; ROS2 uses only the first two. Synchronization, packaging, and install preserve links; verifiers reject flattened aliases and wrong, absolute, or broken links. Copy complete trees with `tar`, `cp -a`, or `rsync -a`, without dereferencing links.

Non-ROS `runtime-provenance.json` uses v3 to verify package files and symlinks. Regenerate packages with older provenance using the current script; software versions and SONAME/ABI do not change as a result. SHA-256 manifests alone do not replace symlink checks: also run the package verifier below.

The matched set is ICM42670 `libicm42670.so.6.0.0` (SONAME `.so.6`, `ICM42670_X5_6.0`), SC132 `libsc132.so.3.0.0` (`.so.3`, `LIBSC132_3.0`), and PRRTSP `libprrtsp.so.2.0.1` (`.so.2`, `LIBPRRTSP_2.0`). After updating headers and libraries, rebuild and relink all applications that use them. Remove old majors rather than linking across them. The only supported timestamp settings are camera `official` and IMU `host`; see [Data Contracts](data-contracts.md). The device must run the official system release matched to the application. Building, packaging, or verifying public demos does not update the system; follow [System Flashing](../ops/system-flashing.md) for system updates. Software `2.0.0`, RoboBaton 4P V2 hardware, documentation, and SO ABI have independent versions.

The current matching Buildroot image supplies `/usr/bin/python3`, C++/SDK runtime libraries, and `/opt/ros/humble`. Application packages supply their programs, configuration, matched runtime libraries, and tools. The ROS2 install also carries selected transitive dependencies and NumPy's BLAS/LAPACK/Fortran libraries; it does not replace the system interpreter or a system update. See [Current Image Contents](../ops/system-flashing.md) for the division of system and application dependencies.

## 2. Prepare the Cross-Compilation Environment

### Host setup for both repositories

Start a fresh Bash shell on **Ubuntu 22.04 x86_64**. The target is **X5 AArch64**. Use a regular account and reserve `sudo` for system packages. Do not load another cross-compilation environment first. The bundle includes Arm GNU 11.3.Rel1; no system cross compiler is required.

```bash
. /etc/os-release
printf '%s %s\n' "$PRETTY_NAME" "$(uname -m)"
sudo apt-get update
sudo apt-get install -y build-essential cmake git python3 file binutils \
  pkg-config curl ca-certificates xz-utils
mkdir -p "$HOME/4p-v2"
cd "$HOME/4p-v2"
df -h .
```

The examples place the toolchain and both repositories side by side under `$HOME/4p-v2`. Use a case-sensitive Linux filesystem that supports symbolic links and executable permissions. On WSL, use your Linux home directory. Allow about 1.92 GiB for the archive, 6.4 GiB for the extracted toolchain and additional space for dependencies and build outputs.

### ROS2 only: install host tools

Follow the [official ROS Humble Ubuntu instructions](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html) to check the UTF-8 locale, enable Universe and install `ros2-apt-source`. Use the Ubuntu 22.04 (`jammy`) repositories. Refresh the package index and check that neither candidate is `(none)`:

```bash
sudo apt-get update
apt-cache policy ros-humble-ros-base python3-colcon-common-extensions
```

Install and check the host tools. The Python import command should exit without errors.

```bash
sudo apt-get install -y ros-humble-ros-base python3-colcon-common-extensions
source /opt/ros/humble/setup.bash
/usr/bin/python3 -c 'import ament_package, catkin_pkg, em, colcon_core'
```

Host ROS supplies Python/ament/colcon build tools; the cross bundle supplies AArch64 ROS headers, libraries, and exports. Do not source the bundled target ROS setup on the host or link host `/opt/ros/humble/lib` into X5 programs. Use system Python; leave any active virtual environment first.

### Obtain and Verify the X5 Cross-Compilation Package

Download [x5_4cam_cross_toolchain_20261009.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/x5_4cam_cross_toolchain_20261009.tar.gz): `2,058,709,673 bytes` (about `1.92 GiB`), SHA-256 `f708547c8936dddc0ce32e0d4a6dfbb605ff7bfc9d711b036ffd0ed982e6b035`. The bundle contains target ROS Humble (including image_transport/pluginlib), cross-environment scripts, sysroot linker entries, and relocatable CMake exports. Use it to build the two public demo repositories on this page.

Use the working directory created above. If the transfer stops, rerun the download command in the same directory to resume the same file. Never resume from a renamed copy of another version.

```bash
cd "$HOME/4p-v2"
curl -fL --retry 3 -C - -O \
  "https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/x5_4cam_cross_toolchain_20261009.tar.gz"
```

Run the following commands after the transfer completes. Do not load the environment if the size, SHA-256, or archive check fails. Extract into a new directory.

```bash
(
set -e
test "$(stat -c %s x5_4cam_cross_toolchain_20261009.tar.gz)" -eq 2058709673
printf '%s  %s\n' \
  f708547c8936dddc0ce32e0d4a6dfbb605ff7bfc9d711b036ffd0ed982e6b035 \
  x5_4cam_cross_toolchain_20261009.tar.gz | sha256sum -c -
mkdir cross_compile_toolchain
tar -xzf x5_4cam_cross_toolchain_20261009.tar.gz -C cross_compile_toolchain
echo 'Toolchain OK'
)
```

Once you see `Toolchain OK`, check the toolchain in the current terminal. The parentheses limit the cross-compilation variables to this check so that host tools do not pick up the target compiler. Sections 3 and 5 load the environment again before building.

```bash
export X5_TOOLCHAIN_ROOT="$HOME/4p-v2/cross_compile_toolchain/x5_4cam_cross_toolchain_20261009"
(
set -e
source "$X5_TOOLCHAIN_ROOT/setup_4cam_cross_env.sh"
test -f "$TOOLCHAIN_FILE"
test -f "$TARGET_ROS_PREFIX/share/image_transport/cmake/image_transportConfig.cmake"
file -L "$TARGET_ROS_PREFIX/lib/librclcpp.so"
"$CC" -dumpmachine
"$CC" --version
)
```

`file` should report `ARM aarch64`. The environment script sets `X5_CROSS_ROOT` to the bundled `cross_compile/new`; both named CMake toolchains use the same compiler and search rules. Source the environment again and use a new build directory after moving the bundle.

## 3. Build the non-ROS Demo

### Online setup: clone the repository and install Web tools

Use a Bash shell without the X5 cross environment. For an existing checkout, skip `git clone` and confirm that `git branch --show-current` prints `V2_main`. Keep the `.git` directory; packaging reads the source commit.

```bash
cd "$HOME/4p-v2"
git clone --branch V2_main https://github.com/Hessian-matrix/RoboBaton_4p_demo.git
cd RoboBaton_4p_demo
git branch --show-current
sudo apt-get install -y python3-pip libssl-dev
```

If Rust is not installed, follow the [official Rust installation instructions](https://www.rust-lang.org/tools/install) to install `rustup`. These commands assume the default installation path. Do not run `rustup`, Cargo or pip with `sudo`. Skip the pip command if you already have standalone Zig `0.16.0`.

```bash
source "$HOME/.cargo/env"
rustup toolchain install 1.95.0 --profile minimal
rustup target add --toolchain 1.95.0 aarch64-unknown-linux-musl
rustup run 1.95.0 cargo install cargo-zigbuild --version '=0.23.0' --locked
python3 -m pip install --user 'ziglang==0.16.0'
```

### Check versions and fetch dependencies

Run the following in each new terminal. Adjust `X5_TOOLCHAIN_ROOT` if you extracted the bundle elsewhere. Expect Rust `1.95.0 (59807616e 2026-04-14)`, target `aarch64-unknown-linux-musl`, `cargo-zigbuild v0.23.0` and Zig `0.16.0`. The build script uses `zig` on `PATH` first and falls back to the Python module only when no executable is found.

```bash
cd "$HOME/4p-v2/RoboBaton_4p_demo"
export X5_TOOLCHAIN_ROOT="$HOME/4p-v2/cross_compile_toolchain/x5_4cam_cross_toolchain_20261009"
source "$HOME/.cargo/env"
export CARGO="$(rustup which --toolchain 1.95.0 cargo)"
export PATH="$(dirname "$CARGO"):$PATH"
rustc --version
rustup target list --installed --toolchain 1.95.0
cargo install --list
if command -v zig >/dev/null; then zig version; else python3 -m ziglang version; fi
```

Before the first build or after `Cargo.lock` changes, run the first command online. The second uses only the local cache. Disconnect only after it succeeds. Do not delete the lockfile or run `cargo update` instead.

```bash
"$CARGO" fetch --locked --manifest-path web/server/Cargo.toml
"$CARGO" fetch --locked --offline --manifest-path web/server/Cargo.toml
```

### Build or go straight to packaging

```bash
source "$X5_TOOLCHAIN_ROOT/setup_4cam_cross_env.sh"
"$CC" -dumpmachine
```

Confirm that the output is `aarch64-none-linux-gnu`. **For a deployable directory, skip directly to section 4**; the packaging script rebuilds the programs. To check the build alone, run:

```bash
cmake -S . -B build_x5 \
  -DCMAKE_TOOLCHAIN_FILE="$TOOLCHAIN_FILE" \
  -DSENSOR_WEB_CARGO_EXECUTABLE="$CARGO"
cmake --build build_x5 -j4
```

The `sensor_demo` target also builds the Web service, `sensor_web`. The runtime includes complete notices and the crate lock under `licenses/sensor_web/`. Rebuild and repackage after changes to Web source, assets, or lockfiles; replacing only pages or version JSON does not update the service. Build it alone with `scripts/build_sensor_web.sh --cargo "$CARGO" --output build_x5/sensor_web`, or package everything with `scripts/package_runtime.sh --cargo "$CARGO"`. Preserve the complete runtime package and provenance, and run the verifier to check that source inputs, programs, and runtime libraries match. See [non-ROS Usage](../usage/non-ros-demo.md) for HTTP, four-camera WebRTC, IMU SSE, and recording-control configuration and endpoints.

Do not strip `sensor_web` or remove the ELF metadata needed for package verification; doing so fails runtime-package verification. Rebuild the complete runtime package for updates, and stop and restart the application normally.

Or build a single target:

```bash
cmake --build build_x5 --target cam_demo -j
cmake --build build_x5 --target mosaic_rtsp_demo -j
cmake --build build_x5 --target sensor_demo -j
cmake --build build_x5 --target imu_reader_demo -j
cmake --build build_x5 --target serial_port_demo -j
cmake --build build_x5 --target can_demo -j
```

The repository also provides equivalent script entries:

```bash
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_cam_demo.sh
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_mosaic_rtsp_demo.sh
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_sensor_demo.sh
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_imu_reader_demo.sh
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_serial_port_demo.sh
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_can_demo.sh
```

Build artifacts are at:

```text
build_x5/cam_demo
build_x5/mosaic_rtsp_demo
build_x5/sensor_demo
build_x5/sensor_web
build_x5/imu_reader_demo
build_x5/serial_port_demo
build_x5/can_demo
```

Check the target architecture:

```bash
file build_x5/cam_demo
file build_x5/mosaic_rtsp_demo
file build_x5/sensor_demo
file build_x5/sensor_web
file build_x5/imu_reader_demo
file build_x5/serial_port_demo
file build_x5/can_demo
```

The expected output contains `ARM aarch64`. If the output is `x86-64`, the X5 cross toolchain file was not used.

## 4. Regenerate the non-ROS Runtime Package

Run this in the non-ROS repository root in the terminal configured in section 3. By default the script rebuilds `build_x5/` and replaces the repository's `demo/` directory. Back up any files you need to keep. This command does not change files on the device.

```bash
scripts/package_runtime.sh --toolchain-file "$TOOLCHAIN_FILE" --cargo "$CARGO"
```

The script:

1. Reconfigures and builds the six demos and `sensor_web`.
2. Copies matching runtime libraries from the current repository's `lib/`.
3. Generates the top-level launcher scripts, `env.sh`, `config/sensor_config.yaml`, and `bin/`.
4. Writes and verifies `manifest.sha256` and `runtime-provenance.json`, recording the corresponding source version and file checksums.
5. Outputs `Runtime package generated and verified: <demo-dir>`.

Run the first command on the original build host for full verification. On another host without the original toolchain, use the second command:

```bash
python3 scripts/verify_runtime_package.py demo
python3 scripts/verify_runtime_package.py demo --portable
```

Use `--portable` to verify a runtime package on another development machine. It checks source commits and input files, package contents, symlinks, ELF, and ABI without requiring the original compiler or toolchain files. Keep the matching source checkout available for source checks. Omit this option on the original build host to check the original toolchain files too. These checks compare the existing package with its records; they do not rebuild programs or verify digital signatures.

The packaging script above works directly in a standalone clone of the public repository. When writing provenance manually, the verifier's `--write-provenance --standalone-source` options identify the current public repository as the source. Also supply the actual build's `--compiler`, `--triplet`, `--toolchain-file`, and `--build-dir`. These two options belong to `verify_runtime_package.py`, not `package_runtime.sh`. Normal packaging already generates provenance, so there is no need to write it again manually.

A custom `--build-dir` must remain inside the source repository, for example `build_public_cross`. Repackage after source or runtime changes; provenance verification rejects files that differ from the packaging snapshot.

When deploying to the X5, do not delete `/root/demo` directly, and do not copy the outer `demo/` directory as `/root/demo/demo/`. Follow [Deployment, Upgrade, and Rollback](deployment-and-upgrade.md): upload to a unique temporary directory, verify the full `manifest.sha256`, confirm that the old application has exited, and back up the old directory before switching. Then check help commands and actual operation; restore the backup if checks fail.

## 5. Build the ROS2 Demo

After section 2, start a fresh Bash shell rather than reusing the non-ROS build terminal. Clone online the first time; skip `git clone` for an existing checkout.

```bash
cd "$HOME/4p-v2"
git clone --branch V2_main https://github.com/Hessian-matrix/RoboBaton_4P_ROS2_demo.git
cd RoboBaton_4P_ROS2_demo
git branch --show-current
```

Confirm that the branch is `V2_main`. From the ROS2 repository root, load host ROS first, then the target toolchain, and build:

```bash
export X5_TOOLCHAIN_ROOT="$HOME/4p-v2/cross_compile_toolchain/x5_4cam_cross_toolchain_20261009"
source /opt/ros/humble/setup.bash
source "$X5_TOOLCHAIN_ROOT/setup_4cam_cross_env.sh"
CMAKE_BUILD_PARALLEL_LEVEL=4 script/build_x5_ros2.sh \
  --cross-root "$X5_CROSS_ROOT" --parallel-workers 1
```

`X5_CROSS_ROOT` identifies the bundled `cross_compile/new`; target ROS is in its `target_ros/humble`. The script uses this cross environment by default; an explicit `--toolchain-file` takes precedence over environment setup. No additional ROS overlay is needed. Use a new `--build-root` when switching bundles to avoid stale caches.

The script explicitly passes the X5 CMake toolchain file and pins colcon artifacts to this package:

```text
1.ros2_build/
├── build/
├── install/
└── log/
```

The install package is at `1.ros2_build/install`, uses the merged-install layout by default, and provides `robobaton_ros2_env.bash` in the install root as the recommended on-device run entry. After building, run the install verifier:

```bash
python3 script/verify_install.py 1.ros2_build/install
```

This verifier checks the ROS2 install runtime files, executables, the NV12 compressed image_transport plugin, related dynamic libraries, RUNPATH, the runtime environment script, relocatable Bash setup, and `abi_manifest.sha256`. See [ROS2 Demo Usage](../usage/ros2-demo.md) and [Data Contracts](data-contracts.md) for on-device startup, topics, and message formats.

Common overrides:

```bash
script/build_x5_ros2.sh \
  --install-base install_x5 \
  --parallel-workers 1 \
  -- --event-handlers console_direct+
```

Relative `--build-base`, `--install-base`, and `--log-base` are resolved against the ROS2 demo repository root.

When deploying to the X5, do not stream a tar directly, and do not rely only on `abi_manifest.sha256` to judge the complete install tree. ROS2 install deployment uses the deterministic archive checksum + runtime ABI subset verification flow; see [ROS2 Demo Usage](../usage/ros2-demo.md) and [Deployment, Upgrade, and Rollback](deployment-and-upgrade.md).

## 6. Common Issues

| Symptom | Handling |
|---|---|
| `Missing ... libicm42670/libsc132/libprrtsp` | Confirm the public demo repository's `lib/` is complete; these runtime libraries use the supplied precompiled versions and are not generated by the demo build. |
| Transfer interrupted, wrong size or SHA-256 mismatch | Resume only an incomplete copy of the same file. If a complete file has the wrong digest, download again into an empty directory and verify it before extracting or running scripts. |
| ROS repository update fails or no candidate is available | Check `jammy`, Universe and the ROS 2 binary repository. If only `Sources` returns 404, check whether the mirror carries source indexes. For binary installs, use a mirror that supports `deb`. Keep signature and TLS verification enabled. |
| Wrong `rustup`, `cargo` or Zig version | Repeat the version checks in section 3. Use `command -v zig` to locate an older executable that may take precedence. If `cargo zigbuild --version` rejects the argument, use `cargo install --list` to check the plugin version. |
| Cargo timeout or missing packages offline | Fetch online again under the same user and `CARGO_HOME`, then repeat the offline check. Check network, proxy and certificates. Do not overwrite the cache with one from another project. |
| `Missing consumer toolchain file` | In the build terminal, run `source "$X5_TOOLCHAIN_ROOT/setup_4cam_cross_env.sh"` and `test -f "$TOOLCHAIN_FILE"`. The check in section 2 runs in a subshell. Use a fresh build directory after changing toolchains. |
| `file build_x5/...` shows `x86-64` | Reconfigure CMake and ensure `-DCMAKE_TOOLCHAIN_FILE="$TOOLCHAIN_FILE"` is passed. |
| After copying only a single executable under `build_x5/`, the device cannot find libraries | Use `scripts/package_runtime.sh` to generate the full `demo/` and deploy the complete `demo/` contents. |
| ROS2 build cannot find `ament_package` | First `source /opt/ros/humble/setup.bash`, and confirm `/usr/bin/python3` can import `ament_package`. |
| ROS2 install verifier fails | Use the full `1.ros2_build/install`, not just a single node or a single `.so`. |
