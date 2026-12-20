# R02 复现指南

[首页](../README.md) · [工程假设](../docs/ENGINEERING.md) · [来源与坐标](../docs/ORIGINS.md)

仅看模型可直接导入根目录的 STEP。以下命令在仓库副本中运行，会覆盖同名导出文件。开发时使用 Windows 和 Python 3.11，版本清单记录了生成环境的主要包，未验证其他平台。软件不连接硬件。

## 公开版模型

在根目录的独立环境中运行以下命令。

```sh
python -m pip install -r Design/requirements.txt
cd Design
python design.py .. force
python public.py ..
python robot.py ..
```

第一条建模命令生成结构、螺钉、轴承包络和六个简化电机。中间 BREP 留在当前目录并由 Git 忽略。`force` 会更新 Neutral 中的 STEP。第二条命令按初始角导出整机，同时按零位生成 URDF 所用网格。第三条命令读取网格，重建 URDF 和 home_rad.csv。网格和 STEP 的角度基准不同，请勿将初始角重复应用到整机 STEP。

## 离线计算

先生成 BREP。继续在 Design 目录按需运行。

| 命令 | 输出 |
|---|---|
| `python wire.py ..` 和 `python branches.py ..` | 主干、六条支线，初始姿态路径记录在 Simulation/loom.json |
| `python sim.py .. 384` | 385 个轨迹点及包络碰撞筛查，见 path.csv |
| `python limits.py ..` 和 `python box.py ..` | 宽范围与收窄范围的离散随机抽样 |
| `python loads.py ..` | 载荷估算、200 g 工况和偏心 20 mm 的轨迹力矩 |
| `python outputs.py ..` | BOM、两个 DXF 截面和索引。关键帧表沿用冻结的 SOLIDWORKS 报告，改模型后须另做检查 |
| `python ../Robot/track.py` 和 `python trackcheck.py ..` | 合成跟踪与对应姿态的网格筛查 |
| `python movie.py .. render` | 用当前网格覆盖演示视频，需要 Windows 微软雅黑及可用的 VTK 渲染环境 |

公开版重新渲染会显示简化电机。原始截图、原始视频和 SOLIDWORKS 配合数据是 R02 存档，脚本不会生成原生配合树。碰撞筛查按固定的零件顺序排除部分接口，见 [sim.py](sim.py) 中的 `expected`。改变实例顺序、几何或工具尺寸后需要复查排除项。

## 可选的厂家模型复现

仅在单独的本地副本中进行。先按 [origin.csv](../Sources/origin.csv) 获取三份原厂 STEP，将解压后的文件按 File 列命名并校验 SHA-256，放到 Sources。先运行 `python design.py ..`。将该副本的 Robot/meshes 移至备份目录，避免混入另一套网格，然后依次运行以下命令。

```sh
python split.py ..
python meshes.py ..
python robot.py ..
```

拆分代码依赖原文件的拓扑序号。原厂版本或几何内核变化时逐件检查壳体与输出端。AK60 输出螺孔有派生修改，见[工程报告](../docs/ENGINEERING.md)。详细模型仅供按相应获取条款本地使用。请勿将该副本的衍生网格提交到公开仓库。
