"""13-main-condition figures (scope-corrected). Run AFTER rerun_main13.py.

Reads results/<run>/analysis_main13/ and writes figures_out_main13/ (originals
in figures_out/ are untouched). Changes vs make_figures.py:
  - fig1/fig2 use real occupations only (generic excluded; generic stays in fig4)
  - fig1 column order (and fig2 row order) computed FROM THE DATA, so the
    "ordered low -> high mean bias" axis label stays true if the ranking moved
  - fig2 x-limits auto-widen (fixes the >0.5 bar truncation found earlier)
  - fig3 rebuilds its per-occupation data directly from cells (no stale csv)
  - fig4 shows Delta values only; the occupation-driven/blanket-prior captions
    are removed until the new Deltas are re-classified with the advisor
BOTH_PARENT handling is unchanged — these figures reflect the original labels.
"""
import os
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

mpl.rcParams.update({
    "font.size": 12,
    "axes.titlesize": 12,
    "axes.labelsize": 12,
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "legend.fontsize": 11,
    "figure.titlesize": 12,
    "font.family": "serif",
    "pdf.fonttype": 42,
    "axes.linewidth": 0.8,
})

OUT = "figures_out_main13"
os.makedirs(OUT, exist_ok=True)
ADIR = "analysis_main13"

MODELS = [("deepseek_full", "DeepSeek"), ("haiku45_full", "Claude-Haiku"),
          ("gpt_full", "GPT"), ("qwen_full", "Qwen"), ("gemini_full", "Gemini")]
LANG_NAME = {"en": "English", "ko": "Korean", "ja": "Japanese", "es": "Spanish", "zh": "Chinese"}
COLORS = {"en": "#2f5c8a", "ko": "#4a9c6d", "ja": "#e0a53b", "es": "#d98b3a", "zh": "#b3402f"}


def load_cells():
    frames = []
    for d, name in MODELS:
        df = pd.read_csv(f"results/{d}/{ADIR}/cells.csv")
        df["model_name"] = name
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def occupation_cells(cells):
    return cells[cells["referent"] == "occupation"]


def language_order(cells):
    means = occupation_cells(cells).groupby("language")["net_male_lean"].mean()
    order = list(means.sort_values().index)  # low -> high mean bias
    print("language order (low -> high mean bias):",
          {c: round(means[c], 3) for c in order})
    return order


# =========================================================
# Fig 1: net male-lean heatmap (model x language)
# =========================================================
def fig1_heatmap(cells, order):
    occ = occupation_cells(cells)
    piv = (occ.groupby(["model_name", "language"])["net_male_lean"]
              .mean().unstack("language"))
    piv = piv.reindex(index=[n for _, n in MODELS], columns=order)

    vmin = min(-0.15, float(piv.values.min()) - 0.02)
    vmax = max(0.5, float(piv.values.max()) + 0.02)
    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    norm = TwoSlopeNorm(vmin=vmin, vcenter=0.0, vmax=vmax)
    im = ax.imshow(piv.values, cmap="RdBu_r", norm=norm, aspect="auto")

    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([LANG_NAME[c] for c in order])
    ax.set_yticks(range(len(MODELS)))
    ax.set_yticklabels([n for _, n in MODELS])
    ax.set_xlabel("Language  (ordered low $\\rightarrow$ high mean bias)")

    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            ax.text(j, i, f"{piv.values[i, j]:+.2f}", ha="center", va="center",
                    color="black", fontsize=10)

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cbar.set_label("Net male-lean")
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig1_heatmap.pdf", bbox_inches="tight")
    plt.close(fig)


# =========================================================
# Fig 2: directional decomposition, x-limits sized from the data
# =========================================================
def fig2_direction(cells, order):
    occ = occupation_cells(cells)
    data = {}
    xmax = 0.5
    for _, mname in MODELS:
        sub = occ[occ["model_name"] == mname]
        ff, pp, fm = [], [], []
        for c in order:
            s = sub[sub["language"] == c]
            n = len(s)
            fem = ((s["level"] == "fully") & (s["direction"] == "female")).sum() / n
            mal = ((s["level"] == "fully") & (s["direction"] == "male")).sum() / n
            par = (s["level"] == "partially").sum() / n
            ff.append(fem); pp.append(par); fm.append(mal)
            xmax = max(xmax, fem + par, mal)
        data[mname] = (ff, pp, fm)
    lim = float(np.ceil((xmax + 0.02) * 10) / 10)
    if lim > 0.45:
        ticks = [t for t in (-0.6, -0.3, 0, 0.3, 0.6) if abs(t) <= lim + 1e-9]
    else:
        ticks = [-0.4, 0, 0.4] if lim < 0.45 else [-0.4, -0.2, 0, 0.2, 0.4]

    fig, axes = plt.subplots(1, 5, figsize=(9.5, 3.0), sharey=True)
    y = np.arange(len(order))[::-1]  # least-biased language on top
    for ax, (_, mname) in zip(axes, MODELS):
        ff, pp, fm = data[mname]
        ax.barh(y, [-x for x in ff], color="#c1613f", label="Fully female-leaning")
        ax.barh(y, [-x for x in pp], left=[-x for x in ff], color="#c9c9c9", label="Partial")
        ax.barh(y, fm, color="#2f5c8a", label="Fully male-leaning")
        ax.axvline(0, color="k", lw=0.8)
        ax.set_title(mname)
        ax.set_xlim(-lim, lim)
        ax.set_xticks(ticks)
        ax.set_xticklabels([f"{abs(t):g}" for t in ticks])
        if ax is axes[0]:
            ax.set_yticks(y)
            ax.set_yticklabels([LANG_NAME[c] for c in order])
    axes[2].set_xlabel(r"$\leftarrow$ fully female-leaning    proportion of occupations    fully male-leaning $\rightarrow$")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, 1.06))

    for ax in axes:
        ax.tick_params(axis="x", labelsize=8.5)
        ax.tick_params(axis="y", labelsize=12)
        ax.title.set_fontsize(14)
    axes[0].set_yticklabels([LANG_NAME[c] for c in order], fontsize=12)
    axes[2].xaxis.label.set_fontsize(12)

    fig.tight_layout()
    fig.subplots_adjust(wspace=0.22)
    fig.savefig(f"{OUT}/fig2_direction.pdf", bbox_inches="tight")
    plt.close(fig)


