<h1 align="center">六轴机械臂</h1>

<p align="center">开源机械臂 · 机械设计 · 3D 打印 · 运动仿真</p>

<p align="center">
  <img alt="release R06.2" src="Media/Badges/release.svg">
  <img alt="robot 6 DOF" src="Media/Badges/robot.svg">
  <img alt="CAD SOLIDWORKS" src="Media/Badges/cad.svg">
  <img alt="files STEP · STL · DXF" src="Media/Badges/files.svg">
  <img alt="sheets 83" src="Media/Badges/docs.svg">
  <img alt="sim MuJoCo" src="Media/Badges/sim.svg">
  <img alt="hardware CERN-OHL-P-2.0" src="Media/Badges/hardware.svg">
  <img alt="code MIT" src="Media/Badges/code.svg">
</p>

<p align="center">
  <a href="https://github.com/sun2006-xin/Six-Axis-Robot-Arm/releases/tag/v0.6.2">下载 R06.2</a>　·
  <a href="CAD/Arm_RB9.step">整机 STEP</a>　·
  <a href="https://github.com/sun2006-xin/Six-Axis-Robot-Arm/releases/download/v0.6.2/R06.2_Drawings.pdf">83 页工程图</a>　·
  <a href="https://github.com/sun2006-xin/Six-Axis-Robot-Arm/releases/download/v0.6.2/R06.2_SOLIDWORKS.zip">SOLIDWORKS 图纸</a>　·
  <a href="ASSEMBLY.md">装配教程</a>　·
  <a href="BOM.csv">物料表</a>
</p>

![六轴机械臂与随腕运动的相机](Media/Assembly.png)

六个关节带动一套 Robonine RB9 平行夹爪，USB 相机固定在手腕上。打开三维装配看结构，按二维图核对孔位，用试片检查自己的打印机能否做出需要的配合。

**R06.2 为数字样机。** 沿用 R06.1 的三维件和试印包。图纸标注的是试制目标，尚未做实物装配、通电或带载验收。AK60-39 输出孔深、舵机自攻钉、锁销、实际线束和断电防坠仍需确认。先阅读[工程评审](VALIDATION.md)，暂缓整机下单。

## 二维工程图

点击预览打开对应图册。[图纸目录与读图方法](Drawings/README.md)　·　[爆炸图序号表](Drawings/Explosion.csv)　·　[孔坐标](Drawings/HoleMap.csv)　·　[电机替换与转接板](MOTORS.md)

