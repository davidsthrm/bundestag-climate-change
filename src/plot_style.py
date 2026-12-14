"""Shared figure style "Streifen" (config/design.yaml) for every script that draws a figure.

    import plot_style as ps
    ps.apply()                    # fonts, colours and axes for matplotlib
    ps.C["bundestag"]             # light-mode colour of a data concept
"""
from pathlib import Path

import matplotlib
import matplotlib.font_manager as fm
import yaml

ROOT = Path(__file__).resolve().parents[1]
D = yaml.safe_load((ROOT / "config" / "design.yaml").read_text(encoding="utf-8"))
L = D["light"]
C = {k: v[0] for k, v in D["series"].items()}
STANCE = {k: v[0] for k, v in D["stance"].items()}
PARTY = D["party"]


def apply() -> None:
    """Set matplotlib defaults: first installed font of the list, quiet axes, ink and grid from the tokens."""
    installed = {f.name for f in fm.fontManager.ttflist}
    family = [f for f in D["font"]["sans"] if f in installed] or ["DejaVu Sans"]
    s = D["font"]["sizes"]
    matplotlib.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": family,
        "font.size": s["label"], "axes.titlesize": s["title"], "axes.titlelocation": "left",
        "axes.titleweight": "semibold", "axes.labelsize": s["label"],
        "xtick.labelsize": s["caption"], "ytick.labelsize": s["caption"], "legend.fontsize": s["caption"],
        "text.color": L["ink"], "axes.labelcolor": L["ink"], "axes.edgecolor": L["axis"],
        "xtick.color": L["ink_2"], "ytick.color": L["ink_2"],
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": False, "grid.color": L["grid"], "grid.linewidth": 0.8,
        "axes.facecolor": L["surface"], "figure.facecolor": L["page"], "savefig.facecolor": L["page"],
        "axes.prop_cycle": matplotlib.cycler(color=[C["bundestag"], C["trends"], C["temperature"], C["disasters"]]),
        "lines.linewidth": 1.6, "legend.frameon": False,
        "pdf.fonttype": 42, "ps.fonttype": 42,  # embed the font as TrueType in PDF figures
    })


def stripe_color(value: float) -> str:
    """Warming-stripe colour of a global temperature anomaly (°C)."""
    lo, hi = D["stripes"]["range"]
    cols = D["stripes"]["colors"]
    k = int((min(max(value, lo), hi) - lo) / (hi - lo) * (len(cols) - 1))
    return cols[k]
