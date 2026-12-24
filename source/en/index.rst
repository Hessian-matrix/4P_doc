RoboBaton 4P V2 Product Documentation
=====================================

Documentation |release| · Software V2.0.0 · :doc:`Download and flash the image <ops/system-flashing>`

.. image:: _static/main_en.jpg
   :alt: RoboBaton 4P four-camera system and X5 main board, with English labels
   :width: 100%
   :align: center

RoboBaton 4P V2 captures four camera streams and six-axis IMU data together. The applications are preinstalled. You do not need to flash the device or install software to get started.

Start here
----------

- **First use**: Read :doc:`getting-started/hardware-and-safety`, then follow :doc:`getting-started/first-boot` to connect and open the browser preview.
- **Record and export**: See :doc:`usage/save-data-guide` to choose MP4 or ROS1 bag. If you use a :doc:`TF card <getting-started/tf-card>`, stop recording and eject the card safely before removing it.
- **Connect your application**: Follow :doc:`quick-start` to enable RTSP streams or subscribe to ROS2 topics.
- **Get help**: Look up a symptom in :doc:`troubleshooting` or see :doc:`release-and-support`.

Developer examples
------------------

- `non-ROS Demo <https://github.com/Hessian-matrix/RoboBaton_4p_demo/tree/V2_main>`_: browser preview, recording, RTSP, IMU, serial ports, and CAN.
- `ROS2 Demo <https://github.com/Hessian-matrix/RoboBaton_4P_ROS2_demo/tree/V2_main>`_: images, CameraInfo, exposure estimates, IMU, temperature, and timestamps.

Use the ``V2_main`` branch. For build instructions, see :doc:`development/open-source-build`.

.. toctree::
   :caption: Getting Started and Usage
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
   :caption: Camera and IMU Calibration
   :maxdepth: 1

   usage/calibration-overview
   usage/calibration-target
   usage/calibration-capture
   usage/calibration-workbench
   usage/calibration-results
   usage/calibration-faq

.. toctree::
   :maxdepth: 1
   :caption: Development, Maintenance and Support

   development/code-and-interfaces
   ops/fix-and-upgrade
   changelog
   release-and-support
