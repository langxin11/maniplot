"""Plot styles, publication layouts, and vector and raster figure export."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple, Union

import matplotlib as mpl
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from cycler import cycler

from .io import load_csv as load_csv  # Keep the original import path.
from .palettes import get_palette

STYLES_DIR = Path(__file__).resolve().parent / "styles"


def _resolve_installed_fonts(candidates: Sequence[str], fallback: str = "DejaVu Serif") -> List[str]:
    """Keep available font families in preset order."""
    available = {f.name for f in fm.fontManager.ttflist}
    resolved = [name for name in candidates if name in available]
    if fallback in available and fallback not in resolved:
        resolved.append(fallback)
    return resolved or [fallback]

# Default canvas widths in inches. Check the target template before export.
FIGURE_WIDTHS: Dict[str, float] = {
    "ieee_single": 3.50,
    "ieee_double": 7.16,
    "corl_single": 3.25,
    "corl_double": 6.75,
    "thesis_full": 5.80,
    "thesis_half": 2.85,
}

GOLDEN_RATIO = 0.61803398875


def get_figsize(
    layout: str = "ieee_single",
    aspect: float = 0.66,
    nrows: int = 1,
    ncols: int = 1,
    height: Optional[float] = None,
) -> Tuple[float, float]:
    """Compute exact publication figure size `(width_in, height_in)` in inches.

    Parameters
    ----------
    layout : str
        One of `'ieee_single'` (3.5 in), `'ieee_double'` (7.16 in),
        `'thesis_full'` (5.8 in), `'thesis_half'` (2.85 in), `'corl_single'`, `'corl_double'`.
    aspect : float
        Height-to-width ratio per subplot panel (default 0.66).
    nrows, ncols : int
        Subplot grid dimensions used to scale total figure height automatically.
    height : float, optional
        Explicit height in inches (overrides aspect calculation).
    """
    if layout not in FIGURE_WIDTHS:
        valid = ", ".join(sorted(FIGURE_WIDTHS.keys()))
        raise ValueError(f"Unknown layout '{layout}'. Valid options: {valid}")
    width = FIGURE_WIDTHS[layout]
    if height is not None:
        return (width, float(height))
    panel_width = width / max(1, ncols)
    computed_height = panel_width * aspect * max(1, nrows)
    # Limit the computed height to 1.65–9 inches.
    computed_height = max(1.65, min(computed_height, 9.0))
    return (round(width, 2), round(computed_height, 2))


def use_style(
    preset: str = "ieee",
    palette: Optional[str] = None,
    layout: Optional[str] = None,
    font_scale: float = 1.0,
) -> None:
    """Activate a publication plotting style preset globally.

    Parameters
    ----------
    preset : str
        `'ieee'` (serif), `'cn_thesis'` (Chinese serif), or `'corl'` (sans-serif).
    palette : str, optional
        Override color palette (`'ieee'`, `'cn_thesis'`, `'npg'`, `'aaas'`).
    layout : str, optional
        Override default figure width layout (`'ieee_single'`, `'ieee_double'`, `'thesis_full'`, etc.).
    font_scale : float
        Scale the base font size, titles, axis labels, tick labels and legend text.
    """
    aliases = {
        "icra": "ieee", "iros": "ieee", "ral": "ieee", "tro": "ieee",
        "thesis": "cn_thesis", "rss": "corl", "nature": "corl",
    }
    key = preset.lower().strip()
    key = aliases.get(key, key)
    if key not in ("ieee", "cn_thesis", "corl"):
        raise ValueError(f"Unknown preset '{preset}'. Choose from: ieee, cn_thesis, corl")

    plt.style.use(str(STYLES_DIR / f"{key}.mplstyle"))

    families = ("serif", "sans-serif") if key == "cn_thesis" else mpl.rcParams["font.family"]
    for family in families:
        param = f"font.{family}"
        fallback = "DejaVu Serif" if family == "serif" else "DejaVu Sans"
        mpl.rcParams[param] = _resolve_installed_fonts(mpl.rcParams[param], fallback)

    # Apply palette override if specified
    if palette is not None:
        colors = get_palette(palette)
        mpl.rcParams["axes.prop_cycle"] = cycler(color=colors)

    # Apply default layout size if specified
    if layout is not None:
        mpl.rcParams["figure.figsize"] = list(get_figsize(layout=layout))

    # Scale font sizes if requested
    if abs(font_scale - 1.0) > 1e-3:
        for param in (
            "font.size",
            "axes.titlesize",
            "axes.labelsize",
            "xtick.labelsize",
            "ytick.labelsize",
            "legend.fontsize",
            "figure.titlesize",
        ):
            base = float(mpl.rcParams[param])
            mpl.rcParams[param] = round(base * font_scale, 2)


@contextmanager
def style_context(preset: str = "ieee", **kwargs):
    """Apply use_style() temporarily and restore the caller's Matplotlib settings."""
    with mpl.rc_context():
        use_style(preset, **kwargs)
        yield


