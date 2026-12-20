"""Matplotlib helpers. The caller retains the original data and plotting code."""

from pathlib import Path

from .palette import choose_palette


def plot_style(
    font=None,
    *,
    content="分组柱",
    sections=5,
    scheme="auto",
    tone="deep",
    scale="categorical",
):
    import matplotlib as mpl
    from cycler import cycler

    plan = choose_palette(content, sections, scheme=scheme, tone=tone, scale=scale)
    colors = [
        z["stroke" if scale == "categorical" else "accent"] for z in plan["zones"]
    ]
    return mpl.rc_context(
        {
            "axes.prop_cycle": cycler(color=colors),
            "font.family": font or "DejaVu Sans",
            "font.size": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "pdf.fonttype": 42,
            "svg.fonttype": "none",
            "axes.labelcolor": "#252747",
            "lines.linewidth": 1.6,
        }
    )


def save_plot(fig, stem, formats=("png", "svg", "pdf"), dpi=300):
    paths = [Path(f"{stem}.{fmt}") for fmt in formats]
    for path in paths:
        if path.exists():
            raise FileExistsError(path)
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=dpi, facecolor="white")
    return paths
