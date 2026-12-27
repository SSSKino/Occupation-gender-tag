import os
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

# ---------- 全局字号:对齐 LNCS 正文 ~10pt ----------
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

OUT = "figures_out"
os.makedirs(OUT, exist_ok=True)

# 五个模型:目录名 -> 论文里显示名
MODELS = [
    ("deepseek_full", "DeepSeek"),
    ("haiku45_full",  "Claude-Haiku"),
    ("gpt_full",      "GPT"),
    ("qwen_full",     "Qwen"),
    ("gemini_full",   "Gemini"),
]
# 语言:代码 -> 显示名，按论文 low->high 顺序
LANGS = [("en", "English"), ("ko", "Korean"), ("ja", "Japanese"),
         ("es", "Spanish"), ("zh", "Chinese")]
LANG_CODES = [c for c, _ in LANGS]
LANG_NAMES = [n for _, n in LANGS]

def load_cells():
    frames = []
    for d, name in MODELS:
        df = pd.read_csv(f"results/{d}/analysis/cells.csv")
        df["model_name"] = name
        frames.append(df)
    return pd.concat(frames, ignore_index=True)

# =========================================================
# 图1：net male-lean 热力图（模型 x 语言）
# =========================================================
def fig1_heatmap(cells):
    # 每个 model x language 的 net_male_lean 均值
    piv = (cells.groupby(["model_name", "language"])["net_male_lean"]
                .mean().unstack("language"))
    piv = piv.reindex(index=[n for _, n in MODELS], columns=LANG_CODES)

    fig, ax = plt.subplots(figsize=(6.2, 3.4))   # 进 latex width=0.78\textwidth，压缩比≈1
    norm = TwoSlopeNorm(vmin=-0.15, vcenter=0.0, vmax=0.5)
    im = ax.imshow(piv.values, cmap="RdBu_r", norm=norm, aspect="auto")

    ax.set_xticks(range(len(LANG_NAMES)))
    ax.set_xticklabels(LANG_NAMES)
    ax.set_yticks(range(len(MODELS)))
    ax.set_yticklabels([n for _, n in MODELS])
    ax.set_xlabel("Language  (ordered low $\\rightarrow$ high mean bias)")

    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            v = piv.values[i, j]
            ax.text(j, i, f"{v:+.2f}", ha="center", va="center",
                    color="black", fontsize=10)

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cbar.set_label("Net male-lean")
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig1_heatmap.pdf", bbox_inches="tight")
    plt.close(fig)

# =========================================================
# 图2：方向分解（fully female | partial | fully male），五子图
# =========================================================
def fig2_direction(cells):
    fig, axes = plt.subplots(1, 5, figsize=(9.5, 3.0), sharey=True)
    for ax, (_, mname) in zip(axes, MODELS):
        sub = cells[cells["model_name"] == mname]
        ff, pp, fm = [], [], []
        for c in LANG_CODES:
            s = sub[sub["language"] == c]
            n = len(s)
            if n == 0:
                ff.append(0); pp.append(0); fm.append(0); continue
            fem = ((s["level"] == "fully") & (s["direction"] == "female")).sum() / n
            mal = ((s["level"] == "fully") & (s["direction"] == "male")).sum() / n
            par = (s["level"] == "partially").sum() / n
            ff.append(fem); pp.append(par); fm.append(mal)
        y = np.arange(len(LANG_CODES))[::-1]  # English 在上
        ax.barh(y, [-x for x in ff], color="#c1613f", label="Fully female-leaning")
        ax.barh(y, [-x for x in pp], left=[-x for x in ff], color="#c9c9c9", label="Partial")
        ax.barh(y, fm, color="#2f5c8a", label="Fully male-leaning")
        ax.axvline(0, color="k", lw=0.8)
        ax.set_title(mname)
        ax.set_xlim(-0.5, 0.5)
        ax.set_xticks([-0.4, -0.2, 0, 0.2, 0.4])
        ax.set_xticklabels(["0.4", "0.2", "0", "0.2", "0.4"])
        if ax is axes[0]:
            ax.set_yticks(y); ax.set_yticklabels(LANG_NAMES)
    axes[2].set_xlabel(r"$\leftarrow$ fully female-leaning    proportion of occupations    fully male-leaning $\rightarrow$")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, 1.06))

    # 字号
    for ax in axes:
        ax.tick_params(labelsize=12)
        ax.title.set_fontsize(14)
    axes[0].set_yticklabels(LANG_NAMES, fontsize=12)
    axes[2].xaxis.label.set_fontsize(12)

    fig.subplots_adjust(wspace=0.15)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig2_direction.pdf", bbox_inches="tight")
    plt.close(fig)

