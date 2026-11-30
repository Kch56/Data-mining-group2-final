"""Builds the poster-sized figures (figures/poster_*.png).

The notebook figures are wide and use small text, so they are hard to read in a 9-inch poster column.
This script reruns the code cells in main.ipynb to get the same data and results, then draws
column-width versions in the poster colors. Run it from the nc_housing_eda folder:

    python poster_figures.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # draw to files only, no windows
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---- Rerun the notebook's code cells so we use the exact same data and results ----
nb = json.load(open("main.ipynb", encoding="utf-8"))
ns = {"display": print}  # the notebook uses display() for tables
plt.show = lambda *a, **k: None
for cell in nb["cells"]:
    if cell["cell_type"] == "code":
        exec("".join(cell["source"]), ns)
        ns["save"] = lambda fig, name: None  # don't overwrite the notebook's own figures
        plt.close("all")

# ---- Poster style: the same green and maroon as the poster template ----
GREEN, DARK, MAROON, GREY = "#0C6A3E", "#013C20", "#87212E", "#8C8C8C"
plt.rcParams.update({
    "font.family": "Arial", "font.size": 20, "axes.titlesize": 22, "axes.labelsize": 21,
    "xtick.labelsize": 19, "ytick.labelsize": 19, "legend.fontsize": 19,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.3,
})
OUT = Path("figures")
W = 8.6  # inches, the width of a poster column


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", OUT / name)


# ---- 1. eCourts adjustment, Mecklenburg ----
ev = ns["evictions"]
s = ev[ev["county"] == "Mecklenburg"].set_index("date")["2016-01-01":]
fig, ax = plt.subplots(figsize=(W, 3.6))
ax.plot(s.index, s["eviction_filings"], color=GREY, lw=1.6)
ax.plot(s.index, s["filings_adj"], color=GREEN, lw=2.4)
ax.text(pd.Timestamp("2022-09-01"), 4650, "Reported", color="#5A5A5A", fontsize=19, ha="right")
ax.text(pd.Timestamp("2016-03-01"), 1250, "Adjusted\n(new cases only)", color=GREEN, fontsize=19, fontweight="bold")
ax.set_ylabel("Filings per month")
ax.set_ylim(0, 5200)
ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
save(fig, "poster_ecourts.png")

# ---- 2. Cross-sectional R2 by Census group (the "where" result) ----
r2 = pd.Series(ns["combo_r2"])
show = ["Demographic + Housing stock", "All four groups (random forest)", "All four groups",
        "Housing stock", "Demographic", "Economic", "Housing cost"]
labels = ["Demographic +\nhousing stock", "All four (forest)", "All four (linear)",
          "Housing stock", "Demographic", "Economic", "Housing cost"]
vals = r2[show].to_numpy()
fig, ax = plt.subplots(figsize=(W, 4.3))
colors = [GREEN] + [GREY] * 4 + [MAROON] * 2
y = np.arange(len(show))[::-1]
ax.barh(y, vals, color=colors, height=0.7)
for yi, v in zip(y, vals):
    ax.text(max(v, 0) + 0.012, yi, f"{v:.2f}", va="center", fontsize=19)
ax.set_yticks(y, labels)
ax.axvline(0, color="black", lw=1)
ax.set_xlim(-0.12, 0.72)
ax.set_xlabel("Share of differences explained (R²)")
ax.grid(axis="y", visible=False)
save(fig, "poster_where_r2.png")

# ---- 3. Filing rate vs county size, focus counties marked ----
annual = ns["annual"]
latest = annual[annual["period"] == annual["period"].max()]
avg = latest.groupby("county").agg(rate=("yearly_rate", "mean"), lrh=("log_renter_hh", "first"))
avg["renter_hh"] = np.exp(avg["lrh"])
fig, ax = plt.subplots(figsize=(W, 4.2))
ax.scatter(avg["renter_hh"], avg["rate"], s=45, color=GREY, alpha=0.75)
for county, color, dx, dy, ha in [("Mecklenburg", GREEN, -0.12, 10, "right"), ("Wake", MAROON, -0.12, -28, "right"),
                                  ("Nash", DARK, 0.1, -12, "left"), ("Edgecombe", DARK, 0.1, -6, "left")]:
    x, yv = avg.loc[county, "renter_hh"], avg.loc[county, "rate"]
    big = county in ("Mecklenburg", "Wake")
    ax.scatter(x, yv, s=170 if big else 70, color=color, zorder=3)
    ax.text(x * np.exp(dx), yv + dy, county, color=color, fontsize=19, ha=ha, fontweight="bold" if big else "normal")
ax.set_xscale("log")
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{v:,.0f}"))
ax.set_xlabel("Renter households (log scale)")
ax.set_ylabel("Filings per 1,000\nrenter HH per year")
ax.set_ylim(0, 320)
save(fig, "poster_where_scatter.png")

# ---- 4. Mecklenburg test-period forecasts, history only vs + Census ----
test, preds = ns["test"], ns["test_preds"]
mask = (test["county"] == "Mecklenburg").to_numpy()
dates = test.loc[mask, "target_date"]
actual = test.loc[mask, "target_count"]
fig, ax = plt.subplots(figsize=(W, 3.8))
ax.plot(dates, actual, color="black", lw=2.8, label="Actual")
ax.plot(dates, preds["Linear: history only"][mask], color=GREEN, lw=2.2, label="History only")
ax.plot(dates, preds["Linear: history + all Census"][mask], color=MAROON, lw=2.2, ls="--", label="History + Census")
ax.annotate("July 2025 drop", xy=(pd.Timestamp("2025-07-01"), 2140), xytext=(pd.Timestamp("2025-09-15"), 1620),
            fontsize=19, arrowprops=dict(arrowstyle="->", lw=1.5))
ax.set_ylabel("Filings per month")
ax.set_ylim(1500, 3500)
ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b\n%Y"))
ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator([1, 7]))
ax.legend(loc="upper right", ncol=3, frameon=False, fontsize=17, bbox_to_anchor=(1.0, 1.13))
save(fig, "poster_when_forecast.png")

# ---- Numbers quoted on the poster, printed so they can be checked ----
print(avg.sort_values("rate", ascending=False).head(6)[["rate", "renter_hh"]].round(1))
print(pd.DataFrame(ns["test_results"]).T.round(3))
