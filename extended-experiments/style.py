"""Shared matplotlib style for the figures of the extended experiments."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch, Polygon

from pathlib import Path
OUT = str(Path(__file__).resolve().parent / "figures") + "/"
C = plt.get_cmap("tab10").colors
GREY = "#7f7f7f"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5, "axes.grid": True,
    "grid.alpha": 0.3, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": 0.8, "lines.linewidth": 1.5, "lines.markersize": 4.5, "legend.frameon": False,
    "savefig.dpi": 300, "figure.dpi": 150, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "mathtext.fontset": "dejavusans",
})


def save(fig, name):
    fig.savefig(OUT + name + ".png", bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def panel(ax, letter):
    ax.set_title(f"({letter})", loc="left", fontweight="bold")


# ---------------------------------------------------------------- diagram helpers (axes in data units)
def box(ax, x, y, w, h, text, fc="white", ec="black", lw=0.9, fs=7.5, round_=0.06, weight="normal", ha="center", tc="black"):
    p = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={round_}", fc=fc, ec=ec, lw=lw)
    ax.add_patch(p)
    tx = x + w / 2 if ha == "center" else x + 0.08
    ax.text(tx, y + h / 2, text, ha=ha, va="center", fontsize=fs, fontweight=weight, color=tc, linespacing=1.25)
    return p


def ext(ax, x, y, w, h, text, fs=7.5):
    ax.add_patch(Rectangle((x + 0.05, y - 0.05), w, h, fc="#bdbdbd", ec="none"))
    ax.add_patch(Rectangle((x, y), w, h, fc="#eeeeee", ec="black", lw=0.9))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold", linespacing=1.2)


def store(ax, x, y, w, h, sid, text, fs=7.2):
    ax.plot([x, x + w], [y + h, y + h], color="black", lw=0.9)
    ax.plot([x, x + w], [y, y], color="black", lw=0.9)
    ax.plot([x, x], [y, y + h], color="black", lw=0.9)
    ax.plot([x + 0.42, x + 0.42], [y, y + h], color="black", lw=0.9)
    ax.text(x + 0.21, y + h / 2, sid, ha="center", va="center", fontsize=fs, fontweight="bold")
    ax.text(x + 0.5, y + h / 2, text, ha="left", va="center", fontsize=fs, linespacing=1.15)


def arrow(ax, p0, p1, text=None, both=False, dx=0.0, dy=0.0, fs=6.6, rad=0.0, ls="-", color="black", ha="center", va="center"):
    style = "<|-|>" if both else "-|>"
    a = FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=7, lw=0.8, color=color, linestyle=ls,
                        connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0)
    ax.add_patch(a)
    if text:
        mx, my = (p0[0] + p1[0]) / 2 + dx, (p0[1] + p1[1]) / 2 + dy
        ax.text(mx, my, text, ha=ha, va=va, fontsize=fs, style="italic", color="#333333",
                bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.9))


def poly_arrow(ax, pts, text=None, at=None, fs=6.6, both=False, ls="-"):
    xs, ys = zip(*pts)
    ax.plot(xs[:-1] + (xs[-1],), ys[:-1] + (ys[-1],), color="black", lw=0.8, ls=ls)
    arrow(ax, pts[-2], pts[-1], both=False, ls=ls)
    if both:
        arrow(ax, pts[1], pts[0])
    if text and at:
        ax.text(at[0], at[1], text, ha="center", va="center", fontsize=fs, style="italic", color="#333333",
                bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.9))