| 整机尺寸 · A01 | 爆炸装配 · E01 |
|:---:|:---:|
| [![整机正投影和中心距](Media/Overall.png)](Drawings/Assembly.pdf) | [![25 组零部件爆炸图](Media/Exploded.png)](Drawings/Assembly.pdf#page=3) |
| **J1 支承剖面 · S01** | **轴承座加工剖面 · D06** |
| [![底座轴承装配剖面](Media/Bearing.png)](Drawings/Assembly.pdf#page=6) | [![金属件独立剖面](Media/Metal.png)](Drawings/Metal.pdf#page=6) |

| 看什么 | 图纸或数据 | 从哪里读起 |
|---|---|---|
| 固定与装配 | [整机和装配图](Drawings/Assembly.pdf) | 主视、俯视、侧视、台面安装孔、分组拆解 |
| 单件加工 | [23 张三视图](Drawings/R06.pdf) · [14 张金属剖面](Drawings/Metal.pdf) | 用相同零件名找到 [STEP](CAD/Metal) 与 [DXF](Drawings/Views) |
| 孔与配合 | [29 张接口图](Drawings/Interfaces.pdf) · [冷态配合](Drawings/Fits.pdf) | 按接口页 I01–I29 读数，配合 T01–T03 检验 |
| 打印与试装 | [打印包](https://github.com/sun2006-xin/Six-Axis-Robot-Arm/releases/download/v0.6.1/R06.1_Print_Kit.zip) · [试印顺序](TRIAL.md) | 先做试片，底座和臂架塑料件只用于试装 |
| 仿真与线路 | [夹持视频](Media/Contact.mp4) · [供电与控制](Drawings/Wiring.pdf) | 对照成功夹持与滑落，再看配电和通信分支 |

## 第一次打开

| 想做什么 | 从哪里开始 |
|---|---|
| 查看装配 | [整机](CAD/Arm_RB9.step) 含 156 个实体，按相同原点叠加 [九路线束](CAD/Harness_Home.step)。公开模型中的关节采用简化外形 |
| 看懂夹爪 | 对照 [79 mm 张开](CAD/Tool/RB9_79.step) 与 [24 mm 夹取](CAD/Tool/RB9_24.step)。单独的舵机转动中心齿轮，让两根齿条反向滑动，夹指沿两根导杆各走 27.5 mm |
| 试印 | 先做 [试片](CAD/Samples)，再做 [打印件](CAD/Print)。螺纹、轴承柱和齿面要按本机精度调整。底座、臂架和工具盘按金属件设计。[等尺寸塑料样件](CAD/FitOnly) 仅供核对装配 |
| 核对加工条件 | [23 页零件评审图](Drawings/R06.pdf)、[金属件 STEP](CAD/Metal)、[三视图 DXF](Drawings/Views)、[两张板件轮廓](Drawings/Profiles)。公差与基准见 [T01–T03](Drawings/Assembly.pdf#page=9)，加工工艺待签核 |
| 修改或复算 | [重建说明](Source/REBUILD.md)、[仿真记录](Analysis)、[开发记录](开发记录.md)、[贡献说明](CONTRIBUTING.md) |

## 电机配置

| 关节与数量 | 厂家规格 | 电压 | 减速比 | 额定 / 峰值扭矩 N·m | 额定转速 rpm | 额定 / 峰值电流 A | 单重 |
|---|---|---|---|---|---|---|---|
| J1 底座、J2 肩部 ×2 | [AK60-39 V3.0 KV80](https://www.cubemars.com/product/ak60-39-v3-0-kv80-robotic-actuator.html) | 48 V | 39∶1 | 24 / 72 | 70 | 4.5 / 17 | 750 g |
| J3 肘部 ×1 | [AK45-36 V3.0 KV80](https://www.cubemars.com/product/ak45-36-v3-0-kv80-robotic-actuator.html) | 24 V | 36∶1 | 8 / 24 | 40 | 2 / 6.5 | 349 g |
| J4 回转、J5 俯仰、J6 腕转 ×3 | [AK45-10 V3.0 KV75](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html) | 24 V | 10∶1 | 2.5 / 7 | 120 | 1.9 / 5 | 262 g |

电流按厂家参数表列示，AK60-39 另见[数据表](https://img.cubemars.com/products/cubemars-product-parameter/AK60-39-V3.0-datasheets.pdf)。峰值不能持续使用。表中电流不能直接用来确定电源、保险丝或线径。异型模组先核对两端安装面，再检查零位、质心、限位、干涉和热负荷。

夹爪选 [飞特 ST-3215-C018](https://www.feetechrc.com/Data/feetechrc/upload/file/20240507/6385067068652648096680943.pdf#page=4)，12 V 半双工 TTL，45.2×24.7×35 mm，配原厂舵盘。腕部相机按 28×28 mm 安装孔距 UVC 板布局，需核对镜头、尾插和板厚。[安装接口与线路](ASSEMBLY.md) 列出各分支。

[厂家模型与图纸来源](Sources/origin.csv)　·　[六类电机孔位](Analysis/motor_holes.csv)　·　[试配工具盘](CAD/Interface/Optional_68.step)　·　[工具盘孔坐标](CAD/Interface/Optional_68.csv)

### 替换夹爪或电机

[![J3 两端孔圆、销孔和相位](Media/Mounts.png)](Drawings/Assembly.pdf#page=13)

可以沿用臂架设计换电机。先对照 [12 张端面孔位 DXF](Drawings/Mounts) 和 [53 个孔中心](Drawings/Mounts/Mounts.csv)。孔型不同且轴向空间足够时，可用[参数化工具](MOTORS.md)生成两块转接板 STEP 和 DXF 做数字试装。当前实际建模基线为表中三种关节，没有验证其他品牌直接安装。

- 当前评审组合为上述六轴与 RB9。J6 通过 44×36 孔距装 Ø68×10 转接盘。选装盘另含 RB9 的 Ø14 分布圆、20×20 M3 和 Ø40 十字 M4 三种孔组。最窄模型孔间壁厚 2.65 mm，攻牙后需重算。没有验证其他末端直装、定位重复性或承载。
- [ST-3215-C010](https://www.feetechrc.com/Data/feetechrc/upload/file/20240428/6384991403763545451893182.pdf#page=5) 仅作外形替换候选。换电机先核接口图、供电、协议、花键、转角、输出侧零位、限位孔、负载和引线方向，再重跑干涉与动态计算。
- [R04 商用夹爪](https://github.com/sun2006-xin/Six-Axis-Robot-Arm/tree/v0.4.0) 保留为历史版本。R05 的 G5 与历史 RB9 试装留在独立归档，不混入本版。

## 夹爪测试

![100 g 圆柱的夹持与滑落对照](Media/Contact.png)

在相同的给定腕部动作下，每指设为 4 N，摩擦系数 0.35 的 100 g 圆柱被提起约 63 mm 并放下，改为 0.06 后滑落。[192 组成组计算](Analysis/grip.csv) 中有 140 组符合本项目判据。工件可自由运动，夹爪用同步限力滑块等效。结果取决于材料、夹紧力和模型，不能标为真实载重或精度。

在四个目标半径的比较中，选择 170 / 150 mm 的上臂与前臂中心距。265 个运动采样点未发现新增组间干涉。扩大角度后存在碰台和碰底座的姿态。详见 [失败样本、限位及残余干涉](VALIDATION.md)。

## 供电与控制

![配电与通信示意](Media/Wiring.png)

[查看接线拓扑](Drawings/Wiring.pdf)　·　[关节编号与电压](Drawings/Nodes.csv)　·　[布线说明](ASSEMBLY.md)

## 设计来源

臂架、回转支承、末端转接、走线和计算程序由本项目设计。夹爪基于 [Robonine 的开源机构](https://github.com/roboninecom/SO-ARM100-101-102-Parallel-Gripper/tree/42b4e72ffc3777820dc9d307787ade6a4e7b5bab)，本版改了导向、齿条、托架、轴承固定和指垫。公开包不含受再分发限制或授权未确认的电机原始 CAD。硬件适用 [CERN-OHL-P-2.0](LICENSES/CERN-OHL-P-2.0.txt)，项目自编程序和文字适用 [MIT](LICENSE)。请保留 [来源与修改声明](NOTICE.md)。

> **注：图纸，建模等等均由6.3Astra完成，目前没有硬件验证，实际电机选择，机体打印安装请仔细审查，自行修改，以免出现不适配问题**
