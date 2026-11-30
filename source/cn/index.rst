RoboBaton 4P V2 产品文档
==================================

**V2.0.1 · 文档修订**

.. image:: ../image/main.jpg
   :alt: RoboBaton 4P 四目相机与 X5 主板产品主图
   :width: 100%
   :align: center

这是 RoboBaton 4P V2 的公开在线产品文档，面向拿到 4P V2 硬件、non-ROS demo 或 ROS2 demo 的用户。文档目标是帮助用户完成部署、运行、参数配置和常见问题排查。

公开边界
--------

本文档说明用户可用的功能、兼容条件、操作步骤和公开接口，包括运行包、启动命令、配置参数、RTSP 地址、ROS2 话题和故障排查。内部模块和实现细节不在本文档范围内。

代码仓库
--------

- non-ROS Demo：`RoboBaton_4p_demo <https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main>`_
- ROS2 Demo：`RoboBaton_4P_ROS2_demo <https://github.com/Hessian-matrix/RoboBaton_4P_ROS2_demo/tree/V2_main>`_，发布四目 NV12/raw+compressed 图像、CameraInfo、IMU、温度及 IMU timing topic。

V2 源码与本文档统一使用 ``V2_main`` 主分支；获取源码时显式选择该分支，不依赖仓库默认分支。

.. toctree::
   :maxdepth: 1

   getting-started/Product_Introduction
   getting-started/product-and-compatibility
   getting-started/hardware-and-safety
   getting-started/first-boot
   getting-started/wifi-configuration
   getting-started/tf-card
   time-sync/system-time-sync
   quick-start
   development/code-and-interfaces
   ops/fix-and-upgrade
   changelog
   release-and-support
