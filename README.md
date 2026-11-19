# 4P_doc

**V2.0.0 · 首次发布 / Initial release**

![RoboBaton 4P 四目相机与 X5 主板](source/image/main.jpg)

[English product image](source/en/_static/main_en.jpg)

`4P_doc` 是 RoboBaton 4P V2 的公开在线产品文档工程，使用 Sphinx + Read the Docs 构建。文档面向拿到 V2 硬件、匹配 non-ROS demo 或 ROS2 demo 的用户，目标是完成接线、开机、路径选择、运行验证和常见问题排查。

在线文档：[中文](https://4p-docs.readthedocs.io/zh-cn/4pv2.main/) · [English](https://4p-doc-en.readthedocs.io/en/4pv2.main/)。

## 文档边界

本仓只放面向用户的公开说明：

- 产品版本与兼容性、硬件连接与安全；
- 首次上电、快速运行、non-ROS/ROS2 使用；
- 系统时间同步；
- 用户侧故障排查、进阶部署/开发/API/数据合同；
- 发布、授权和支持信息清单。

说明和使用类文档统一维护在本仓库；non-ROS 与 ROS2 代码仓的 README 仅保留仓库简介、最小运行方式和文档引用，避免重复维护。

不得写入内部测试资料、原始证据、历史调试记录、用户修改后的板卡 IP、唯一设备数据、非默认账号/凭据、内部路径或交付前检查清单。产品负责人确认的官方出厂默认 IP、账号和密码可在首次上电等公开资料中发布。

## 代码仓库

- [RoboBaton_4p_demo](https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main)：non-ROS 用户交付仓和 `/root/demo` 运行包。
- [RoboBaton_4P_ROS2_demo](https://github.com/Hessian-matrix/RoboBaton_4P_ROS2_demo/tree/V2_main)：ROS2 四目 NV12/raw+compressed 图像、CameraInfo、曝光观测、IMU、温度与 timing JSON topic demo，部署目录为 `/root/ros2_demo`。
- [4P_doc](https://github.com/Hessian-matrix/4P_doc/tree/V2_main)：本公开在线文档仓。

三个公开仓库统一以 `V2_main` 作为 V2 主分支，文档中的仓库浏览、源码链接与 clone 示例显式选择该分支；不依赖远端默认分支。分支须推送后远端链接才可访问，本地创建和提交不改变 Read the Docs 的构建配置。

公开 shell 示例使用合法变量和示例值，并在相邻注释中说明需要按现场环境修改。官方出厂默认地址为 `192.168.1.12`，默认账号为 `root`。

## 文档版本政策

文档版本采用“主版本.次版本.修订号”，末位修订号用于同一版本系列内的小 bug 修复、构建脚本调整或文档内容修正，不自动改变各软件版本。`4P_doc/VERSION` 是文档修订号的唯一来源，中英文 `conf.py` 直接读取它；[中文版本更新记录](source/cn/changelog.md)与 [English changelog](source/en/changelog.md) 均保留，当前 `V2.0.0` 为首次公开发布，页面仅介绍主要功能，不列开发期修改或同步记录。后续修订时同步两棵树的版本信息和用户可见更新，不联动修改主仓、non-ROS、ROS2 的 `VERSION` 或 `package.xml`。软件版本与 SO 的 SONAME/ABI 独立识别。

完整公开政策见 [中文发布说明](source/cn/release-and-support.md#文档版本政策) 和 [English release policy](source/en/release-and-support.md#documentation-version-policy)。主仓门禁命令为 `python3 -B tests/version_reporting_contract_test.py`；中英文仍须分别通过严格 HTML 构建和 linkcheck。

当前公开文档为首版 `V2.0.0`，软件版本为 `2.0.0`，IMU 为 IIO V4／公共 ABI6。公开 non-ROS `demo/` 已对齐验收载荷；默认 official + host 的采集、ROS2、保存读回、USB 压力及重启/未录制断电恢复结果见[中文发布说明](source/cn/release-and-support.md#public-runtime-acceptance)和[English release notes](source/en/release-and-support.md#public-runtime-acceptance)。保留 LPWM 启动告警、USB 主机→板端重传及物理精度等限制。系统默认通过公网 NTP 自动校时，所有当前镜像默认使用 `Asia/Shanghai`（UTC+08:00）；时区和同步状态检查见[中文 NTP 同步](source/cn/time-sync/ntp-sync.md)和[English NTP Sync](source/en/time-sync/ntp-sync.md)。出厂系统、镜像与公开运行包均使用当前发布组成。

设备首次启动时默认初始化 `RoboBaton-4P` WPA2 热点；使用随设备提供的密码连接后，打开 `http://192.168.5.1/` 预览与录包。已有 AP/STA 和停用选择保留；Wi-Fi 与 USB DHCP 独立，`12` 小时租期可自动续租，不是连接时限。出厂与手动配置默认值、恢复方法和验收边界见[中文 Wi-Fi 配置](source/cn/getting-started/wifi-configuration.md)和[English Wi-Fi Configuration](source/en/getting-started/wifi-configuration.md)。

当前 Web 源码使用 Rust/str0m 和静态 musl mallocng，保留四路预览、IMU SSE、录制控制及 `sensor_demo` 子进程生命周期；源码编译、整包更新、内存诊断和 ICE 端点限制已同步两种语言。内存与连接的已知限制见公开使用指南和发布说明。

## 当前在线文档目录

顶层用户导航：

```text
产品介绍
产品版本与兼容性
硬件连接与安全
首次上电与开机使用
板载 Wi-Fi 配置
TF 卡（microSD）使用
时间同步（NTP / PPS / PTP）
快速开始
non-ROS Demo 使用
ROS2 Demo 使用
进阶开发
系统维护与恢复
版本更新记录
发布、授权与支持
```

“进阶开发”子页面：

```text
公开 Demo 源码编译
部署、升级与回滚
数据合同
API 参考
```

“系统维护与恢复”子页面：

```text
故障排查
配置备份、迁移与恢复默认设置
系统烧录
```

源码按语言分树，中英页面一一对应、口径一致；两棵树共享的图片放在 `source/image/`：

```text
source/
├── requirements.txt   # 中英共享依赖
├── image/             # 中英共享图片
├── cn/                # 中文文档（Sphinx srcdir）
│   ├── index.rst
│   ├── conf.py
│   ├── getting-started/   # 产品介绍、版本兼容、硬件安全、首次上电、Wi-Fi、TF 卡
│   ├── quick-start.md
│   ├── usage/             # non-ROS / 保存数据 / ROS2 使用
│   ├── time-sync/         # 时间同步（NTP / PPS / PTP）
│   ├── troubleshooting.md
│   ├── ops/               # 系统维护入口、配置备份恢复、烧录
│   ├── development/       # 源码编译、部署、数据合同、API 参考
│   ├── changelog.md
│   └── release-and-support.md
└── en/                # 英文文档（Sphinx srcdir，与 cn/ 目录结构一一对应）
```

正文引用共享图片时，树根页用 `../image/`，子目录页用 `../../image/`。中文主图使用 `source/image/main.jpg`；英文主图使用语言专属的 `source/en/_static/main_en.jpg`。首页和产品介绍页分别引用对应语言的图片。

## 本地预览与验证

在仓库根目录执行：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r source/requirements.txt
make html                                  # 中文（默认 source/cn）
make html SOURCEDIR=source/en BUILDDIR=build/en   # 英文
```

严格构建和链接检查（中英两棵树都要跑）：

```bash
export LC_ALL=C.UTF-8
export LANG=C.UTF-8
python3 -m sphinx -M html source/cn /tmp/4p-doc-html -W --keep-going
python3 -m sphinx -M linkcheck source/cn /tmp/4p-doc-linkcheck -W --keep-going
python3 -m sphinx -M html source/en /tmp/4p-doc-en-html -W --keep-going
python3 -m sphinx -M linkcheck source/en /tmp/4p-doc-en-linkcheck -W --keep-going
git diff --check
```

固定 locale 可避免 SSH 转发了目标机未安装的语言环境时出现 `locale.Error: unsupported locale setting`。

## Read the Docs 配置

Read the Docs 只认文件名 `.readthedocs.yaml`，不读取自定义文件名。中文项目读取根目录 `.readthedocs.yaml`（`source/cn/conf.py`），英文项目读取 `source/en/.readthedocs.yaml`（`source/en/conf.py`），作为独立的 Read the Docs 项目并与中文项目以翻译关系关联；英文项目需在项目设置里把「Path for .readthedocs.yaml」设为 `source/en`。两个项目共享本仓库、共享 `source/requirements.txt`。
