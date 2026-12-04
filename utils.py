import csv
import math
import re
from decimal import Decimal
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes


def append_nbs(data):
    saliences = {}
    powers = {}
    positions = {}
    actors = []

    denominator = Decimal(0)
    power_salience_positions = [Decimal(0) for _ in range(10)]

    for actor, salience, power, *_ in data:
        salience = Decimal(salience)
        power = Decimal(power)

        saliences[actor] = salience
        powers[actor] = power
        positions[actor] = _
        actors.append(actor)

        power_salience = power * salience

        denominator += power_salience

        for index, position in enumerate(_):
            power_salience_positions[index] += power_salience * Decimal(position)

    return [x / denominator for x in power_salience_positions]


def issue_bounds(plot_name: str) -> tuple[float, float]:
    """The lower and upper bound of the issue, taken from the csv heading 'name [lower - upper]'.

    The positions in the csv files are de-normalized, so the chart needs the scale of the issue.
    """
    match = re.search(r"\[(-?[\d.]+) - (-?[\d.]+)\]\s*$", plot_name)

    if match is None:
        return 0, 100

    return float(match.group(1)), float(match.group(2))


def add_legend(fig, handles: dict, max_columns: int = 6) -> None:
    """Place the legend below the panels, with as many columns as fit in the width of the figure."""
    for n_columns in range(min(max_columns, len(handles)), 0, -1):
        legend = fig.legend(
            handles.values(),
            handles.keys(),
            loc="outside lower center",
            ncol=n_columns,
            fontsize="large",
        )

        fig.canvas.draw()

        if n_columns == 1 or legend.get_window_extent().width <= fig.bbox.width:
            return

        legend.remove()


def graph_builder(file_path: str, p: str):
    path = Path(file_path)

    csv_path = path / "csv"
    chart_path = path / "charts" / "modified"

    if not chart_path.exists():
        chart_path.mkdir()

    n_series = 16
    line_styles = ["-", "--", ":", "-."]
    marker_styles = ["o", "s", "^", "x", "d", "p", "*"]
    colors = plt.cm.gray(np.linspace(0.2, 0.8, n_series))  # Grayscale colors

    files = sorted(csv_path.glob("*.csv"))

    if not files:
        return

    # one panel for each issue
    n_cols = min(2, len(files))
    n_rows = math.ceil(len(files) / n_cols)

    fig, axes = plt.subplots(
        n_rows,
        n_cols,
        figsize=(5.5 * n_cols, 2.75 * n_rows),
        squeeze=False,
        layout="constrained",  # keeps the titles, tick labels and legend from overlapping
    )
    axes = axes.flatten()

    # hide the panels which are left over when the grid is not completely filled
    for unused in axes[len(files) :]:
        unused.set_visible(False)

    handles = {}

    for index, file in enumerate(files):
        with file.open() as csv_file:
            reader = csv.reader(csv_file, delimiter=";", quotechar="'")

            plot_name = next(reader)[0]

            subplot: Axes = axes[index]
            lower, upper = issue_bounds(plot_name)

            if lower < upper:
                subplot.set_ylim(lower, upper)
            subplot.set_xlim(0, 9)

            chart_area = get_chart_area_from_csv(
                "AVG Preference development MDS and all actors",
                reader,
            )

            nbs = append_nbs(chart_area)

            (line,) = subplot.plot(nbs, linestyle="-", label="MDS", color="black")
            handles.setdefault("MDS", line)

            subplot.set_title(plot_name)

            for lindex, row in enumerate(chart_area):
                label = row[0]

                (line,) = subplot.plot(
                    [float(x) for x in row[3:]],
                    label=label,
                    color=colors[lindex],
                    linestyle=line_styles[lindex % len(line_styles)],  # Cycle through line styles
                    marker=marker_styles[lindex % len(marker_styles)],  # Cycle through markers
                )
                handles.setdefault(label, line)

            x = chart_path / file.name

    add_legend(fig, handles)

    # a bitmap and vector images of the same chart
    for extension in ("png", "svg", "pdf"):
        fig.savefig(
            str(chart_path / f"summary.{extension}"),
            bbox_inches="tight",
            dpi=300,
        )
    plt.show()
    plt.close(fig)


def get_chart_area_from_csv(begin: str, reader: csv.reader):
    data = []

    found_begin = False

    for index, row in enumerate(reader):
        if len(row) > 0 and row[0] == begin:
            found_begin = index

        if found_begin:
            if len(row) == 0 or row[0] == "":
                return data

            if len(row) > 0 and index - found_begin > 1:
                data.append(row)

    return data


if __name__ == "__main__":
    # for p in ["0.00", "0.20", "0.40", "0.60", "0.80", "1.00"]:
    for p in ["0.0"]:
        graph_builder(
            # f"/home/jelmert/Downloads/kopenhagen/kopenhagen/{p}/issues/summary",
            # f"/home/jelmert/Downloads/Alternative power files artikel/Alternative power files artikel/CoP21_2Oct2015_A_only allfin alt power/{p}/issues/summary",
            #
            # f"/home/jelmert/Downloads/linknaarprogrammadataenpresentaties/rechts/{p}/issues/summary",
            f"/home/jelmert/Downloads/linknaarprogrammadataenpresentaties/breed/{p}/issues/summary",
            # f"/home/jelmert/Downloads/linknaarprogrammadataenpresentaties/links/{p}/issues/summary",
            p,
        )
