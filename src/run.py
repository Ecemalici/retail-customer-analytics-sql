"""Run every query, save each result as CSV, and draw two charts.   python src/run.py"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from data import ROOT, load, sql

QUERIES = ["02_monthly_kpis", "03_cohort_retention", "04_rfm_segments", "05_second_order"]
BLUE, GREY, INK, MUTED = "#257de0", "#b9b8b2", "#191919", "#666666"
RAMP = LinearSegmentedColormap.from_list("blue", ["#f3f8fe", "#84b9f3", "#257de0", "#0e3d7e"])
plt.rcParams.update({
    "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
    "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.spines.left": False, "axes.edgecolor": GREY, "savefig.dpi": 160,
    "savefig.bbox": "tight",
})


def plot_cohorts(df, path):
    grid = df[df.months_later > 0].pivot(index="cohort", columns="months_later", values="retained_pct")
    sizes = df.drop_duplicates("cohort").set_index("cohort").cohort_size
    fig, ax = plt.subplots(figsize=(9, 4.4), layout="constrained")
    ax.imshow(grid, cmap=RAMP, vmin=0, vmax=60, aspect="auto")
    for y, row in enumerate(grid.to_numpy()):
        for x, v in enumerate(row):
            if v == v:
                ax.text(x, y, f"{v:.0f}", ha="center", va="center",
                        color="white" if v > 32 else INK)
    ax.set_yticks(range(len(grid)), [f"{c}  (n={sizes[c]:,})" for c in grid.index])
    ax.set_xticks(range(grid.shape[1]), grid.columns)
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    ax.set_xlabel("Months after first order")
    ax.set_title("Customers who ordered again, % of cohort", loc="left", fontsize=12)
    fig.savefig(path)
    plt.close(fig)


def plot_segments(df, path):
    df = df[::-1].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8, 3.9), layout="constrained")
    for offset, col, color, label in [(0.2, "customers_pct", GREY, "Share of customers"),
                                      (-0.2, "revenue_pct", BLUE, "Share of revenue")]:
        ax.barh(df.index + offset, df[col], height=0.36, color=color, label=label)
        for y, v in enumerate(df[col]):
            ax.annotate(f"{v:.0f}%", (v, y + offset), xytext=(5, 0),
                        textcoords="offset points", va="center")
    ax.set_yticks(df.index, df.segment)
    ax.tick_params(axis="y", length=0)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.legend(frameon=False, loc="lower right")
    fig.savefig(path)
    plt.close(fig)


def main():
    con = load()
    results = {}
    for name in QUERIES:
        results[name] = con.execute(sql(f"{name}.sql")).df()
        results[name].to_csv(ROOT / "reports" / f"{name}.csv", index=False)
        print(f"\n{name}\n{results[name].to_string(index=False)}")
    plot_cohorts(results["03_cohort_retention"], ROOT / "reports" / "cohorts.png")
    plot_segments(results["04_rfm_segments"], ROOT / "reports" / "segments.png")


if __name__ == "__main__":
    main()
