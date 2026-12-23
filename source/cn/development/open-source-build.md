# 公开 Demo 源码编译

本页说明如何在开发机交叉编译公开 demo 仓库中的示例代码。两个公开仓库均可独立 clone 和构建，无需其他产品源码仓库。X5 板端只运行编译生成的程序，不建议在板端原生编译。

适用范围：

- [`RoboBaton_4p_demo`](https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main)：non-ROS 四目 RTSP、IMU、UART 和 SocketCAN CAN 示例。
- [`RoboBaton_4P_ROS2_demo`](https://github.com/Hessian-matrix/RoboBaton_4P_ROS2_demo/tree/V2_main)：ROS2 四目 NV12/raw+compressed 图像、CameraInfo、曝光观测、IMU、温度及IMU 时钟元数据 topic 示例。

**先选要构建的程序。** 两个仓库都要显式选择 `V2_main`，不要直接下载默认分支。只在设备上使用预装程序时，无需准备编译环境，见[快速开始](../quick-start.md)。

| 目标 | 按顺序执行 | 可部署目录 |
|---|---|---|
| 网页预览、录制、RTSP 和其他 non-ROS 示例 | 第 2 节通用步骤 → 第 3 节准备 Web 依赖 → 第 4 节打包；不用安装 ROS | `RoboBaton_4p_demo/demo/` |
| ROS2 节点和图像插件 | 第 2 节含 ROS2 主机工具 → 第 5 节；不用安装 Rust 或 Zig | `RoboBaton_4P_ROS2_demo/1.ros2_build/install/` |

第一次安装依赖、下载工具链和克隆仓库需要联网。编译前完成各自的依赖检查，后续可在同一台开发机、同一用户下离线构建。命令失败时先停下，按第 6 节排查。

## 1. 编译边界

公开 demo 仓库编译的是用户侧示例程序：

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
└── robobaton_nv12_compressed_image_transport（共享插件）
```

公开 demo 仓库已经携带编译所需的公开头文件和匹配的预编译运行库：

- non-ROS：`include/`、`lib/libicm42670.so*`、`lib/libsc132.so*`、`lib/libprrtsp.so*`；还需要匹配 X5 SDK 的媒体头文件（如 `hbn_api.h`）、`libhbmem.so` 和 `libmultimedia.so`，由交叉编译包提供。
- ROS2：`include/robobaton_4p_ros2_demo/`、`lib/libicm42670.so*`、`lib/libsc132.so*`，构建时还需要 X5 交叉编译包提供目标侧 ROS2、`hb_media_codec.h`、`libmultimedia.so.1`、`libhbmem.so.1` 和 `libalog.so.1`。

ICM42670、SC132 和 PRRTSP 运行库使用仓库提供的预编译版本。如果没有 X5 交叉编译工具链，不能重新编译示例源码，只能直接使用仓库里的 `demo/` 或已生成的 install 包部署运行。

系统 USB 摄像头程序 `x5-uvc-mosaic` 不在上述根 CMake 编译目标中；其源码、独立构建和离线安装工具位于公开 `RoboBaton_4p_demo` 的 [`scripts/env_setup/x5_usb/`](https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main/scripts/env_setup/x5_usb)。该构建不需要 Web 服务的 Rust 工具链，但需要匹配的 X5 SDK 和 SC132 ABI3 库。修改其他 non-ROS 拼图或 JPEG 示例不会更新系统 USB 摄像头；源码入口、独立构建命令、离线 `--package` 安装及已有板卡的安全更新见{ref}`USB 开发修改入口 <usb-uvc-development>`。

每套库固定为一份普通文件 `libNAME.so.M.m.p`，加两个同目录相对链接 `libNAME.so.M -> libNAME.so.M.m.p`、`libNAME.so -> libNAME.so.M`。non-ROS 使用 ICM42670、SC132、PRRTSP；ROS2 只使用前两者。同步、打包和 install 保留链接，verifier 拒绝展开别名、错误/绝对/断裂链接。完整复制使用 `tar`、`cp -a` 或 `rsync -a`，不要解引用链接。

non-ROS `runtime-provenance.json` 使用 v3，校验运行包文件和符号链接。旧 provenance 的运行包须用当前脚本重新生成；软件版本与 SONAME/ABI 不因此改变。SHA-256 manifest 校验不能单独代替符号链接检查，应同时运行下文 package verifier。

配套库为 ICM42670 `libicm42670.so.6.0.0`（SONAME `.so.6`、`ICM42670_X5_6.0`）、SC132 `libsc132.so.3.0.0`（`.so.3`、`LIBSC132_3.0`）、PRRTSP `libprrtsp.so.2.0.1`（`.so.2`、`LIBPRRTSP_2.0`）。更新头文件与库后，重新编译并链接所有使用这些库的应用，移除旧 major，不建立跨 major 链接。当前支持的时间戳配置仅为相机 `official` 与 IMU `host`；见[数据合同](data-contracts.md)。板端须使用与应用配套的官方系统版本；公开 demo 构建、打包或校验不会更新系统，系统更新按[烧录说明](../ops/system-flashing.md)进行。软件 `2.0.0`、RoboBaton 4P V2 硬件、文档及 SO ABI 版本独立。

当前匹配的 Buildroot 镜像负责提供 `/usr/bin/python3`、C++/SDK 运行库及 `/opt/ros/humble`；应用包负责各自程序、配置、匹配运行库和工具。ROS2 install 还携带指定的传递依赖与 NumPy 所需 BLAS/LAPACK/Fortran 库；它不替代系统解释器或系统更新。系统与应用依赖的职责划分见[当前镜像组成](../ops/system-flashing.md)。

## 2. 准备交叉编译环境

### 两个仓库共用的主机环境

在 **Ubuntu 22.04 x86_64** 的新 Bash 终端中操作，目标为 **X5 AArch64**。使用普通用户，只在安装系统软件包时使用 `sudo`。不要预先加载其他交叉编译环境。工具链自带 Arm GNU 11.3.Rel1，无需另装系统交叉编译器。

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

示例将工具链和两个仓库并排放在 `$HOME/4p-v2`。使用支持符号链接、可执行权限和大小写区分的 Linux 文件系统；WSL 建议使用 Linux 家目录。压缩包约 1.92 GiB，解压后约 6.4 GiB，另需为依赖和构建产物预留空间。

### 仅 ROS2：安装主机工具

按 [ROS Humble 官方 Ubuntu 安装说明](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html) 检查 UTF-8 环境、启用 Universe 并安装 `ros2-apt-source`。使用 Ubuntu 22.04（`jammy`）对应的软件源。配置后刷新索引，确认候选版本不是 `(none)`：

```bash
sudo apt-get update
apt-cache policy ros-humble-ros-base python3-colcon-common-extensions
```

安装并检查主机工具。Python 导入命令正常退出且无报错即可。

```bash
sudo apt-get install -y ros-humble-ros-base python3-colcon-common-extensions
source /opt/ros/humble/setup.bash
/usr/bin/python3 -c 'import ament_package, catkin_pkg, em, colcon_core'
```

主机 ROS 提供 Python/ament/colcon 构建工具；AArch64 ROS 头、库和导出配置由交叉工具包提供。不要在主机 source 包内目标 ROS 的 setup，也不要用主机 `/opt/ros/humble/lib` 链接 X5 程序。使用系统 Python；若正在使用虚拟环境，先退出。

### 获取与校验 X5 交叉编译包

下载 [x5_4cam_cross_toolchain_20261009.tar.gz](https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/x5_4cam_cross_toolchain_20261009.tar.gz)：`2,058,709,673 bytes`（约 `1.92 GiB`），SHA-256 为 `f708547c8936dddc0ce32e0d4a6dfbb605ff7bfc9d711b036ffd0ed982e6b035`。包内包含目标 ROS Humble（含 image_transport/pluginlib）、交叉环境脚本、sysroot 链接入口和可搬迁 CMake 导出；可用于构建本页两个公开 demo 仓库。

在上面创建的工作目录中下载。网络中断时，可在同一目录重新执行下载命令，续传同一文件。不要将其他版本的文件改名后续传。

```bash
cd "$HOME/4p-v2"
curl -fL --retry 3 -C - -O \
  "https://www.hessian-matrix.com/wp-content/uploads/2026/automaticupdates/x5_4cam_cross_toolchain_20261009.tar.gz"
```

确认下载完成后再执行以下命令。文件大小、SHA-256 或归档检查失败时，不要加载环境脚本。解压目录必须是新目录。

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

看到 `Toolchain OK` 后，在当前终端检查工具链。括号内的交叉编译变量只在检查期间生效，避免主机工具误用目标编译器。第 3、5 节会在编译前重新加载环境。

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

`file` 应显示 `ARM aarch64`。环境脚本统一设置 `X5_CROSS_ROOT` 为包内 `cross_compile/new`，两个命名的 CMake 工具链使用同一编译器和查找规则。移动工具包后重新 source，并使用新的构建目录。

## 3. 编译 non-ROS demo

### 联网准备：克隆源码并安装 Web 工具

在未加载 X5 交叉环境的 Bash 终端中执行。已有仓库时跳过 `git clone`，确认 `git branch --show-current` 输出 `V2_main`。保留 `.git` 目录，打包时需要读取源码提交信息。

```bash
cd "$HOME/4p-v2"
git clone --branch V2_main https://github.com/Hessian-matrix/RoboBaton_4p_demo.git
cd RoboBaton_4p_demo
git branch --show-current
sudo apt-get install -y python3-pip libssl-dev
```

首次安装 Rust 时，按 [Rust 官方安装说明](https://www.rust-lang.org/tools/install) 安装 `rustup`。以下命令使用默认安装路径，不要用 `sudo` 运行 `rustup`、Cargo 或 pip。已安装独立 Zig `0.16.0` 时可跳过 pip 命令。

```bash
source "$HOME/.cargo/env"
rustup toolchain install 1.95.0 --profile minimal
rustup target add --toolchain 1.95.0 aarch64-unknown-linux-musl
rustup run 1.95.0 cargo install cargo-zigbuild --version '=0.23.0' --locked
python3 -m pip install --user 'ziglang==0.16.0'
```

### 检查版本并预取依赖

每次打开新终端时先执行以下命令。若工具链解压在其他位置，请修改 `X5_TOOLCHAIN_ROOT`。预期看到 Rust `1.95.0 (59807616e 2026-04-14)`、目标 `aarch64-unknown-linux-musl`、`cargo-zigbuild v0.23.0` 和 Zig `0.16.0`。构建脚本优先使用 `PATH` 中的 `zig`，找不到时才使用 Python 模块。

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

首次构建或 `Cargo.lock` 改变后，先联网执行第一条命令。第二条命令只读本机缓存，成功后才断网。不要删除锁文件或改用 `cargo update`。

```bash
"$CARGO" fetch --locked --manifest-path web/server/Cargo.toml
"$CARGO" fetch --locked --offline --manifest-path web/server/Cargo.toml
```

### 编译或直接打包

```bash
source "$X5_TOOLCHAIN_ROOT/setup_4cam_cross_env.sh"
"$CC" -dumpmachine
```

确认输出 `aarch64-none-linux-gnu`。**只需要可部署目录时，直接转第 4 节**，打包脚本会重新编译。只需要检查编译结果时运行：

```bash
cmake -S . -B build_x5 \
  -DCMAKE_TOOLCHAIN_FILE="$TOOLCHAIN_FILE" \
  -DSENSOR_WEB_CARGO_EXECUTABLE="$CARGO"
cmake --build build_x5 -j4
```

`sensor_demo` 目标同时构建 Web 服务 `sensor_web`。运行包包含 `licenses/sensor_web/` 的完整 notice 和 crate 锁。修改 Web 源码、资源或锁文件后，必须重建并重新打包；只替换页面或版本 JSON 不能更新服务。独立构建使用 `scripts/build_sensor_web.sh --cargo "$CARGO" --output build_x5/sensor_web`；完整打包可用 `scripts/package_runtime.sh --cargo "$CARGO"`。保留完整运行包及来源记录，运行 verifier 核对源码输入、程序与运行库是否匹配。HTTP、四路 WebRTC、IMU SSE 与录制控制的配置和入口见[non-ROS 使用](../usage/non-ros-demo.md)。

不要对 `sensor_web` 执行 strip 或移除包校验所需的 ELF 元数据，否则运行包校验失败。更新时完整重建运行包，并正常停止、重启应用。

也可以只编译单个目标：

```bash
cmake --build build_x5 --target cam_demo -j
cmake --build build_x5 --target mosaic_rtsp_demo -j
cmake --build build_x5 --target sensor_demo -j
cmake --build build_x5 --target imu_reader_demo -j
cmake --build build_x5 --target serial_port_demo -j
cmake --build build_x5 --target can_demo -j
```

仓库也提供了等价脚本入口：

```bash
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_cam_demo.sh
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_mosaic_rtsp_demo.sh
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_sensor_demo.sh
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_imu_reader_demo.sh
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_serial_port_demo.sh
TOOLCHAIN_FILE="$TOOLCHAIN_FILE" scripts/build_can_demo.sh
```

编译产物位于：

```text
build_x5/cam_demo
build_x5/mosaic_rtsp_demo
build_x5/sensor_demo
build_x5/sensor_web
build_x5/imu_reader_demo
build_x5/serial_port_demo
build_x5/can_demo
```

检查目标架构：

```bash
file build_x5/cam_demo
file build_x5/mosaic_rtsp_demo
file build_x5/sensor_demo
file build_x5/sensor_web
file build_x5/imu_reader_demo
file build_x5/serial_port_demo
file build_x5/can_demo
```

期望输出包含 `ARM aarch64`。如果输出是 `x86-64`，说明没有使用 X5 交叉 toolchain file。

## 4. 重新生成 non-ROS 运行包

在第 3 节已加载交叉环境的终端、non-ROS 仓库根目录执行。默认会重建 `build_x5/` 并替换仓库内的 `demo/`，请先备份需要保留的文件。不会改动设备上的文件。

```bash
scripts/package_runtime.sh --toolchain-file "$TOOLCHAIN_FILE" --cargo "$CARGO"
```

该脚本会：

1. 重新配置并编译六个 demo 及 `sensor_web`。
2. 从当前仓库的 `lib/` 复制匹配的运行库。
3. 生成顶层启动脚本、`env.sh`、`config/sensor_config.yaml` 和 `bin/`。
4. 写入并校验 `manifest.sha256` 和 `runtime-provenance.json`，记录对应源码版本及文件校验信息。
5. 输出 `Runtime package generated and verified: <demo-dir>`。

在原构建机运行第一条命令做完整校验；在没有原工具链的另一台开发机上，使用第二条命令：

```bash
python3 scripts/verify_runtime_package.py demo
python3 scripts/verify_runtime_package.py demo --portable
```

`--portable` 适合在另一台开发机上校验运行包：它检查来源提交与输入文件、包内文件、符号链接、ELF 和 ABI，不要求原构建机的编译器或 toolchain 文件。保留匹配的源码 checkout 以核对来源；在原构建机省略此选项，还会检查原始工具链文件。这些检查核对现有包与记录是否一致，不会重新编译程序或验证数字签名。

独立 clone 的公开仓库可直接使用上述打包脚本。手动生成来源记录时，verifier 的 `--write-provenance --standalone-source` 将当前公开仓库作为源码身份；还须提供实际构建使用的 `--compiler`、`--triplet`、`--toolchain-file` 和 `--build-dir`。这两个选项属于 `verify_runtime_package.py`，不是 `package_runtime.sh` 的参数。正常打包已自动生成来源记录，无需再次手动生成。

自定义 `--build-dir` 必须位于源码仓库内，例如 `build_public_cross`。源码或运行包发生变化后需重新打包；来源验证会拒绝与打包快照不一致的文件。

部署到 X5 时不要直接删除 `/root/demo`，也不要把外层 `demo/` 目录复制成 `/root/demo/demo/`。按[部署、升级与回滚](deployment-and-upgrade.md)操作：上传到唯一临时目录，完整校验 `manifest.sha256`，确认旧应用退出并备份旧目录后再切换，随后检查帮助命令和实际运行；失败时恢复备份。

## 5. 编译 ROS2 demo

完成第 2 节后，新开 Bash 终端，不要沿用 non-ROS 编译终端。首次联网克隆；已有仓库时跳过 `git clone`。

```bash
cd "$HOME/4p-v2"
git clone --branch V2_main https://github.com/Hessian-matrix/RoboBaton_4P_ROS2_demo.git
cd RoboBaton_4P_ROS2_demo
git branch --show-current
```

确认分支为 `V2_main`。在 ROS2 仓库根目录先加载主机 ROS，再加载目标工具链并构建：

```bash
export X5_TOOLCHAIN_ROOT="$HOME/4p-v2/cross_compile_toolchain/x5_4cam_cross_toolchain_20261009"
source /opt/ros/humble/setup.bash
source "$X5_TOOLCHAIN_ROOT/setup_4cam_cross_env.sh"
CMAKE_BUILD_PARALLEL_LEVEL=4 script/build_x5_ros2.sh \
  --cross-root "$X5_CROSS_ROOT" --parallel-workers 1
```

`X5_CROSS_ROOT` 指向包内 `cross_compile/new`，目标 ROS 位于其 `target_ros/humble`。脚本默认使用这套交叉环境；显式 `--toolchain-file` 优先于环境脚本。无需准备其他 ROS overlay。切换工具包后使用新的 `--build-root`，避免复用旧缓存。

脚本会显式传入 X5 CMake toolchain file，并把 colcon 产物固定到本包：

```text
1.ros2_build/
├── build/
├── install/
└── log/
```

install 包位于 `1.ros2_build/install`，默认使用 merged install 布局，并在 install 根目录提供 `robobaton_ros2_env.bash` 作为板端推荐运行入口。构建完成后运行 install verifier：

```bash
python3 script/verify_install.py 1.ros2_build/install
```

该 verifier 检查 ROS2 install runtime 文件、可执行文件、NV12 compressed image_transport 插件、相关动态库、RUNPATH、runtime 环境脚本、relocatable Bash setup 和 `abi_manifest.sha256`。板端启动、topic 和消息格式的使用说明见[ROS2 Demo 使用](../usage/ros2-demo.md)与[数据合同](data-contracts.md)。

常用覆盖项：

```bash
script/build_x5_ros2.sh \
  --install-base install_x5 \
  --parallel-workers 1 \
  -- --event-handlers console_direct+
```

相对 `--build-base`、`--install-base` 和 `--log-base` 会按 ROS2 demo 仓根目录解析。

部署到 X5 时不要直接 streaming tar，也不要只依赖 `abi_manifest.sha256` 判断完整 install tree。ROS2 install 部署使用确定性 archive checksum + runtime ABI 子集校验流程，详见 [ROS2 Demo 使用](../usage/ros2-demo.md) 与 [部署、升级与回滚](deployment-and-upgrade.md)。

## 6. 常见问题

| 现象 | 处理 |
|---|---|
| `Missing ... libicm42670/libsc132/libprrtsp` | 确认公开 demo 仓库的 `lib/` 完整；这些运行库使用仓库提供的预编译版本，不由 demo 构建生成。 |
| 下载中断、大小或 SHA-256 不符 | 仅对未完成的同一文件续传。完整文件摘要不符时，换空目录重新下载并校验，不要解压或运行脚本。 |
| ROS 软件源更新失败或没有候选版本 | 确认系统为 `jammy`，已启用 Universe 和 ROS 2 二进制源。若只有 `Sources` 返回 404，检查镜像是否提供源码索引；仅安装二进制包时可选支持 `deb` 的镜像。不要关闭签名或 TLS 校验。 |
| `rustup`、`cargo` 或 Zig 版本不对 | 重新执行第 3 节的版本检查，用 `command -v zig` 确认是否有旧版本优先。若 `cargo zigbuild --version` 报参数错误，用 `cargo install --list` 查看插件版本。 |
| Cargo 下载超时或离线构建缺包 | 在同一用户、同一 `CARGO_HOME` 下重试联网预取，再做离线检查。检查网络、代理和证书，不要用其他项目的缓存覆盖当前目录。 |
| `Missing consumer toolchain file` | 在编译终端运行 `source "$X5_TOOLCHAIN_ROOT/setup_4cam_cross_env.sh"` 和 `test -f "$TOOLCHAIN_FILE"`。第 2 节的检查只在子 Shell 中生效；换工具链后使用新构建目录。 |
| `file build_x5/...` 显示 `x86-64` | 重新配置 CMake，确保传入 `-DCMAKE_TOOLCHAIN_FILE="$TOOLCHAIN_FILE"`。 |
| 只复制 `build_x5/` 下的单个可执行文件后板端找不到库 | 使用 `scripts/package_runtime.sh` 生成完整 `demo/`，并完整部署 `demo/` 内容。 |
| ROS2 构建找不到 `ament_package` | 先 `source /opt/ros/humble/setup.bash`，确认 `/usr/bin/python3` 能导入 `ament_package`。 |
| ROS2 install verifier 失败 | 使用完整 `1.ros2_build/install`，不要只复制单个节点或单个 `.so`。 |
