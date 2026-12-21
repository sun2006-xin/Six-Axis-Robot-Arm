# 在独立目录重建 R06

在 Windows x64、Python 3.11.9 下生成，图册与视频使用系统的微软雅黑字体。进入项目根目录，目标目录必须尚未存在。脚本只读 Source，向新建目录写模型、分析与日志。准备足够的磁盘空间，完整扫描会持续数分钟。原始 STEP 较大，请使用完整下载包。

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r Source/requirements.txt
.\.venv\Scripts\python.exe Source/rebuild.py build/review --simulation
~~~

- 省略 --simulation 会生成公开几何、样板、图册、齿轮间隙、孔位、线束、臂长和敏感性分析。改用 --video 可另渲染接触对照，需要可用的 VTK/OpenGL 环境。
- 先从固定的上游 STEP 拆分实体，按 STL 重建导向和齿条，再用 arm、stops 与 adapt 生成本体和变换。若替换 STEP，必须重查 40 个实体的序号与坐标。gearfit 在 interface 之前生成误差表所需的最小间距。views 补齐齿轮与垫片模型，随后 draw 输出图纸。
- physics 的完整扫描包含四组对照、192 个参数组合、两组额外步长。loads 与 contactcheck 分别计算六轴力矩和工件相对于夹爪的距离。stopcheck 包括取放检查。space 后运行 guard。修改几何后应重新构建，避免复用旧凸包。分析单位见 [验证记录](../VALIDATION.md)。
- 预期模型表 60 行，gear 401 行，screen 265 行，space 2048 行，grip 198 行，object_clearance 4480 行。表头另计。检查每个阶段对应的日志。不同内核和求解器版本会影响结果，STEP、DXF 和 PDF 也包含时间戳。
- CAD 为中性数据。原生 SOLIDWORKS 配合、专有电机详细装配、截图以及 Analysis/SW 报告是单独操作的结果，不由此脚本生成。只分发 [厂商下载索引](../Sources/origin.csv)、自建电机包络及按上游许可复用的夹爪源文件。

## R06.1 试印复查

- printprep 最后按单件 STEP 输出 23 份定向 STL。holemap、fits、access 独立生成接口页、选配表和工具通道记录。wiring 输出供电拓扑 PDF 和节点表。图像预览是 PDF 首页渲染。
- 切片是可选的离线验证。进入刚生成的新目录，使用上述 Python 解释器执行以下命令，参数替换为本机 PrusaSlicer 2.9.8 控制台版的实际路径。临时 G-code 只供校验。结果在 Analysis/slicing.csv 中。请另行看支撑预览。启用 Python 优化选项会跳过断言，请使用默认解释器设置。

~~~powershell
python Source/slicecheck.py "C:/path/to/prusa-slicer-console.exe"
~~~

## R06.2 工程图

从带 CAD 与 Drawings 的仓库根目录执行。Windows 字体需包含微软雅黑及粗体。以下步骤重新输出图册及预览，建议在独立副本中进行。PyMuPDF 用于合并与回读 PDF，单独安装。请使用未经修改的 R06.1 几何基线。爆炸组、图注、姿态还原和剖面位置绑定该版实体顺序，改变几何时须重新核对，不能仅刷新预览。

~~~powershell
python -m pip install PyMuPDF
foreach ($mode in 'details','guides','front','top','side','iso','explode','metal') {
    python Source/atlas_geometry.py build/atlas $mode
    if ($LASTEXITCODE -ne 0) { throw $mode }
}
python Source/atlas.py build/atlas build
python Source/motor_mount.py charts
python Source/check_atlas.py build/R06.2_Drawings.pdf
python Source/sheet_transfer.py build/R06.2_Drawings.pdf build/sheets
~~~

最后一步仅用于生成按纸面比例传递的 DXF，不能按 1:1 下料。在 SOLIDWORKS 2025 中将 Model 布局导入 A3 工程图，单位为毫米，纸面导入比例 1:1。移除空白模板页并关闭重复图框，按页保存 SLDDRW，逐页重开。导入文字和线条与三维模型无关联，虚线与填充以原始 PDF 为准。只需要修改孔位时直接用 Drawings/Mounts 下的毫米 DXF。
