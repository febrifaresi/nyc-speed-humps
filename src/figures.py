"""Static figures for the report (one accent colour; grey = checks and rejected methods)."""
import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import REPORTS
R = json.loads((REPORTS / "effect.json").read_text()); F = REPORTS / "figures"; F.mkdir(exist_ok=True)
INK, MUTE, GRID, ACC, BG = "#1f2328", "#6b7280", "#e5e7eb", "#1f5fbf", "#ffffff"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": MUTE, "xtick.color": MUTE,
    "ytick.color": INK, "axes.edgecolor": GRID, "figure.facecolor": BG, "axes.spines.top": False, "axes.spines.right": False})

def event():
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True); x = [-3, -2, -1, 1, 2, 3]
    for ax, k, t in zip(axs, ("all", "ped"), ("All injury crashes", "Crashes that hurt a pedestrian")):
        v = [[100 * q for q in r] for r in R[f"event|{k}"]]
        ax.axhline(0, color=MUTE, lw=1); ax.axvline(0, color=MUTE, lw=1, ls=(0, (3, 3)))
        for i, (e, lo, hi) in zip(x, v):
            c = ACC if i > 0 else MUTE
            ax.plot([i, i], [lo, hi], color=c, lw=2, solid_capstyle="round"); ax.plot(i, e, "o", color=c, ms=8, mec=BG, mew=1.5)
            ax.annotate(("0%" if abs(e) < .5 else f"{e:+.0f}%").replace("-", "\u2212"), (i, e), xytext=(9, 0), textcoords="offset points", va="center", fontsize=9)
        ax.set_title(t, loc="left", fontsize=11); ax.set_xticks(x, [f"{abs(i)} yr\n{'before' if i < 0 else 'after'}" for i in x]); ax.tick_params(length=0)
        ax.set_xlim(-3.5, 3.8); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True); ax.set_ylim(-25, 13)
    axs[0].set_ylabel("Difference from matched blocks, %"); axs[0].text(0.08, 11, "hump installed", color=MUTE, fontsize=9)
    fig.suptitle("Injury crashes fell below comparable blocks after installation", x=.01, ha="left", fontsize=13, fontweight="bold")
    fig.text(.01, .01, "1,810 blocks, installs Jul 2015 \u2013 Nov 2023. 0 = average of the 3 years before. Bars: 95% intervals.", color=MUTE, fontsize=8.5)
    fig.tight_layout(rect=(0, .04, 1, .97)); fig.savefig(F / "event_study.png", dpi=170); plt.close(fig)

def forest(rows, title, note, name, h):
    fig, ax = plt.subplots(figsize=(9, h)); n = len(rows); ax.axvline(0, color=MUTE, lw=1)
    for i, (l, (e, lo, hi), hot) in enumerate(rows):
        y = n - i; c = ACC if hot else MUTE
        ax.plot([100 * lo, 100 * hi], [y, y], color=c, lw=2, solid_capstyle="round"); ax.plot(100 * e, y, "o", color=c, ms=8, mec=BG, mew=1.5)
        ax.text(1.01, y, f"{100*e:+.1f}%  ({100*lo:+.1f} to {100*hi:+.1f})".replace("-", "\u2212"), transform=ax.get_yaxis_transform(), va="center", fontsize=9)
    ax.set_yticks(range(n, 0, -1), [r[0] for r in rows]); ax.tick_params(length=0); ax.grid(axis="x", color=GRID, lw=.8); ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False); ax.set_xlabel("Change in injury crashes, %"); ax.set_ylim(.4, n + .6)
    fig.suptitle(title, x=.01, ha="left", fontsize=13, fontweight="bold"); fig.text(.01, .01, note, color=MUTE, fontsize=8.5)
    fig.tight_layout(rect=(0, .05, .99, .97)); fig.savefig(F / name, dpi=170); plt.close(fig)

def main():
    event(); r = R["robustness"]
    forest([("Main result", R["main|all"], True)] + [(k[0].upper() + k[1:], v, True) for k, v in r.items()] +
           [("Placebo: 2 years too early", R["placebo"]["main|all"], False), ("Never-hump blocks within 150 m", R["spillover_150m"]["all"], False),
            ("Rejected method: placebo result", R["placebo"]["history|all"], False)],
           "Every version points down; the size depends on the comparison", "Grey rows are checks that should be near zero. The last one is not, so that method was dropped.", "robustness.png", 6)
    forest([(f"{k[0].upper() + k[1:]} (n={v['n']:,})", v["effect"], True) for k, v in R["heterogeneity"].items()],
           "Shorter blocks show the larger reduction", "Exploratory split, 95% intervals. Only block length and borough differ clearly.", "subgroups.png", 5.6)

if __name__ == "__main__": main()
