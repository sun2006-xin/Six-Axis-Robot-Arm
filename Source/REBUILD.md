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
