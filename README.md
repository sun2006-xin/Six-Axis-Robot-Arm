# Skydive Arm · 六轴机械臂

**R02 冻结版 · 数字样机 · 未制造、未上电**

Skydive 是一台桌面六轴机械臂的开放设计。当前可以从同一套关节参数出发，查看装配、回放轨迹、检查碰撞，再让虚拟工具点跟踪合成相机里的红色目标。长期目标是用真实相机和夹具完成感知、抓取与反馈控制。

[下载 R02 公开包](https://github.com/sun2006-xin/Skydive-Arm/releases/tag/v0.2.0) · [16 秒运动视频](Simulation/Skydive_R02.mp4) · [设计来源](docs/ORIGINS.md) · [工程报告](docs/ENGINEERING.md) · [下一阶段](ROADMAP.md)

![R02 运动学演示初始帧，右侧为六个关节角，橙线为主线束路径](docs/pose.png)

图和视频记录了含厂家电机外形的工程版。公开 STEP 和 URDF 采用项目自行生成的阶梯圆柱表示电机，保留关节轴、连杆和安装位置。外观差异见[两种模型的对应关系](docs/ORIGINS.md)。

## 第一次打开

| 想做什么 | 打开哪个文件 | 可以看什么 |
|---|---|---|
| 看整机 | [Skydive_R02_Public.step](Skydive_R02_Public.step) | 用 SOLIDWORKS 等 CAD 软件导入。装配处于初始姿态，STEP 不保留运动配合 |
| 看结构 | [零件目录](Neutral/) 和 [物料表](R02_BOM.csv) | 7 件结构件、1 套轴承的空间预留、53 颗简化螺钉以及线束参考 |
| 看六个轴怎么动 | [视频](Simulation/Skydive_R02.mp4) 和 [9 个姿态](Simulation/keyframes.csv) | 每两秒一组角度，可对照 SOLIDWORKS 回放记录 |
| 看碰撞在哪里 | [反例截图](Simulation/forbidden.png) 和 [干涉清单](Simulation/forbidden_113.csv) | 腕部支架会碰到底座。该姿态禁止用于实机 |
| 做算法开发 | [URDF](Robot/Skydive_R02.urdf) 和 [跟踪示例](Robot/track.py) | 下载整个仓库，保留 meshes 目录。先读取 [初始角](Robot/home_rad.csv) |
| 改零件尺寸 | [参数化源码](Design/design.py) 和 [重建指南](Design/README.md) | 例如搜索 `02_Upper160` 查看上臂的孔位、轮廓和减重槽 |

## 设计基线

肩轴高 **175 mm**，肩到肘和肘到腕的中心距各 **160 mm**。伸直时从肩轴到工具盘外端面 **417.2 mm**，另设 **60 mm** 虚拟工具偏移。估算干重约 **4.91 kg**，另预留线束 90 g。工具与物体合计 200 g 是计算工况，实机额定负载未知。

| 轴 | 自由度 | 关节模组 | 初始角 |
|---|---|---|---:|
| J1 | 底座回转 | AK60-39 | 0° |
| J2 | 肩部俯仰 | AK60-39 | 72° |
| J3 | 肘部俯仰 | AK45-36 | 88° |
| J4 | 前臂回转 | AK45-10 | 0° |
| J5 | 腕部俯仰 | AK45-10 | −31° |
| J6 | 工具旋转 | AK45-10 | 0° |

## 复现一个最小示例

安装 Python 3.11，在仓库根目录的独立环境运行以下命令。只做这一步无须 CAD 软件、相机或电机。

```sh
python -m pip install numpy
python Robot/track.py
```

程序生成合成目标，求解关节角，并覆盖 [Robot/tracking.csv](Robot/tracking.csv)。最后输出位置和姿态残差。冻结记录共 121 帧，最大位置残差约 0.184 mm，仅用于检查理想运动学算法。全部文件均为离线研究用途。

> **请勿直接采购、加工或下发轨迹。** 目前没有实体验证，支承、螺纹、线束、制动和保护系统尚未定型。宽范围抽样中有 47 / 1,200 个姿态出现碰撞候选。收窄范围后的离散结果也不能保证连续运动安全。详见[检查边界](docs/ENGINEERING.md)。

## 参与和授权

欢迎提交有图号、单位、姿态和复现步骤的 [Issue](https://github.com/sun2006-xin/Skydive-Arm/issues)。请先读[贡献指南](CONTRIBUTING.md)和[版本记录](CHANGELOG.md)。

项目硬件设计按 [CERN-OHL-P-2.0](LICENSES/CERN-OHL-P-2.0.txt) 发布，程序和项目自编文档按 [MIT](LICENSE) 发布。范围及第三方来源见 [NOTICE](NOTICE.md)。
