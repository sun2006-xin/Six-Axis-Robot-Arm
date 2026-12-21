# 六轴机械臂

**开源机械臂 · R06.1 数字样机**　六个 CubeMars 关节，一套 Robonine RB9 平行夹爪，一块随腕运动的 USB 相机。项目提供机械模型、试印件、装配顺序、孔位与线束数据，以及能复现夹持和滑落的离线仿真。

[下载 R06.1](https://github.com/sun2006-xin/Six-Axis-Robot-Arm/releases/tag/v0.6.1)　·　[整机 STEP](CAD/Arm_RB9.step)　·　[夹持视频](Media/Contact.mp4)　·　[装配教程](ASSEMBLY.md)　·　[物料表](BOM.csv)　·　[工程评审](VALIDATION.md)

![SOLIDWORKS 中的 R06 六轴机械臂](Media/Assembly.png)

> **本版可用于数字试装、试片与仿真，暂缓整机下单。** AK60-39 输出孔深存在图模差异。舵机自攻钉、轴承配合、限位强度、实际线材和断电防坠仍需复核。没有实物、通电或带载验收。所有 CSV 都是离线数据。

## 图纸与装配

[试印顺序与装配避错](TRIAL.md)　·　[孔位图 29 页](Drawings/Interfaces.pdf)　·　[试装公差](Drawings/Fits.pdf)　·　[逐孔坐标](Drawings/HoleMap.csv)　·　[切片记录](Analysis/slicing.csv)

图纸按零件名索引。先用试片确认打印补偿，再试夹指与齿条。J1 外压盖五个孔不等分，五颗沉头螺钉在压盖套入前预置。公差为常温、无载的试装目标，按配对件实测选配。

## 第一次打开

| 想做什么 | 从哪里开始 |
|---|---|
| 查看装配 | [整机](CAD/Arm_RB9.step) 含 156 个实体，按相同原点叠加 [九路线束](CAD/Harness_Home.step)。公开模型中的关节采用简化外形 |
| 看懂夹爪 | 对照 [79 mm 张开](CAD/Tool/RB9_79.step) 与 [24 mm 夹取](CAD/Tool/RB9_24.step)。单独的舵机转动中心齿轮，让两根齿条反向滑动，夹指沿两根导杆各走 27.5 mm |
| 试印 | 先做 [试片](CAD/Samples)，再做 [打印件](CAD/Print)。螺纹、轴承柱和齿面要按本机精度调整。底座、臂架和工具盘按金属件设计。[等尺寸塑料样件](CAD/FitOnly) 仅供核对装配 |
| 核对加工条件 | [23 页零件评审图](Drawings/R06.pdf)、[金属件 STEP](CAD/Metal)、[三视图 DXF](Drawings/Views)、[两张板件轮廓](Drawings/Profiles)。图纸尚缺完整公差和工艺签核 |
| 修改或复算 | [重建说明](Source/REBUILD.md)、[仿真记录](Analysis)、[开发记录](开发记录.md)、[贡献说明](CONTRIBUTING.md) |

## 电机配置

| 关节与数量 | 厂家规格 | 电压 | 减速比 | 额定 / 峰值扭矩 N·m | 额定转速 rpm | 额定 / 峰值电流 A | 单重 |
|---|---|---|---|---|---|---|---|
| J1 底座、J2 肩部 ×2 | [AK60-39 V3.0 KV80](https://www.cubemars.com/product/ak60-39-v3-0-kv80-robotic-actuator.html) | 48 V | 39∶1 | 24 / 72 | 70 | 4.5 / 17 | 750 g |
| J3 肘部 ×1 | [AK45-36 V3.0 KV80](https://www.cubemars.com/product/ak45-36-v3-0-kv80-robotic-actuator.html) | 24 V | 36∶1 | 8 / 24 | 40 | 2 / 6.5 | 349 g |
| J4 回转、J5 俯仰、J6 腕转 ×3 | [AK45-10 V3.0 KV75](https://www.cubemars.com/product/ak45-10-v3-0-kv75-robotic-actuator.html) | 24 V | 10∶1 | 2.5 / 7 | 120 | 1.9 / 5 | 262 g |

电流按厂家参数表列示，AK60-39 另见[数据表](https://img.cubemars.com/products/cubemars-product-parameter/AK60-39-V3.0-datasheets.pdf)。峰值不能持续使用。表中电流不能直接用来确定电源、保险丝或线径。更换任何模组都要重做转接件、零位、质心、干涉和热负荷评估。

夹爪选 [飞特 ST-3215-C018](https://www.feetechrc.com/Data/feetechrc/upload/file/20240507/6385067068652648096680943.pdf#page=4)，12 V 半双工 TTL，45.2×24.7×35 mm，配原厂舵盘。腕部相机按 28×28 mm 安装孔距 UVC 板布局，需核对镜头、尾插和板厚。[安装接口与线路](ASSEMBLY.md) 列出各分支。

[厂家模型与图纸来源](Sources/origin.csv)　·　[六类电机孔位](Analysis/motor_holes.csv)　·　[试配工具盘](CAD/Interface/Optional_68.step)　·　[工具盘孔坐标](CAD/Interface/Optional_68.csv)

### 替换夹爪或电机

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
