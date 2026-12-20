<h1 align="center">maniplot</h1>

<p align="center">
  <b>Scientific Plotting for Robotics</b><br>
  IEEE 单栏与双栏 · CoRL / RSS · 中文学位论文
</p>

`maniplot` 是基于 NumPy 和 Matplotlib 的**机器人科研绘图工具包**，提供统一的配色、字体、论文排版预设及高质量图像导出功能，可灵活绘制各类科研图表。下方以力位跟踪、三维轨迹、学习曲线和任务对比等典型场景展示绘图效果。可选的 [Agent Skill](skills/maniplot/SKILL.md) 让不同项目复用同一套绘图规范。

---

## 🖼️ 效果展示

以下三组图均使用模拟数据。可查看[完整绘图脚本](examples/generate_gallery.py)，或打开各图的矢量 PDF 检查排版细节。

### 1. IEEE 单栏 · 柔顺插孔的位置误差与接触力

*3.50 in · 共享时间轴 · 操作阶段着色 · 接触力跟踪* · [查看 PDF](examples/gallery/fig1_ieee_force_pose_phases.pdf)

<p align="center">
  <img src="examples/gallery/fig1_ieee_force_pose_phases.png" width="480" alt="插孔操作中三个方向的位置误差与接触力跟踪曲线">
</p>

### 2. IEEE 跨双栏 · 学习曲线、任务对比与三维末端轨迹

*7.16 in · 均值与标准差 · 分组柱状图 · 末端姿态与 XY 投影* · [查看 PDF](examples/gallery/fig2_ieee_double_overview.pdf)

![学习曲线、任务成功率和末端轨迹](examples/gallery/fig2_ieee_double_overview.png)

### 3. 中文学位论文 · 双臂同步误差与夹持内力

*5.80 in · 中文衬线字体与 STIX 公式 · 外部扰动标注 · 操作阶段划分* · [查看 PDF](examples/gallery/fig3_cn_thesis_bimanual.pdf)

![双臂同步误差与夹持内力](examples/gallery/fig3_cn_thesis_bimanual.png)

---

## 🚀 安装

推荐使用 [uv](https://docs.astral.sh/uv/) 或 [pixi](https://pixi.sh/) 等工具管理环境，避免污染系统 Python。可编辑安装后，修改源码即可生效。

```bash
git clone https://github.com/langxin11/maniplot.git
cd maniplot

# 使用 uv（推荐）
uv venv
uv pip install -e .

# 或在已激活的虚拟环境中使用 pip
python -m pip install -e .
```

如果要在已有的 `uv` 或 `pixi` 实验项目中引入本地源码，可在该项目目录运行：

```bash
uv add --editable /path/to/maniplot
# 或在 pixi 项目中：
pixi add --pypi maniplot --path /path/to/maniplot --editable
```

## 💻 快速开始

```python
import maniplot as mplt
import numpy as np

t = np.linspace(0, 5, 500)
force = 12 * (1 - np.exp(-4 * np.maximum(t - 1, 0)))

mplt.use_style("ieee")
fig, ax = mplt.subplots(layout="ieee_single")
ax.plot(t, force, color=mplt.XYZ_COLORS["z"])
ax.set(xlabel="Time $t$ (s)", ylabel="Force $F_z$ (N)", ylim=(-1, 16))
mplt.add_task_phases(ax, [(0, 1, "Approach"), (1, 5, "Contact")])
mplt.savefig(fig, "figures/contact", tight=False)
```

默认导出 PDF 和 600 dpi PNG。`tight=False` 保留画布尺寸，省略时按内容裁切。Notebook 中可用 `with mplt.style_context("ieee"):` 临时应用样式。

## 📏 排版预设

| 样式 | 字体 | 布局与默认宽度 |
| --- | --- | --- |
| `ieee` | 衬线字体、STIX 公式 | `ieee_single` 3.50 in · `ieee_double` 7.16 in |
| `corl` | 无衬线字体 | `corl_single` 3.25 in · `corl_double` 6.75 in |
| `cn_thesis` | 中文衬线字体、STIX 公式 | `thesis_half` 2.85 in · `thesis_full` 5.80 in |

中文图建议安装 SimSun 或 Noto Serif CJK。投稿前请按目标模板核对图宽、字体和边距。

## 📊 实验数据与绘图

用 `headers, data = mplt.load_csv("log.csv")` 读取数值列。默认尝试 UTF-8（含 BOM）和 GBK，其他编码可用 `encodings=("latin1",)` 等显式指定。空值和非数值单元格会转为 `NaN`。

| 函数 | 用途 |
| --- | --- |
| `add_task_phases` | 在时序图上标注接近、接触、插入等阶段 |
| `add_panel_labels` | 为多子图添加 `(a)`、`(b)` 等序号（支持三维子图） |
| `plot_3d_trajectory` | 绘制末端轨迹、姿态坐标系和 XY 投影，默认只保留主网格 |
| `plot_ci_curves` | 绘制多次实验的均值和误差带 |
| `plot_benchmark_bars` | 绘制分组柱状图，用 `highlight_method` 指定高亮方法 |

`plot_ci_curves` 的误差带按各时刻的有效样本计算：`std` 为总体标准差，`sem` 为样本标准误，`ci95` 使用正态近似（均值 ± 1.96 SEM）；少于两个有效样本时不绘制 SEM 或 CI。其余公开接口（含配色常量 `XYZ_COLORS`、`SEMANTIC_COLORS` 等）见 [`maniplot/__init__.py`](maniplot/__init__.py)。

## 🤖 Agent Skill（可选）

在仓库根目录运行脚本安装 Skill（默认链接到 `~/.agents/skills/maniplot`）：

```bash
python setup_env.py
# 若工具使用专用目录，可用 --skills-dir 指定，例如：
python setup_env.py --skills-dir ~/.claude/skills
```

该脚本**仅安装 Skill，不安装 Python 包**；请先按上方步骤安装 `maniplot`，或在默认链接下配合 `uv run` 运行 Skill 模板脚本。已有同名条目会保留；无法创建软链接时会复制目录，后续需手动更新副本。

> 从早期版本升级时，脚本会保留已有的 `.pth` 和链接。若旧版 `maniplot.pth` 指向另一份源码，可运行 `python -c "import maniplot; print(maniplot.__file__)"` 核对实际导入路径。

## 🛠️ 开发

在仓库根目录激活环境后，运行回归测试或重新生成[全部示例图](examples/gallery)：

```bash
python -m unittest discover -s tests
python examples/generate_gallery.py
```

未安装到本地环境时，也可以直接执行 `uv run examples/generate_gallery.py` 生成示例图。

[MIT License](LICENSE)
