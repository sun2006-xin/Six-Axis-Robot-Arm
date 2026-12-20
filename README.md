# 六轴机械臂

**开源机械臂 · R03 建模与离线仿真**

一台面向桌面抓放任务的六轴机械臂。用同一套几何模型研究夹爪、双相机、线束与工作空间，再用离线程序比较搬运路线。当前阶段不接电机、不做实物验证。

[看 16 秒抓放视频](R03/Arm_R03.mp4) · [整机 STEP](R03/Arm_R03.step) · [夹爪 STEP](R03/Gripper_R03.step) · [41 页零件评审图](R03/Review_R03.pdf) · [工程记录](R03/README.md)

![工位全景与指尖跟随画面](R03/frame120.png)

## 从哪里开始

| 目标 | 文件 | 使用要点 |
|---|---|---|
| 查看工位 | [工位模型](R03/Arm_R03.step) 与 [原生装配截图](R03/Station_R03.png) | STEP 使用自建电机包络，截图来自含厂商模型的本地 SOLIDWORKS 工程 |
| 找零件 | [新增件清单](R03/parts.csv)、[单件 STEP](R03/Parts/)、[本体零件](Neutral/) | 工具盘改用 R03 的 M3 底孔版本，避免混用旧件 |
| 预览打印 | [30 个 STL](R03/Print/) 与 [网格检查](R03/print_check.csv) | 单位 mm，供切片与几何试装评审。承力、连接和工艺未放行 |
| 研究运动 | [URDF](R03/Arm_R03.urdf)、[轨迹](R03/cycle.csv)、[控制程序](R03/control.py) | 保留 meshes 相对路径，关节角在 CSV 中用度，在 URDF 中用弧度 |
| 查看检查结果 | [干涉采样](R03/clearance.csv)、[双路线对比](R03/planner.json)、[电气及机械假设](R03/ENGINEERING.md) | 含已知问题、简化模型和适用范围 |

## 先跑一个离线控制例子

使用 Python 3.11，在仓库根目录的独立环境里运行。无需 ROS 2 或机器人硬件。

```sh
python -m pip install numpy
python R03/motion.py
python R03/control.py
```

这会更新轨迹及模拟关节反馈文件。程序根据合成红色目标的位置确认工位，完成两点抓放的参考轨迹计算，并将跟踪误差与故障停机结果写入 [controls.json](R03/controls.json)。控制器和物块附着是两个独立的数值模型。完整重建见 [R03 说明](R03/README.md)。

## 工作空间里有什么

![SOLIDWORKS 工位，顶部为深度相机占位，右侧为观察相机，左侧为控制柜](R03/Station_R03.png)

两段关节中心距均为 160 mm，肩轴高 175 mm，工具盘到夹持中心 81 mm。示例物块为 30 × 40 × 24 mm，指间距从 40 mm 收到 24 mm。模型没有测量夹持力，也没有模拟摩擦滑落。

| 关节 | 模组 | 初始角 |
|---|---|---|
| J1、J2 | AK60-39 | 0°、72° |
| J3 | AK45-36 | 88° |
| J4、J5、J6 | AK45-10 | 0°、−31°、0° |

## 历史和参与

- [R01 与 R02 的设计来源](docs/ORIGINS.md) · [R02 工程记录](docs/ENGINEERING.md) · [原始冻结包](https://github.com/sun2006-xin/Six-Axis-Robot-Arm/releases/tag/v0.2.0)
- [后续仿真计划](ROADMAP.md) · [变更记录](CHANGELOG.md) · [贡献指南](CONTRIBUTING.md) · [问题反馈](https://github.com/sun2006-xin/Six-Axis-Robot-Arm/issues)
- 自编硬件设计按 [CERN-OHL-P-2.0](LICENSES/CERN-OHL-P-2.0.txt) 发布，程序和自编文档按 [MIT](LICENSE) 发布。第三方权利与来源见 [NOTICE](NOTICE.md)。

**使用限制**　当前公开文件适合建模、切片预览和离线研究。请勿根据清单直接采购或加工，也不要把 CSV 当作电机指令。
