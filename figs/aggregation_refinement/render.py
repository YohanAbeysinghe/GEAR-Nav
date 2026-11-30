"""Render the two refinement-depth tables in the GEAR-Nav results workbook."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from figure_style import FONT, INK, MUTED, TEASER_STAGE_COLORS
import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt


def main():
    energy = np.genfromtxt(HERE / "energy_updates.csv", delimiter=",", names=True)
    distance = np.genfromtxt(HERE / "endpoint_distance.csv", delimiter=",", names=True)
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": [FONT, "STIXGeneral", "Liberation Serif"],
        "font.size": 9,
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#9CA3AA",
        "axes.linewidth": .65,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "svg.fonttype": "none",
        "svg.hashsalt": "gear-aggregation-refinement",
        "pdf.fonttype": 42,
    })
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.15, 3.23))
    fig.subplots_adjust(left=.088, right=.975, bottom=.155, top=.635, wspace=.34)
    fig.text(.015, .973, "Effect of intermediate-path supervision across refinement steps",
             fontsize=13.3, fontweight="bold", va="top")

    control = {"color": "#485E76", "linestyle": (0, (4, 2)), "marker": "s",
               "markerfacecolor": "white", "markersize": 5.0}
    full = {"color": TEASER_STAGE_COLORS["refined"], "linestyle": "-", "marker": "o",
            "markeredgecolor": "white", "markersize": 4.3}
    handles = {}
    for key, label, style in (("initial_only", "Initial-path-only policy", control),
                              ("gear", "GEAR-Nav", full)):
        percent = 100 * energy[f"{key}_lower"] / energy["pairs_per_policy"]
        median = distance[f"{key}_median_m"]
        opts = dict(linewidth=1.65, markeredgewidth=.9, **style)
        handles[key], = a.plot(energy["step"], percent, label=label, **opts)
        b.fill_between(distance["step"], distance[f"{key}_q25_m"], distance[f"{key}_q75_m"],
                       color=style["color"], alpha=.13, linewidth=0, zorder=.8)
        b.plot(distance["step"], median, **opts)
        for ax, step, value, formatted in (
            (a, energy["step"][-1], percent[-1], f"{percent[-1]:.1f}%"),
            (b, distance["step"][-1], median[-1], f"{median[-1]:.2f} m"),
        ):
            ax.annotate(formatted, (step, value), xytext=(5, 0), textcoords="offset points",
                        color=style["color"], va="center", fontsize=8.6, fontweight="bold")

    for ax, title, subtitle, steps in (
        (a, "A   One-step correction", "Both policies update the same path.", energy["step"]),
        (b, "B   Goal progress", "Each policy refines its own path.", distance["step"]),
    ):
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold", y=1.17, pad=0)
        ax.text(0, 1.065, subtitle, transform=ax.transAxes, fontsize=9, color=MUTED)
        ax.set(xlim=(-.35, 17.05), xticks=steps, xlabel="Inference refinement step")
        ax.spines["bottom"].set_bounds(0, 14)
        ax.grid(axis="y", color="#E0E3E6", linewidth=.55)
        ax.set_axisbelow(True)
        ax.tick_params(length=2.6, width=.6, pad=3)
        ax.xaxis.labelpad = 4
    a.set(ylim=(0, 102), yticks=[0, 25, 50, 75, 100], ylabel="Updates lowering energy (%)")
    b.set(ylim=(0, 16), yticks=[0, 4, 8, 12, 16], ylabel="Median endpoint error (m)")
    a.spines["left"].set_bounds(0, 100)

    fig.legend(handles=[handles["gear"], handles["initial_only"]], loc="upper left",
               bbox_to_anchor=(.015, .889), ncol=2, frameon=False, borderaxespad=0,
               handlelength=2.3, columnspacing=1.65, handletextpad=.5)
    fig.text(.547, .853, "Shading in B spans the 25th–75th percentiles.",
             fontsize=8.5, color=MUTED, va="center")

    for suffix, metadata in (("pdf", {"CreationDate": None}), ("svg", {"Date": None}), ("png", {})):
        fig.savefig(HERE / f"aggregation_refinement.{suffix}", dpi=300, metadata=metadata)
    plt.close(fig)


if __name__ == "__main__":
    main()
