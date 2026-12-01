"""Render a paper-layout illustration using hand-chosen hypothetical values."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from figure_style import FONT, INK, MUTED, TEASER_STAGE_COLORS

import matplotlib

matplotlib.use("Agg")
from matplotlib import pyplot as plt


# These four series sketch the requested outcome. All points are illustrative.
UPDATE_STEPS = [1, 4, 8, 14]
ROLLOUT_STEPS = [0, 1, 4, 8, 14]
GEAR_DECREASE_PERCENT = [90, 86, 80, 74]
CONTROL_DECREASE_PERCENT = [89, 69, 53, 44]
GEAR_DISTANCE_M = [9, 7.5, 4.9, 3.0, 1.7]
CONTROL_DISTANCE_M = [9, 7.5, 6.2, 5.9, 5.8]


def plot_policies(axis, steps, gear, control):
    control_line, = axis.plot(
        steps, control, label="Initial-path-only policy",
        color="#526375", linestyle=(0, (4, 2)), linewidth=1.8, marker="s",
        markersize=6.6, markerfacecolor="white", markeredgewidth=1.3,
    )
    gear_line, = axis.plot(
        steps, gear, label="GEAR-Nav", color=TEASER_STAGE_COLORS["refined"],
        linewidth=2.2, marker="o", markersize=4.2,
    )
    return gear_line, control_line


def main():
    plt.rcParams.update({
        "font.family": "serif", "font.serif": [FONT, "STIXGeneral", "Liberation Serif"],
        "font.size": 10, "text.color": INK, "axes.labelcolor": INK,
        "xtick.color": MUTED, "ytick.color": MUTED, "pdf.fonttype": 42,
        "svg.fonttype": "none", "svg.hashsalt": "illustrated-aggregation-depth",
    })
    fig, (left, right) = plt.subplots(1, 2, figsize=(9.0, 4.45))
    fig.subplots_adjust(left=.098, right=.976, top=.642, bottom=.150, wspace=.35)

    fig.text(.032, .947, "ILLUSTRATED  /  HYPOTHETICAL VALUES",
             fontsize=9.3, weight="bold", color="#8D481F")
    fig.text(.032, .863, "Trajectory aggregation across refinement steps",
             fontsize=19, weight="bold")
    left.set_title("A   Quality of a single update", loc="left", pad=26, size=13, weight="bold")
    right.set_title("B   Goal progress over a rollout", loc="left", pad=26, size=13, weight="bold")
    left.text(0, 1.045, "Both policies update the same candidate paths.",
              transform=left.transAxes, size=9.5, color=MUTED)
    right.text(0, 1.045, "Each policy refines its own path from a shared start.",
               transform=right.transAxes, size=9.5, color=MUTED)

    lines = plot_policies(left, UPDATE_STEPS, GEAR_DECREASE_PERCENT, CONTROL_DECREASE_PERCENT)
    plot_policies(right, ROLLOUT_STEPS, GEAR_DISTANCE_M, CONTROL_DISTANCE_M)
    left.set(xlim=(.45, 14.6), xticks=UPDATE_STEPS, ylim=(0, 100),
             yticks=[0, 25, 50, 75, 100], ylabel="Updates lowering energy (%)",
             xlabel="Inference update")
    right.set(xlim=(-.6, 14.6), xticks=ROLLOUT_STEPS, ylim=(0, 10),
              yticks=[0, 2, 4, 6, 8, 10], ylabel="Median distance to goal (m)",
              xlabel="Completed inference updates")
    for axis in (left, right):
        axis.set_axisbelow(True)
        axis.grid(axis="y", color="#E1E4E7", linewidth=.65)
        axis.spines[["top", "right"]].set_visible(False)
        for side in ("bottom", "left"):
            axis.spines[side].set_color("#9CA3A9")
            axis.spines[side].set_linewidth(.7)
        axis.tick_params(length=3, width=.65, color="#9CA3A9")
        axis.xaxis.labelpad = 8
        axis.yaxis.labelpad = 6

    fig.legend(handles=lines, loc="upper left", bbox_to_anchor=(.03, .852),
               frameon=False, ncol=2, handlelength=2.7, columnspacing=2,
               borderaxespad=0)
    stem = HERE / "illustrated_aggregation_depth"
    for extension, metadata in (("png", {}), ("pdf", {"CreationDate": None}),
                                ("svg", {"Date": None})):
        fig.savefig(stem.with_suffix("." + extension), dpi=180, metadata=metadata)
    plt.close(fig)


if __name__ == "__main__":
    main()