def subplots(
    nrows: int = 1,
    ncols: int = 1,
    layout: Optional[str] = None,
    aspect: float = 0.62,
    height: Optional[float] = None,
    sharex: Union[bool, str] = False,
    sharey: Union[bool, str] = False,
    constrained_layout: bool = True,
    **kwargs,
):
    """Create Matplotlib subplots using a preset layout or a custom size.

    An explicit `figsize=(width, height)` in inches overrides the layout,
    aspect ratio and computed height.
    """
    if "figsize" not in kwargs:
        if layout is None:
            width = mpl.rcParams["figure.figsize"][0]
            layout = next((key for key, w in FIGURE_WIDTHS.items() if w == width), "ieee_single")
            if ncols > 1 and layout in ("ieee_single", "corl_single"):
                layout = layout.replace("_single", "_double")
        kwargs["figsize"] = get_figsize(
            layout=layout, aspect=aspect, nrows=nrows, ncols=ncols, height=height
        )
    return plt.subplots(
        nrows=nrows,
        ncols=ncols,
        sharex=sharex,
        sharey=sharey,
        constrained_layout=constrained_layout,
        **kwargs,
    )


def add_panel_labels(
    axes: Iterable[mpl.axes.Axes],
    labels: Optional[Sequence[str]] = None,
    loc: Tuple[float, float] = (-0.14, 1.05),
    fontsize: Optional[float] = None,
    fontweight: str = "bold",
) -> None:
    """Add standardized `(a)`, `(b)`, `(c)` subfigure labels to an array of axes."""
    ax_list = list(axes.flat) if hasattr(axes, "flat") else list(axes)
    if labels is None:
        labels = [f"({chr(ord('a') + i)})" for i in range(len(ax_list))]
    size = fontsize or (float(mpl.rcParams["axes.titlesize"]) + 0.5)
    for ax, label in zip(ax_list, labels):
        draw_text = ax.text2D if ax.name == "3d" else ax.text
        draw_text(
            loc[0],
            loc[1],
            label,
            transform=ax.transAxes,
            fontsize=size,
            fontweight=fontweight,
            va="bottom",
            ha="right",
        )


def savefig(
    fig: mpl.figure.Figure,
    path: Union[str, Path],
    formats: Sequence[str] = ("pdf", "png"),
    dpi: int = 600,
    *,
    tight: bool = True,
) -> Sequence[Path]:
    """Save a figure in the requested formats, defaulting to PDF and 600 dpi PNG.

    Pass `formats` to select other formats supported by the Matplotlib
    backend, e.g. `formats=("svg",)`. Use `dpi` to set the PNG resolution.

    Set tight=False to preserve the physical canvas size. Keep all artists
    inside the canvas in this mode, including 3D labels and external legends.
    """
    base = Path(path)
    if base.suffix.lower() in (".png", ".pdf", ".svg", ".eps"):
        base = base.with_suffix("")
    base.parent.mkdir(parents=True, exist_ok=True)

    saved_paths = []
    # bbox_inches=None alone would still inherit savefig.bbox from the preset.
    with mpl.rc_context({"savefig.bbox": "tight" if tight else None}):
        for fmt in formats:
            ext = fmt.lstrip(".").lower()
            out_path = base.with_name(f"{base.name}.{ext}")
            fig.savefig(
                out_path,
                format=ext,
                dpi=dpi if ext in ("png", "jpg", "jpeg", "tif", "tiff") else None,
                pad_inches=0.06,
                facecolor="white",
                edgecolor="none",
            )
            saved_paths.append(out_path)
    return saved_paths
