# maniplot: Robotic Manipulation Publication Plotting Toolkit & AI Agent Skill

<p align="center">
  <b>Publication-Ready Scientific Visualization for Robotic Manipulation (IEEE ICRA / IROS / RA-L / T-RO, CoRL / RSS & 国内硕博学位论文)</b>
</p>

`maniplot` 是一个专为**机器人操作（Robotic Manipulation）与具身智能（Embodied AI）**打造的轻量级 Python 出版级绘图工具包，同时内置了开箱即用的 **AI Agent Skill（支持 Antigravity / Claude Code / Cursor）**。

它的核心目标是：**彻底终结“每开一个新实验项目，都要重新向 AI Agent 输送一遍画图需求、调字号、调配色、改中文乱码”的苦恼。**

---

## ✨ 核心特性 (Key Features)

1. **一行代码切换顶会/学位论文标准 (`mplt.use_style`)**
   - **`"ieee"`**：严格对标 **ICRA / IROS / RA-L / T-RO** 双栏排版（单栏宽 `3.50 in`、跨双栏宽 `7.16 in`、Times/Liberation Serif + STIX 数学公式、朝内刻度、高对比色盲安全色板）。
   - **`"cn_thesis"`**：面向国内工学硕博学位论文，优先使用宋体或 Noto Serif CJK，数学公式使用 STIX。
   - **`"corl"`**：对标 **CoRL / RSS / Science Robotics** 现代无衬线风格（去上/右边框、Arial/Helvetica + NPG 顶刊配色）。
2. **论文插图导出**
   - 预设设置 `pdf.fonttype = 42` 与 `ps.fonttype = 42`，投稿前请检查最终 PDF 的嵌入字体和版面。
   - `mplt.savefig(fig, path)` 默认紧裁切并导出 PDF 和 600 DPI PNG。传入 `tight=False` 可保持画布尺寸，请为图例和三维轴标题预留边距。
3. **专为机器人操作（Manipulation）封装的 4 大高频原语**
   - `mplt.add_task_phases()`：一键为力位跟踪时序图添加**操作阶段半透明背景色块与顶部标签**（如 *Approach $\rightarrow$ Contact $\rightarrow$ Insertion $\rightarrow$ Release*）。
   - `mplt.plot_ci_curves()`：多随机种子（Multi-seed）强化学习/模仿学习/收敛曲线（均值实线 + $\pm 1\text{ SD} / 95\%\text{ CI}$ 阴影带 + 滑动平滑）。
   - `mplt.plot_benchmark_bars()`：多任务成功率/误差对比分组柱状图（带误差棒、柱顶数值标注、自动加粗高亮 `Ours`）。
   - `mplt.plot_3d_trajectory()`：机械臂末端 3D 空间轨迹 + **6-DoF 姿态局部坐标系（RGB Triads）** + **$XY$ 平面阴影投影**。
4. **原生内置 AI Agent Skill (`skills/maniplot/SKILL.md`)**
   - 软链接至全局配置目录后，你在本机任何项目对 Agent 说一句“把这份 CSV 画出来”，Agent 会自动调用 `maniplot` 生成符合出版规范的图表。

---

## 🖼️ 效果展示 (Showcase Gallery)

### 1. IEEE 单栏标准：柔顺插孔操作（Peg-in-Hole）位姿误差与接触力阶段响应
*(3.50 inches width, Times/STIX typography, inward ticks, task phase shading)*

![IEEE Force & Pose Tracking with Task Phases](examples/gallery/fig1_ieee_force_pose_phases.png)

### 2. IEEE 跨双栏标准：训练收敛曲线、多任务基准测试与 3D 末端轨迹姿态图
*(7.16 inches width, 3-panel layout with Mean ± SD bands, benchmark bars, and 6-DoF RGB frames)*

![IEEE Double-Column Overview](examples/gallery/fig2_ieee_double_overview.png)

三维轨迹默认只保留主网格，二维子图仍可使用次刻度。图中各方法跨子图使用一致的配色。示例数据由[绘图脚本](examples/generate_gallery.py)模拟生成。

`plot_ci_curves` 按每个时间点的有效种子数计算误差带。`std` 表示总体标准差，`sem` 使用样本标准差除以有效样本数的平方根，`ci95` 使用正态近似 ±1.96 SEM。有效样本少于两个时不绘制 SEM 或 CI。

### 3. 国内硕士学位论文标准：双臂协同柔顺控制中英混排对比图
*(中文衬线字体 + STIX 公式，支持外部扰动注释与阶段划分)*

