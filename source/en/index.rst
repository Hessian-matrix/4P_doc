RoboBaton 4P V2 Product Documentation
=====================================

**V2.0.1 · Documentation revision**

.. image:: _static/main_en.jpg
   :alt: RoboBaton 4P four-camera system and X5 main board, with English labels
   :width: 100%
   :align: center

This is the public online product documentation for RoboBaton 4P V2, aimed at users
who have the 4P V2 hardware, the non-ROS demo, or the ROS2 demo. It helps with
deployment, operation, parameter configuration, and common troubleshooting.

Public boundary
---------------

This documentation covers user-visible features, compatibility requirements,
operating steps, and public interfaces, including runtime packages, startup
commands, configuration parameters, RTSP addresses, ROS2 topics, and
troubleshooting. Internal modules and implementation details are out of scope.

Code repositories
-----------------

- non-ROS Demo: `RoboBaton_4p_demo <https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main>`_
- ROS2 Demo: `RoboBaton_4P_ROS2_demo <https://github.com/Hessian-matrix/RoboBaton_4P_ROS2_demo/tree/V2_main>`_, publishing four-camera NV12/raw+compressed images, CameraInfo, IMU, temperature, and IMU timing topics.

V2 source and this documentation use the ``V2_main`` main branch. Select it explicitly when cloning rather than relying on the repository default branch.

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
