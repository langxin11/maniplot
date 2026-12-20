---
name: maniplot
description: Create and review publication-quality scientific figures for robotics research using NumPy and Matplotlib, with consistent styling, color palettes, typography, figure layouts and high-resolution export for papers and theses.
---

# maniplot

Keep the script with the figures. Use `uv run plot.py` for a linked checkout or `python plot.py` in an environment with maniplot installed.

```python
#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = ["matplotlib>=3.5", "numpy>=1.20"]
# ///
import sys
from pathlib import Path

_home = Path.home()
for _candidate in (
    (_home / ".agents/skills/maniplot").resolve().parent.parent,
    _home / "Workspace/tools/maniplot",
    _home / "maniplot",
    Path(__file__).resolve().parent,
):
    if (_candidate / "maniplot" / "__init__.py").is_file():
        sys.path.insert(0, str(_candidate))
        break

import maniplot as mplt
import matplotlib.pyplot as plt
import numpy as np
```

## Plot

Choose the visualization that best communicates the data and research objective. Use native Matplotlib APIs freely alongside maniplot's styling, layout and export utilities. The built-in plotting helpers are optional tools for common robotics scenarios.

Adapt the following defaults to the user's requirements, the target publication and the data.

- Choose a style to match the template, e.g. `mplt.use_style("ieee")` for IEEE, `"cn_thesis"` for Chinese theses or `"corl"` for CoRL/RSS. Use `with mplt.style_context(...):` to isolate settings.
- Choose a preset width with `mplt.subplots(layout="ieee_single")` or set a custom size in inches with `mplt.subplots(figsize=(6, 4))`. Preset widths in inches are `ieee_single` 3.50, `ieee_double` 7.16, `thesis_full` 5.80, `thesis_half` 2.85, `corl_single` 3.25 and `corl_double` 6.75.
- `headers, data = mplt.load_csv(path)` reads numeric CSV columns. It tries UTF-8 with or without BOM, then GBK. Pass `encodings` for other text encodings. Load other file formats separately. Check units, timestamps and missing values. Label physical quantities with symbols and units, e.g. `Force $F_z$ (N)`.
- Prefer white backgrounds and consistent colors across panels. For Cartesian components, use `mplt.XYZ_COLORS`. When plotting reference signals or limits, consider dashed lines in `mplt.SEMANTIC_COLORS["reference"]` or `mplt.SEMANTIC_COLORS["limit"]`, respectively.
- Optional helpers include `add_task_phases` for shaded intervals and `plot_benchmark_bars` for grouped bars. For metrics other than success rate, adjust `ylabel`, `ylim` and `value_fmt` as needed.
- `plot_ci_curves` accepts a single series or repeated runs sampled at common x values. When showing bands, report the sample count and whether they represent SD, SEM or a 95% CI.
- For `plot_3d_trajectory`, use a 3D axis, `(N, 3)` points and optional `(N, 3, 3)` rotations for the first trajectory. This helper keeps only major gridlines. Choose grids for other plots according to readability.
- For multi-panel figures, label panels once with `mplt.add_panel_labels(axes)` or numbered titles. By default, `mplt.savefig(fig, path)` exports PDF and 600 dpi PNG. Customize `formats` and `dpi` as needed. Use `tight=False` for strict canvas dimensions.
- Before delivery, [check the output](references/checklist.md) and visually inspect the exported figure.