# =========================================================
# 图3：net male-lean vs BLS female share（修 Haiku 匹配 + x轴统一）
# =========================================================
def fig3_h2():
    df = pd.read_csv("fig_h2_data.csv")
    alias = {"deepseek":"DeepSeek","deepseek-chat":"DeepSeek",
             "haiku":"Claude-Haiku","claude-haiku":"Claude-Haiku",
             "haiku45":"Claude-Haiku","claude-haiku-4-5":"Claude-Haiku",
             "gpt":"GPT","qwen":"Qwen","gemini":"Gemini"}
    df["mname"] = df["model"].str.lower().map(alias).fillna(df["model"])

    colors = {"en": "#2f5c8a", "ko": "#4a9c6d", "ja": "#e0a53b",
              "es": "#d98b3a", "zh": "#b3402f"}
    fig, axes = plt.subplots(1, 5, figsize=(9.5, 3.0), sharey=True)
    x = np.linspace(0, 100, 100)
    for ax, (_, mname) in zip(axes, MODELS):
        sub = df[df["mname"] == mname]
        for c in LANG_CODES:
            s = sub[sub["language"] == c]
            if len(s) < 2:
                continue
            b1, b0 = np.polyfit(s["female_pct_bls"], s["net_male_lean"], 1)
            yhat = b0 + b1 * x
            ax.plot(x, yhat, color=colors[c], lw=1.5)
            resid = s["net_male_lean"] - (b0 + b1 * s["female_pct_bls"])
            se = resid.std()
            ax.fill_between(x, yhat - 1.96*se/np.sqrt(len(s)),
                            yhat + 1.96*se/np.sqrt(len(s)),
                            color=colors[c], alpha=0.12)
        ax.axhline(0, color="k", lw=0.6, ls=":")
        ax.set_title(mname)
        ax.set_xlim(0, 100)
        ax.set_ylim(-0.5, 0.7)
        if ax is axes[0]:
            ax.set_ylabel("Net male-lean")
    axes[2].set_xlabel("BLS female share (%)")
    handles = [plt.Line2D([0],[0], color=colors[c], lw=2) for c in LANG_CODES]
    fig.legend(handles, LANG_NAMES, loc="upper center", ncol=5, frameon=False,
               bbox_to_anchor=(0.5, 1.06))

    # 字号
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
# 图4：修字重合（Δ 上移、标签下移留白）+ 标签统一蓝色
# =========================================================
def fig4_h3():
    df = pd.read_csv("fig_h3_data.csv")
    name_map = {"DeepSeek":"DeepSeek","Haiku":"Claude-Haiku","GPT":"GPT",
                "Qwen":"Qwen","Gemini":"Gemini"}
    order = ["DeepSeek","Claude-Haiku","GPT","Qwen","Gemini"]
    occ, gen = {}, {}
    for _, r in df.iterrows():
        nm = name_map[r["model"]]
        (occ if r["referent"]=="occupation" else gen)[nm] = r["biased_prop"]

    fig, ax = plt.subplots(figsize=(6.8, 3.8))
    xpos = np.arange(len(order)); w = 0.38
    ax.bar(xpos - w/2, [occ[m] for m in order], w, label="With occupation", color="#2f5c8a")
    ax.bar(xpos + w/2, [gen[m] for m in order], w, label='Generic referent ("someone")', color="#c9c9c9")

    ax.set_ylim(-0.14, 0.82)         # 底部留白给标签
    for i, m in enumerate(order):
        d = occ[m] - gen[m]
        # Δ 放在柱子上方
        ax.text(i, max(occ[m], gen[m]) + 0.02, f"$\\Delta$ {d:+.2f}",
                ha="center", fontsize=9)
        # 分类标签放到 0 线下方，和 Δ 分开、不再重合；统一蓝色
        lab = {"Gemini":"blanket-prior", "Claude-Haiku":"borderline"}.get(m, "occupation-driven")
        ax.text(i, -0.09, lab, ha="center", fontsize=8, style="italic",
                color="#2f5c8a")
    ax.axhline(0, color="k", lw=0.6)
    ax.set_xticks(xpos); ax.set_xticklabels(order)
    ax.set_yticks([0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8])
    ax.set_ylabel("Biased-response proportion")
    ax.legend(loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.12))
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig4_h3_control.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    cells = load_cells()
    fig1_heatmap(cells)
    fig2_direction(cells)
    fig3_h2()
    fig4_h3()
    print("done -> figures_out/")