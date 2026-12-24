RoboBaton 4P V2 产品文档
==================================

文档 |release| · 软件 V2.0.0 · :doc:`镜像下载与烧录 <ops/system-flashing>`

.. image:: ../image/main.jpg
   :alt: RoboBaton 4P 四目相机与 X5 主板产品主图
   :width: 100%
   :align: center

RoboBaton 4P V2 可同时采集四路图像和六轴 IMU 数据。设备已预装应用，首次使用无需烧录系统或安装软件。

从这里开始
------------

- **第一次使用**：先查看 :doc:`getting-started/hardware-and-safety`，再按 :doc:`getting-started/first-boot` 连接设备，打开网页预览。
- **录制和导出**：按 :doc:`usage/save-data-guide` 选择 MP4 或 ROS1 bag。使用 :doc:`getting-started/tf-card` 时，停止录制后请先安全弹出。
- **接入自己的程序**：按 :doc:`quick-start` 启用 RTSP 视频流或订阅 ROS2 话题。
- **遇到问题**：从 :doc:`troubleshooting` 查找对应症状，或查看 :doc:`release-and-support`。

开发示例
--------

- `non-ROS Demo <https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main>`_：网页预览、录制、RTSP、IMU、串口和 CAN。
- `ROS2 Demo <https://github.com/Hessian-matrix/RoboBaton_4P_ROS2_demo/tree/V2_main>`_：图像、CameraInfo、曝光估计、IMU、温度和时间戳。

请使用 ``V2_main`` 分支。编译步骤见 :doc:`development/open-source-build`。

.. toctree::
   :caption: 入门与使用
   :maxdepth: 1

   getting-started/Product_Introduction
   getting-started/product-and-compatibility
   getting-started/hardware-and-safety
   getting-started/first-boot
   getting-started/wifi-configuration
   getting-started/tf-card
   time-sync/system-time-sync
   quick-start

.. toctree::
   :caption: 相机与 IMU 标定
   :maxdepth: 1

   usage/calibration-overview
   usage/calibration-target
   usage/calibration-capture
   usage/calibration-workbench
   usage/calibration-results
   usage/calibration-faq

.. toctree::
   :maxdepth: 1
   :caption: 开发、维护与支持

   development/code-and-interfaces
   ops/fix-and-upgrade
   changelog
   release-and-support
