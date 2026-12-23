# 4P_doc

**V2.0.0 · 首版 / Initial version**

[镜像下载与烧录](source/cn/ops/system-flashing.md) · [Download and flash the image](source/en/ops/system-flashing.md)

![RoboBaton 4P 四目相机与 X5 主板](source/image/main.jpg)

[English product image](source/en/_static/main_en.jpg)

RoboBaton 4P V2 预装了四目相机和 IMU 采集程序。首次使用请先阅读[硬件连接与安全](source/cn/getting-started/hardware-and-safety.md)，再按[首次上电](source/cn/getting-started/first-boot.md)连接设备。浏览器即可预览、录制和查看保存结果。

| 使用场景 | 中文 | English |
|---|---|---|
| 在线手册 | [产品文档](https://4p-docs.readthedocs.io/zh-cn/4pv2.main/) | [Product manual](https://4p-doc-en.readthedocs.io/en/4pv2.main/) |
| 初次使用 | [快速开始](source/cn/quick-start.md) | [Quick start](source/en/quick-start.md) |
| 保存与导出 | [数据保存](source/cn/usage/save-data-guide.md) | [Saving data](source/en/usage/save-data-guide.md) |
| 相机与 IMU 标定 | [离线标定指南](source/cn/usage/calibration-workbench.md) | [Offline calibration](source/en/usage/calibration-workbench.md) |
| 技术支持 | [版本、授权与支持](source/cn/release-and-support.md) | [Versions, license, and support](source/en/release-and-support.md) |

## 代码仓库

- [RoboBaton_4p_demo](https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main)：网页预览、RTSP 推流、图像和 IMU 录制示例。
- [RoboBaton_4P_ROS2_demo](https://github.com/Hessian-matrix/RoboBaton_4P_ROS2_demo/tree/V2_main)：ROS2 图像、CameraInfo、曝光估计、IMU、温度及时间戳话题。
- [4P_doc](https://github.com/Hessian-matrix/4P_doc/tree/V2_main)：中英文产品手册源码。

请使用 `V2_main` 分支。编译和环境配置见[中文指南](source/cn/development/open-source-build.md)和 [English guide](source/en/development/open-source-build.md)。

## 更多使用指南

| 主题 | 中文 | English |
|---|---|---|
| 接入网络 | [Wi-Fi 配置](source/cn/getting-started/wifi-configuration.md) | [Wi-Fi setup](source/en/getting-started/wifi-configuration.md) |
| 存储卡 | [TF 卡使用](source/cn/getting-started/tf-card.md) | [TF cards](source/en/getting-started/tf-card.md) |
| 校时 | [时间同步](source/cn/time-sync/system-time-sync.md) | [Time synchronization](source/en/time-sync/system-time-sync.md) |
| 编程接口 | [API 参考](source/cn/development/api-reference.md) | [API reference](source/en/development/api-reference.md) |
| 系统维护 | [故障排查](source/cn/troubleshooting.md) | [Troubleshooting](source/en/troubleshooting.md) |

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

若终端提示 `locale.Error: unsupported locale setting`，请先将 `LC_ALL` 和 `LANG` 设为 `C.UTF-8`。
