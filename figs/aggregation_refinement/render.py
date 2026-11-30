"""Render the two refinement-depth tables in the GEAR-Nav results workbook."""

from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent


def main():
    energy = np.genfromtxt(HERE / "energy_updates.csv", delimiter=",", names=True)
    distance = np.genfromtxt(HERE / "endpoint_distance.csv", delimiter=",", names=True)
    # Use the same type, strokes and axis treatment as the aggregation-round plot (Fig. 3).
    ink, orange, blue = "#222b32", "#bd4a1d", "#466781"
    plt.rcParams.update({
        "font.family": "STIXGeneral", "font.size": 8, "text.color": ink,
        "axes.labelcolor": ink, "xtick.color": ink, "ytick.color": ink,
        "pdf.fonttype": 42, "svg.fonttype": "none", "svg.hashsalt": "gear-aggregation-refinement",
    })
    fig, (a, b) = plt.subplots(1, 2, figsize=(3.4, 1.55))
    fig.subplots_adjust(left=.092, right=.982, bottom=.22, top=.725, wspace=.32)

    for key, label, color, style, marker in (
        ("gear", "GEAR-Nav", orange, "-", "o"),
        ("initial_only", "Initial-path-only policy", blue, (0, (3, 1.65)), "s"),
    ):
        percent = 100 * energy[f"{key}_lower"] / energy["pairs_per_policy"]
        median = distance[f"{key}_median_m"]
        # Drawing the smaller circles above the open squares keeps coincident steps visible.
        opts = dict(color=color, linestyle=style, linewidth=1.35, marker=marker,
                    markersize=3 if key == "gear" else 3.7,
                    markerfacecolor=color if key == "gear" else "white",
                    markeredgecolor="white" if key == "gear" else color,
                    markeredgewidth=.5, zorder=3 if key == "gear" else 2)
        a.plot(energy["step"], percent, label=label, **opts)
        b.fill_between(distance["step"], distance[f"{key}_q25_m"], distance[f"{key}_q75_m"],
                       color=color, alpha=.15, linewidth=0, zorder=.8)
        b.plot(distance["step"], median, **opts)

    for ax, title, steps in (
        (a, "(a) Updates lowering energy", energy["step"]),
        (b, "(b) Endpoint error (m)", distance["step"]),
    ):
        ax.set_title(title, fontsize=8, pad=3)
        ax.set(xlim=(-.45, 14.45), xticks=steps)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_bounds(0, 14)
        ax.spines["bottom"].set(color="#9ca6ac", linewidth=.5)
        ax.grid(axis="y", color="#dce2e5", linewidth=.45)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=2)
    a.set(ylim=(0, 103), yticks=[0, 25, 50, 75, 100])
    a.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    b.set(ylim=(0, 16), yticks=[0, 4, 8, 12, 16])

    fig.legend(*a.get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(.5, 1.007),
               ncol=2, frameon=False, borderaxespad=0, columnspacing=1.2, handlelength=2)
    fig.supxlabel("Inference refinement step", y=.013, fontsize=9)

    for suffix, metadata in (("pdf", {"CreationDate": None}), ("svg", {"Date": None}), ("png", {})):
        fig.savefig(HERE / f"aggregation_refinement.{suffix}", dpi=320, metadata=metadata)
    plt.close(fig)
    svg = HERE / "aggregation_refinement.svg"
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")


if __name__ == "__main__":
    main()