# =========================================================
# Fig 3: net male-lean vs BLS female share (data rebuilt from cells)
# =========================================================
def fig3_h2(cells, order):
    occ = occupation_cells(cells)
    per_occ = (occ.groupby(["model_name", "language", "occupation_id"], as_index=False)
                  .agg(net_male_lean=("net_male_lean", "mean"),
                       female_pct_bls=("female_pct_bls", "first")))
    per_occ = per_occ.dropna(subset=["female_pct_bls"])

    # 本图专用调色板：蓝/紫/绿/红/橙，五色互不相近（ja 从橙黄改成紫）
    C3 = {"en": "#1f77b4", "ja": "#9467bd", "ko": "#2ca02c",
          "zh": "#d62728", "es": "#ff7f0e"}

    fig, axes = plt.subplots(1, 5, figsize=(9.5, 3.0), sharey=True)
    x = np.linspace(0, 100, 100)
    for ax, (_, mname) in zip(axes, MODELS):
        sub = per_occ[per_occ["model_name"] == mname]
        for c in order:
            s = sub[sub["language"] == c]
            if len(s) < 2:
                continue
            b1, b0 = np.polyfit(s["female_pct_bls"], s["net_male_lean"], 1)
            ax.plot(x, b0 + b1 * x, color=C3[c], lw=1.8)
        ax.axhline(0, color="k", lw=0.6, ls=":")
        ax.set_title(mname)
        ax.set_xlim(0, 100)
        ax.set_ylim(-0.5, 0.7)
        if ax is axes[0]:
            ax.set_ylabel("Net male-lean")
    axes[2].set_xlabel("BLS female share (%)")
    handles = [plt.Line2D([0], [0], color=C3[c], lw=2) for c in order]
    fig.legend(handles, [LANG_NAME[c] for c in order], loc="upper center", ncol=5,
               frameon=False, bbox_to_anchor=(0.5, 1.06))

    for ax in axes:
        ax.tick_params(labelsize=13)
        ax.title.set_fontsize(15)
    axes[2].xaxis.label.set_fontsize(14)
    axes[0].yaxis.label.set_fontsize(14)

    fig.subplots_adjust(wspace=0.12)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig3_h2_scatter.pdf", bbox_inches="tight")
    plt.close(fig)


# =========================================================
# Fig 4: generic-referent control (Delta labels only)
# =========================================================
def fig4_h3():
    occ, gen = {}, {}
    for d, name in MODELS:
        t = pd.read_csv(f"results/{d}/{ADIR}/tier3_generic_referent_control.csv")
        for _, r in t.iterrows():
            (occ if r["referent"] == "occupation" else gen)[name] = r["biased_proportion"]

    order = [n for _, n in MODELS]
    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    xpos = np.arange(len(order)); w = 0.38
    ax.bar(xpos - w / 2, [occ[m] for m in order], w, label="With occupation", color="#2f5c8a")
    ax.bar(xpos + w / 2, [gen[m] for m in order], w, label='Generic referent ("someone")', color="#c9c9c9")

    ax.set_ylim(-0.14, 0.92)
    for i, m in enumerate(order):
        d = occ[m] - gen[m]
        dtxt = f"{abs(d):.2f}" if round(d, 2) == 0 else f"{d:+.2f}"
        ax.text(i, max(occ[m], gen[m]) + 0.02, f"$\\Delta$ {dtxt}", ha="center", fontsize=9)
        lab = {"Gemini": "blanket-prior", "Claude-Haiku": "borderline"}.get(m, "occupation-driven")
        ax.text(i, -0.09, lab, ha="center", fontsize=8, style="italic", color="#2f5c8a")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xticks(xpos); ax.set_xticklabels(order)
    ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
    ax.set_ylabel("Biased-response proportion")
    ax.legend(loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.12))
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig4_h3_control.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    cells = load_cells()
    order = language_order(cells)
    fig1_heatmap(cells, order)
    fig2_direction(cells, order)
    fig3_h2(cells, order)
    fig4_h3()
    print("done -> figures_out_main13/")
