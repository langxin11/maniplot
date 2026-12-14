---
name: maniplot
description: Plot robotic manipulation experiments, CSV/JSON/NPZ/ROS logs, controller and learning results for IEEE, CoRL/RSS or Chinese theses. Use for figure creation, review and refinement.
---

# maniplot

Use `maniplot` as `mplt`. Prefer `uv run plot.py` for standalone scripts, or Python with dependencies installed. Keep the script with the figures.

```python
#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = [
#     "matplotlib>=3.7.0",
#     "numpy>=1.22.0",
# ]
# ///
import sys
from pathlib import Path

for _candidate in (
    Path.home() / "Workspace" / "tools" / "maniplot",
    Path.home() / "maniplot",
    Path(__file__).resolve().parent,
):
    if (_candidate / "maniplot" / "__init__.py").exists() and str(_candidate) not in sys.path:
        sys.path.insert(0, str(_candidate))

import maniplot as mplt
import matplotlib.pyplot as plt
import numpy as np
```

## Plot

- Call `mplt.use_style("ieee")` for English, `"cn_thesis"` for Chinese, `"corl"` for CoRL/RSS. Use `with mplt.style_context(...):` to isolate settings.
- `fig, ax = mplt.subplots(layout="ieee_single")`. Layouts in inches: `ieee_single` 3.50, `ieee_double` 7.16, `thesis_full` 5.80, `thesis_half` 2.85, `corl_single` 3.25, `corl_double` 6.75.
- `headers, data = mplt.load_csv(path)` handles BOM and GBK. Check units, timestamps and missing values. Label axes with quantities, symbols and units, e.g. `Force $F_z$ (N)`.
- Use white backgrounds, `mplt.XYZ_COLORS` for x/y/z, dashed `mplt.SEMANTIC_COLORS["reference"]` and red dashed limits. Keep method colors consistent across panels.
- Use `add_task_phases`, `plot_ci_curves` (seeds × steps, state SD/SEM/95% CI), or `plot_benchmark_bars`. For `plot_3d_trajectory` use a 3D axis, (N, 3) points and optional (N, 3, 3) rotations. Keep only major grids. Check a helper’s docstring as needed.
- Label panels once with `mplt.add_panel_labels(axes)` or numbered titles. Export PDF and 600 dpi PNG via `mplt.savefig(fig, path)`. Use `tight=False` for strict canvas dimensions.
- Before delivery, [check the output](references/checklist.md) and visually inspect the PNG.
