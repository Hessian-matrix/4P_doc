系统维护与恢复
================

出现异常时先查看故障排查；修改参数或更换设备前先备份配置。
应用升级见进阶开发中的 :doc:`../development/deployment-and-upgrade`；需要恢复镜像默认设置或修复系统时，
再按系统烧录操作。配套镜像正常烧录保留数据分区，但系统分区中的配置和录制文件会被覆盖，
具体范围见配置备份、迁移与恢复默认设置。

.. toctree::
   :maxdepth: 1

   ../troubleshooting
   backup-and-restore
   system-flashing
