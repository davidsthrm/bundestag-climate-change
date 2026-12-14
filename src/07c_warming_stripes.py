"""Warming stripes of the study period: one stripe per year, coloured by the mean global anomaly (GISTEMP).

The signature graphic of the design system "Streifen" (config/design.yaml): README header, viz app header and
the talk's title slide. After Ed Hawkins, #ShowYourStripes (CC BY 4.0); colours and scale from config/design.yaml.

Input:  data/processed/temperature_monthly.csv   (src/04_temperature.py)
Output: results/2_data_understanding/figures/07c_warming_stripes.svg and .png (no axes, no text)
"""
from pathlib import Path

import pandas as pd

import plot_style as ps

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "results" / "2_data_understanding" / "figures"


def main() -> None:
    t = pd.read_csv(ROOT / "data" / "processed" / "temperature_monthly.csv")
    year = t.groupby(t["month"].str[:4].astype(int))["anomaly_global"].mean()
    w, h = 1000, 120
    step = w / len(year)
    rects = "".join(f'<rect x="{i * step:.2f}" y="0" width="{step + 0.5:.2f}" height="{h}" fill="{ps.stripe_color(v)}"/>'
                    for i, v in enumerate(year))
    FIGURES.mkdir(parents=True, exist_ok=True)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" preserveAspectRatio="none">'
           f'<title>Global temperature anomaly per year, {year.index.min()}-{year.index.max()}</title>{rects}</svg>')
    (FIGURES / "07c_warming_stripes.svg").write_text(svg, encoding="utf-8")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(10, 1.2))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.bar(range(len(year)), 1, width=1.02, color=[ps.stripe_color(v) for v in year])
    ax.set_xlim(-0.5, len(year) - 0.5)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.savefig(FIGURES / "07c_warming_stripes.png", dpi=200)
    plt.close(fig)
    print(f"{len(year)} years ({year.index.min()}-{year.index.max()}), anomaly {year.min():+.2f} to {year.max():+.2f} °C")


if __name__ == "__main__":
    main()