![Chinese Master's Thesis Bimanual Control](examples/gallery/fig3_cn_thesis_bimanual.png)

---

## 🚀 快速安装与挂载（Windows & Linux 双端通用）

[`setup_env.py`](setup_env.py) 为当前 Python 注册源码路径，并为下列 Agent 创建 Skill 链接。已有的同名 Skill 和 `maniplot.pth` 会保留，安装结果见终端输出。只需要 Python 库时，可在仓库根目录执行 `python -m pip install -e .`。

### Linux / macOS（推荐使用 `uv`）
```bash
git clone https://github.com/langxin11/maniplot.git ~/maniplot
uv run ~/maniplot/setup_env.py
# 或者使用系统 Python：python3 ~/maniplot/setup_env.py
```

### Windows (PowerShell / CMD)
```powershell
git clone https://github.com/langxin11/maniplot.git "$HOME\maniplot"
uv run "$HOME\maniplot\setup_env.py"
# 或者使用系统 Python：python "$HOME\maniplot\setup_env.py"
```

### ⚡ 为什么强烈推荐搭配 `uv run` 运行画图脚本？
做机器人实验时，你经常处于纯 C++ 的 **ROS 2 工作空间（`colcon_ws`）**，或是尚未安装 `matplotlib` 的 **Conda `base` 环境**（传统 `python plot.py` 极易报 `ModuleNotFoundError`）。
`maniplot` 的 Agent Skill 原生内置了 **PEP 723 单文件脚本依赖规范（`# /// script`）**：
- Agent 生成任何画图脚本后，会自动通过 **`uv run plot_xxx.py`** 执行；
- `uv` 会按脚本声明准备依赖并复用缓存。Skill 模板从 `~/Workspace/tools/maniplot`、`~/maniplot` 或脚本所在目录查找源码。

> **跨平台（Windows/Linux）与多 Agent（Codex / Claude / Gemini / Cursor）全兼容设计**：
> - **全主流 AI Agent 自动挂载**：运行 `setup_env.py` 会一次性将 `SKILL.md` 自动挂载到：
>   - **OpenAI Codex**：`~/.codex/skills/maniplot`
>   - **Anthropic Claude Code**：`~/.claude/skills/maniplot`
>   - **Google Antigravity / Gemini**：`~/.gemini/config/skills/maniplot`
>   - **通用 Agent Skills 标准（Cursor / Windsurf / OpenCode）**：`~/.agents/skills/maniplot`
> - **字体动态探测**：`mplt.use_style()` 会按预设优先级选择本机字体，中文图请预先安装 SimSun 或 Noto Serif CJK 等中文字体。
> - **Windows 免管理员权限挂载 Skill**：`setup_env.py` 在 Linux 下自动创建软链接（Symlink），在 Windows 下自动使用无需管理员权限的 NTFS 目录联接（`mklink /J`）。
> - **跨端 CSV 编码自动兼容**：提供 `headers, data = mplt.load_csv("log.csv")`，自动兼容 Windows Excel 导出的 `UTF-8-BOM` / `GBK` 与 Linux ROS 2 导出的 `UTF-8`。

---

## 💻 Python API 极简示例 (Quickstart)

```python
import maniplot as mplt
import numpy as np

# 1. 一键激活 IEEE 顶会样式（写中文大论文则改为 "cn_thesis"）
mplt.use_style("ieee")

# 2. 自动按 IEEE 单栏宽度 (3.5 in) 创建上下对齐子图
fig, axes = mplt.subplots(nrows=2, ncols=1, layout="ieee_single", height=3.1, sharex=True)

t = np.linspace(0, 6, 600)
axes[0].plot(t, 20 * np.exp(-1.5 * t), color=mplt.XYZ_COLORS["z"], label="$e_z$")
axes[0].set_ylabel("Pos. Error (mm)")
axes[0].legend(loc="upper right")

axes[1].plot(t, np.where(t > 1.5, 12.0, 0.0), "--", color=mplt.SEMANTIC_COLORS["reference"], label="Desired $F_d$")
axes[1].set_xlabel("Time $t$ (s)")
axes[1].set_ylabel("Force $F_z$ (N)")
axes[1].legend(loc="upper right")

# 3. 一键添加机器人操作阶段背景色块与 (a)(b) 序号
mplt.add_task_phases(axes, [(0.0, 1.5, "Approach"), (1.5, 4.5, "Contact & Insert"), (4.5, 6.0, "Release")])
mplt.add_panel_labels(axes)

# 4. 自动同时导出矢量图 (.pdf) 与 600 DPI 高清图 (.png)
mplt.savefig(fig, "figures/peg_in_hole_tracking", tight=False)
```

在 Notebook 中可用 `with mplt.style_context("ieee"):` 包裹绘图和保存代码，退出后恢复原有 Matplotlib 设置。

在仓库根目录执行 `uv run examples/generate_gallery.py` 重新生成示例，执行 `python -m unittest discover -s tests` 运行回归测试。

---

## 📏 内置论文版面尺寸速查表 (Standard Dimensions)

| Layout Key | 物理宽度 (Width) | 适用期刊 / 会议 / 论文场景 |
| :--- | :--- | :--- |
| `"ieee_single"` | `3.50 in` (`8.89 cm`) | **ICRA, IROS, RA-L, T-RO** 单栏图（最常用） |
| `"ieee_double"` | `7.16 in` (`18.19 cm`) | **ICRA, IROS, RA-L, T-RO** 跨双栏通栏大图 |
| `"thesis_full"` | `5.80 in` (`14.73 cm`) | **国内硕博学位论文** A4 正文通栏标准图 |
| `"thesis_half"` | `2.85 in` (`7.24 cm`) | **国内硕博学位论文** 双图并排单张尺寸 |
| `"corl_single"` | `3.25 in` (`8.25 cm`) | **CoRL, RSS, NeurIPS** 半页宽图 |
| `"corl_double"` | `6.75 in` (`17.15 cm`) | **CoRL, RSS, NeurIPS** 通栏宽图 |

---

## 📄 License

Released under the [MIT License](LICENSE).
