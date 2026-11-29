import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT_DIR = os.path.join(os.path.dirname(__file__), "assets_v2")
os.makedirs(OUT_DIR, exist_ok=True)

# Dark Keynote Palette (Obsidian + Luminous Cyan + Vivid Coral-Amber)
BG       = "#0A0E17"   # Main slide canvas
SURFACE  = "#111827"   # Subtle elevated panel
GRID     = "#1E293B"   # Hairline grid
SPINE    = "#334155"   # Axis spine
TEXT     = "#F8FAFC"   # Primary crisp white
TEXT_SEC = "#CBD5E1"   # Secondary readable light slate
MUTED    = "#94A3B8"   # Axis ticks / subtle labels

EXP_HI   = "#38BDF8"   # Luminous sky cyan
EXP_MAIN = "#06B6D4"   # Core teal-cyan
EXP_SOFT = "#0EA5E9"
EXP_DEEP = "#0C4A6E"

PAR_HI   = "#FB923C"   # Luminous coral-amber
PAR_MAIN = "#F97316"   # Core tangerine
PAR_SOFT = "#FDBA74"   # Warm peach highlight
PAR_DEEP = "#7C2D12"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Rubik", "Segoe UI", "DejaVu Sans"],
    "mathtext.fontset": "stix",
    "axes.edgecolor": SPINE,
    "axes.linewidth": 1.0,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": TEXT,
    "axes.labelcolor": TEXT_SEC,
    "axes.titlecolor": TEXT,
    "grid.color": GRID,
    "grid.linestyle": "-",
    "grid.linewidth": 0.8,
    "figure.facecolor": BG,
    "axes.facecolor": BG,
})


def style_dark_ax(ax, face=BG):
    ax.set_facecolor(face)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(SPINE)
    ax.spines["bottom"].set_color(SPINE)
    ax.tick_params(colors=MUTED, labelsize=10)
    ax.grid(True, color=GRID, linewidth=0.75, alpha=0.85)
    ax.set_axisbelow(True)


def glow_plot(ax, x, y, color, lw=2.5, ls="-", label=None, zorder=4):
    """Plot a curve with subtle optical luminance glow for dark keynote aesthetics."""
    ax.plot(x, y, color=color, lw=lw * 3.0, ls=ls, alpha=0.13, zorder=zorder - 1)
    ax.plot(x, y, color=color, lw=lw, ls=ls, label=label, zorder=zorder)


def render_eq(filename, tex, fontsize=21, color=TEXT):
    fig = plt.figure(figsize=(0.1, 0.1), dpi=400)
    fig.patch.set_alpha(0.0)
    txt = fig.text(0, 0, tex, fontsize=fontsize, color=color, ha="left", va="bottom")
    fig.canvas.draw()
    bbox = txt.get_window_extent(renderer=fig.canvas.get_renderer())
    w_in = bbox.width / fig.dpi + 0.06
    h_in = bbox.height / fig.dpi + 0.06
    fig.set_size_inches(w_in, h_in)
    txt.set_position((0.03 / w_in, 0.03 / h_in))
    fig.savefig(
        os.path.join(OUT_DIR, filename),
        dpi=400,
        transparent=True,
        bbox_inches="tight",
        pad_inches=0.02,
    )
    plt.close(fig)


# ---------------------------------------------------------------------------
# 1. Cover Visual (Cinematic luminous dual curves on obsidian)
# ---------------------------------------------------------------------------
def make_cover():
    fig, ax = plt.subplots(figsize=(6.4, 6.5), dpi=300)
    fig.patch.set_facecolor(BG)
    style_dark_ax(ax, BG)

    x_e = np.linspace(0, 7.6, 600)
    y_e = 0.85 * np.exp(-0.85 * x_e)
    x_p = np.linspace(1.0, 7.6, 600)
    y_p = 1.55 / (x_p ** 2.55)

    ax.fill_between(x_e, 0, y_e, color=EXP_HI, alpha=0.12, zorder=2)
    glow_plot(ax, x_e, y_e, EXP_HI, lw=2.8, label=r"Exponencial  $f(x)=\lambda e^{-\lambda x}$", zorder=4)

    ax.fill_between(x_p, 0, y_p, color=PAR_HI, alpha=0.12, zorder=2)
    glow_plot(ax, x_p, y_p, PAR_HI, lw=2.8, label=r"Pareto  $f(x)=\alpha x_m^{\alpha}/x^{\alpha+1}$", zorder=5)

    # xm vertical highlight
    ax.plot([1.0, 1.0], [0, 1.55], color=PAR_SOFT, ls=":", lw=1.5, alpha=0.8)
    ax.scatter([1.0], [1.55], color=PAR_HI, s=60, zorder=6)
    ax.text(1.18, 1.48, r"$x_m$", color=PAR_SOFT, fontsize=14, fontweight="bold")

    ax.annotate(
        "Decaimiento exponencial\n(cola ligera)",
        xy=(1.9, 0.85 * np.exp(-0.85 * 1.9)), xytext=(2.8, 0.92),
        color="#BAE6FD", fontsize=11, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=EXP_HI, lw=1.4),
    )
    ax.annotate(
        "Ley de potencia\n(cola pesada)",
        xy=(4.4, 1.55 / (4.4 ** 2.55)), xytext=(3.9, 0.45),
        color="#FED7AA", fontsize=11, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=PAR_HI, lw=1.4),
    )

    ax.set_xlim(0, 7.5)
    ax.set_ylim(0, 1.72)
    ax.set_xlabel("$x$", fontsize=12)
    ax.set_ylabel("$f(x)$", fontsize=12)
    ax.legend(
        loc="upper right", frameon=True,
        facecolor=SURFACE, edgecolor=SPINE, fontsize=10.8, labelcolor=TEXT
    )
    plt.tight_layout(pad=0.6)
    fig.savefig(os.path.join(OUT_DIR, "cover.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 2. Section Divider Silhouettes (pure art curves for Slides 3 and 9)
# ---------------------------------------------------------------------------
def make_section_exp_art():
    bg_sec = "#071A26"
    fig, ax = plt.subplots(figsize=(6.2, 5.5), dpi=300)
    fig.patch.set_facecolor(bg_sec)
    ax.set_facecolor(bg_sec)
    x = np.linspace(0, 6.5, 500)
    for lam, a in [(0.45, 0.35), (0.85, 0.65), (1.45, 1.0)]:
        y = lam * np.exp(-lam * x)
        ax.fill_between(x, 0, y, color=EXP_HI, alpha=0.06 * a)
        ax.plot(x, y, color=EXP_HI, lw=2.6 * a + 0.6, alpha=a)
    ax.set_xlim(0, 6.5)
    ax.set_ylim(0, 1.65)
    ax.axis("off")
    plt.tight_layout(pad=0)
    fig.savefig(os.path.join(OUT_DIR, "sec_exp.png"), dpi=300, facecolor=bg_sec)
    plt.close(fig)


def make_section_par_art():
    bg_sec = "#1F0E08"
    fig, ax = plt.subplots(figsize=(6.2, 5.5), dpi=300)
    fig.patch.set_facecolor(bg_sec)
    ax.set_facecolor(bg_sec)
    x = np.linspace(1.0, 8.0, 500)
    for alp, a in [(1.16, 1.0), (1.8, 0.65), (2.8, 0.35)]:
        y = alp / (x ** (alp + 1))
        ax.fill_between(x, 0, y, color=PAR_HI, alpha=0.06 * a)
        ax.plot(x, y, color=PAR_HI, lw=2.6 * a + 0.6, alpha=a)
    ax.set_xlim(0.7, 8.0)
    ax.set_ylim(0, 3.0)
    ax.axis("off")
    plt.tight_layout(pad=0)
    fig.savefig(os.path.join(OUT_DIR, "sec_par.png"), dpi=300, facecolor=bg_sec)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 3. Slide 4: Poisson Process -> Exponential Timeline (Dark luminous)
# ---------------------------------------------------------------------------
def make_poisson_timeline():
    fig, ax = plt.subplots(figsize=(11.6, 2.35), dpi=300)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    events = [0.0, 1.75, 4.15, 5.65, 8.15, 10.10]
    y0 = 0.48

    ax.annotate(
        "", xy=(11.15, y0), xytext=(-0.25, y0),
        arrowprops=dict(arrowstyle="->", lw=2.4, color=TEXT_SEC)
    )
    ax.text(11.28, y0, "Tiempo ($t$)", fontsize=11.5, color=TEXT, fontweight="bold", va="center")

    for i, ev in enumerate(events):
        if i == 0:
            ax.plot([ev, ev], [y0 - 0.11, y0 + 0.11], color=MUTED, lw=2.2)
            ax.text(ev, y0 - 0.24, r"$t_0 = 0$", ha="center", fontsize=10.5, color=MUTED)
        else:
            ax.scatter([ev], [y0], s=220, color=EXP_HI, alpha=0.22, zorder=4)
            ax.scatter([ev], [y0], s=85, color=EXP_HI, edgecolors=TEXT, linewidths=1.3, zorder=5)
            ax.text(ev, y0 - 0.24, f"Evento {i}", ha="center", fontsize=10.0, color="#BAE6FD", fontweight="bold")

    labels = [r"$X_1$", r"$X_2$", r"$X_3$", r"$X_4$", r"$X_5$"]
    for i in range(len(events) - 1):
        a, b = events[i], events[i + 1]
        mid = (a + b) / 2
        bh = y0 + 0.22
        ax.annotate(
            "", xy=(b - 0.10, bh), xytext=(a + 0.10, bh),
            arrowprops=dict(arrowstyle="<->", lw=1.6, color=EXP_MAIN)
        )
        ax.text(mid, bh + 0.08, labels[i], ha="center", va="bottom", fontsize=13.5, color=EXP_HI, fontweight="bold")

    ax.set_xlim(-0.5, 12.6)
    ax.set_ylim(0.05, 1.00)
    ax.axis("off")
    plt.tight_layout(pad=0.1)
    fig.savefig(os.path.join(OUT_DIR, "poisson_timeline.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 4. Slide 5: Exponential PDF & CDF (2-panel dark luminous)
# ---------------------------------------------------------------------------
def make_exp_pdf_cdf():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.3, 5.4), dpi=300, sharex=True)
    fig.patch.set_facecolor(BG)
    x = np.linspace(0, 6.0, 500)
    params = [
        (0.5, "#7DD3FC", r"$\lambda = 0.5\ (\mu = 2.0)$"),
        (1.0, EXP_HI,    r"$\lambda = 1.0\ (\mu = 1.0)$"),
        (2.0, "#F8FAFC", r"$\lambda = 2.0\ (\mu = 0.5)$"),
    ]

    for lam, col, lab in params:
        glow_plot(ax1, x, lam * np.exp(-lam * x), col, lw=2.3, label=lab)
        ax1.scatter([0], [lam], color=col, s=36, zorder=6)
        glow_plot(ax2, x, 1 - np.exp(-lam * x), col, lw=2.3, label=lab)
        ax2.scatter([1.0 / lam], [1 - np.exp(-1)], color=col, s=42, zorder=6)

    ax2.axhline(1 - np.exp(-1), color=MUTED, ls=":", lw=1.1)
    ax2.text(5.92, 0.66, r"$F(\mu) = 1 - e^{-1} \approx 0.632$", ha="right", fontsize=9.8, color=TEXT_SEC)

    style_dark_ax(ax1)
    style_dark_ax(ax2)
    ax1.set_title(r"Densidad $f(x) = \lambda e^{-\lambda x}$", fontsize=12.5, fontweight="bold", pad=8)
    ax1.set_ylabel("$f(x)$", fontsize=11)
    ax1.set_ylim(0, 2.2)
    ax1.legend(frameon=True, facecolor=SURFACE, edgecolor=SPINE, fontsize=9.8, loc="upper right", labelcolor=TEXT)

    ax2.set_title(r"Acumulada $F(x) = 1 - e^{-\lambda x}$", fontsize=12.5, fontweight="bold", pad=8)
    ax2.set_ylabel("$F(x)$", fontsize=11)
    ax2.set_xlabel("$x$", fontsize=11)
    ax2.set_ylim(0, 1.08)
    ax2.set_xlim(0, 6.0)

    plt.tight_layout(h_pad=1.0)
    fig.savefig(os.path.join(OUT_DIR, "exp_pdf_cdf.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 5. Slide 6: Memoryless Proof Visual (Dark luminous)
# ---------------------------------------------------------------------------
def make_exp_memoryless():
    fig, ax = plt.subplots(figsize=(6.1, 3.45), dpi=300)
    fig.patch.set_facecolor(BG)
    lam, s, t = 0.5, 2.0, 1.5
    x = np.linspace(0, 8.0, 500)
    y = lam * np.exp(-lam * x)

    glow_plot(ax, x, y, EXP_HI, lw=2.5, label=r"$f(x)$ original ($\lambda = 0.5$)")

    x_mid = x[(x >= s) & (x <= s + t)]
    ax.fill_between(x_mid, 0, lam * np.exp(-lam * x_mid), color=EXP_HI, alpha=0.18, label=r"$P(s < X \leq s+t)$")

    x_st = x[x >= s + t]
    ax.fill_between(x_st, 0, lam * np.exp(-lam * x_st), color=EXP_MAIN, alpha=0.45, label=r"$P(X > s+t)$")

    x_cond = x[x >= s]
    y_cond = lam * np.exp(-lam * (x_cond - s))
    glow_plot(ax, x_cond, y_cond, PAR_HI, lw=2.2, ls="--", label=r"$f(x \mid X > s)$ reescalada")

    ax.plot([s, s], [0, 0.505], color=TEXT_SEC, ls=":", lw=1.3)
    ax.plot([s + t, s + t], [0, 0.505], color=EXP_HI, ls=":", lw=1.3)
    ax.text(s, 0.522, "$s$", ha="center", va="bottom", fontsize=11.5, fontweight="bold", color=TEXT)
    ax.text(s + t, 0.522, "$s + t$", ha="center", va="bottom", fontsize=11.5, fontweight="bold", color=EXP_HI)

    ax.annotate(
        "Idéntica a la curva\ndesde $x = 0$",
        xy=(3.2, lam * np.exp(-lam * 1.2)), xytext=(4.45, 0.24),
        fontsize=9.8, color="#FED7AA", fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=PAR_HI, lw=1.4),
    )

    style_dark_ax(ax)
    ax.set_xlim(0, 8.0)
    ax.set_ylim(0, 0.58)
    ax.set_xlabel("$x$ (tiempo)", fontsize=10.5)
    ax.set_ylabel("Densidad", fontsize=10.5)
    ax.legend(frameon=True, facecolor=SURFACE, edgecolor=SPINE, fontsize=8.8, loc="upper right", labelcolor=TEXT)
    plt.tight_layout(pad=0.4)
    fig.savefig(os.path.join(OUT_DIR, "exp_memoryless.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 6. Slide 7: Exponential Worked Exercise Part 1 Chart
# ---------------------------------------------------------------------------
def make_exp_ex1():
    fig, ax = plt.subplots(figsize=(5.7, 4.45), dpi=300)
    fig.patch.set_facecolor(BG)
    lam = 0.1
    x = np.linspace(0, 38, 600)
    y = lam * np.exp(-lam * x)

    glow_plot(ax, x, y, TEXT, lw=2.4, label=r"$X \sim \mathrm{Exp}(\lambda = 0.1)$")

    x1 = x[x <= 5]
    ax.fill_between(x1, 0, lam * np.exp(-lam * x1), color=EXP_HI, alpha=0.35, label=r"$P(X \leq 5) = 39.35\%$")

    x2 = x[x >= 15]
    ax.fill_between(x2, 0, lam * np.exp(-lam * x2), color=PAR_HI, alpha=0.38, label=r"$P(X > 15) = 22.31\%$")

    ax.axvline(10, color=EXP_HI, ls="--", lw=1.4, alpha=0.85)
    ax.text(10.6, 0.088, r"$\mu = 10\ \mathrm{min}$", color=EXP_HI, fontsize=10.5, fontweight="bold")

    ax.annotate(
        "39.35%", xy=(2.4, 0.042), xytext=(5.5, 0.068),
        fontsize=11.5, fontweight="bold", color="#BAE6FD",
        arrowprops=dict(arrowstyle="->", color=EXP_HI, lw=1.4),
    )
    ax.annotate(
        "22.31%", xy=(19.5, 0.009), xytext=(22.0, 0.036),
        fontsize=11.5, fontweight="bold", color="#FED7AA",
        arrowprops=dict(arrowstyle="->", color=PAR_HI, lw=1.4),
    )

    style_dark_ax(ax)
    ax.set_title("Áreas de probabilidad · Soporte técnico", fontsize=12, fontweight="bold", pad=8)
    ax.set_xlabel("Tiempo entre llamadas $x$ (min)", fontsize=10.5)
    ax.set_ylabel("$f(x)$", fontsize=10.5)
    ax.set_xlim(0, 38)
    ax.set_ylim(0, 0.108)
    ax.legend(frameon=True, facecolor=SURFACE, edgecolor=SPINE, fontsize=9.5, loc="upper right", labelcolor=TEXT)
    plt.tight_layout(pad=0.5)
    fig.savefig(os.path.join(OUT_DIR, "exp_ex1.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 7. Slide 8: Exponential Worked Exercise Part 2 Chart (Memoryless + Median vs Mean)
# ---------------------------------------------------------------------------
def make_exp_ex2():
    fig, ax = plt.subplots(figsize=(5.7, 4.45), dpi=300)
    fig.patch.set_facecolor(BG)
    lam = 0.1
    x = np.linspace(0, 34, 600)
    y = lam * np.exp(-lam * x)

    glow_plot(ax, x, y, EXP_HI, lw=2.3, label=r"$f(x)$ original ($\lambda = 0.1$)")

    # Rescaled from x = 10
    x_c = x[x >= 10]
    y_c = lam * np.exp(-lam * (x_c - 10))
    glow_plot(ax, x_c, y_c, PAR_HI, lw=2.1, ls="--", label=r"Reinicio en $t = 10\ \mathrm{min}$")

    # Shade X > 15 under conditional curve (60.65%)
    x_c15 = x[x >= 15]
    ax.fill_between(x_c15, 0, lam * np.exp(-lam * (x_c15 - 10)), color=PAR_HI, alpha=0.28,
                    label=r"$P(X > 15 \mid X > 10) = 60.65\%$")

    # Median vs Mean lines
    med = np.log(2) / lam
    ax.plot([med, med], [0, 0.082], color="#A7F3D0", ls=":", lw=1.7)
    ax.text(med - 0.5, 0.084, r"$\mathrm{Me}=6.93$", ha="right", color="#A7F3D0", fontsize=9.8, fontweight="bold")
    ax.plot([10, 10], [0, 0.102], color=TEXT_SEC, ls=":", lw=1.4)
    ax.text(10.4, 0.101, r"$\mu = 10$", ha="left", color=TEXT, fontsize=9.8, fontweight="bold")

    ax.annotate(
        "60.65%\n(igual a $P(X > 5)$)",
        xy=(19.0, 0.025), xytext=(20.2, 0.056),
        fontsize=10.2, fontweight="bold", color="#FED7AA",
        arrowprops=dict(arrowstyle="->", color=PAR_HI, lw=1.4),
    )

    style_dark_ax(ax)
    ax.set_title("Falta de memoria y mediana vs. media", fontsize=12, fontweight="bold", pad=8)
    ax.set_xlabel("Tiempo $x$ (min)", fontsize=10.5)
    ax.set_ylabel("Densidad", fontsize=10.5)
    ax.set_xlim(0, 34)
    ax.set_ylim(0, 0.112)
    ax.legend(frameon=True, facecolor=SURFACE, edgecolor=SPINE, fontsize=8.8, loc="upper right", labelcolor=TEXT)
    plt.tight_layout(pad=0.5)
    fig.savefig(os.path.join(OUT_DIR, "exp_ex2.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 8. Slide 10: Pareto Lorenz Curve (Dark luminous)
# ---------------------------------------------------------------------------
def make_pareto_lorenz():
    fig, ax = plt.subplots(figsize=(5.9, 4.75), dpi=300)
    fig.patch.set_facecolor(BG)
    u = np.linspace(0, 1, 500)

    ax.plot(u * 100, u * 100, color=MUTED, ls="--", lw=1.3, label="Igualdad perfecta ($G = 0$)")

    curves = [
        (3.0, "#7DD3FC", r"$\alpha = 3.0\ (G = 0.20)$"),
        (1.5, PAR_SOFT,  r"$\alpha = 1.5\ (G = 0.50)$"),
        (np.log(5) / np.log(4), PAR_HI, r"$\alpha = 1.161$ (Regla 80/20, $G = 0.76$)"),
    ]
    for a, col, lab in curves:
        L = 1 - (1 - u) ** (1 - 1 / a)
        glow_plot(ax, u * 100, L * 100, col, lw=2.8 if a < 1.2 else 2.0, label=lab)

    ax.scatter([80], [20], color=PAR_HI, s=85, edgecolors=TEXT, linewidths=1.5, zorder=6)
    ax.plot([80, 80], [0, 20], color=PAR_HI, ls=":", lw=1.4)
    ax.plot([0, 80], [20, 20], color=PAR_HI, ls=":", lw=1.4)

    ax.annotate(
        "El 20% superior concentra\nel 80% del total",
        xy=(80, 20), xytext=(20, 44),
        fontsize=10.2, fontweight="bold", color="#FED7AA",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="#2A160D", edgecolor=PAR_HI, lw=1.1),
        arrowprops=dict(arrowstyle="->", color=PAR_HI, lw=1.5),
    )

    style_dark_ax(ax)
    ax.set_title("Curva de Lorenz en la distribución de Pareto", fontsize=12, fontweight="bold", pad=8)
    ax.set_xlabel("% acumulado de la población (menor a mayor)", fontsize=10.2)
    ax.set_ylabel("% acumulado del total", fontsize=10.2)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.legend(frameon=True, facecolor=SURFACE, edgecolor=SPINE, fontsize=9.0, loc="upper left", labelcolor=TEXT)
    plt.tight_layout(pad=0.5)
    fig.savefig(os.path.join(OUT_DIR, "pareto_lorenz.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 9. Slide 11: Pareto PDF & Log-Log Survival (Dark luminous)
# ---------------------------------------------------------------------------
def make_pareto_pdf_loglog():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.3, 5.4), dpi=300)
    fig.patch.set_facecolor(BG)
    xm = 1.0
    x_lin = np.linspace(xm, 6.0, 500)
    x_log = np.logspace(0, 2.2, 400)

    params = [
        (1.16, PAR_HI,    r"$\alpha = 1.16$ (cola muy pesada)"),
        (2.0,  PAR_SOFT,  r"$\alpha = 2.0$ (varianza infinita)"),
        (3.5,  "#F8FAFC", r"$\alpha = 3.5$ (momentos finitos)"),
    ]
    for a, col, lab in params:
        glow_plot(ax1, x_lin, a * (xm ** a) / (x_lin ** (a + 1)), col, lw=2.3, label=lab)
        glow_plot(ax2, x_log, (xm / x_log) ** a, col, lw=2.3, label=lab)

    ax1.axvline(xm, color=MUTED, ls=":", lw=1.2)
    ax1.text(1.10, 3.2, r"$x_m = 1$", color=TEXT_SEC, fontsize=10, fontweight="bold")

    style_dark_ax(ax1)
    style_dark_ax(ax2)
    ax1.set_title(r"Densidad $f(x) = \alpha x_m^\alpha / x^{\alpha+1}$ ($x_m = 1$)", fontsize=12, fontweight="bold", pad=7)
    ax1.set_ylabel("$f(x)$", fontsize=10.5)
    ax1.set_xlabel("$x$", fontsize=10)
    ax1.set_xlim(0.7, 6.0)
    ax1.set_ylim(0, 3.75)
    ax1.legend(frameon=True, facecolor=SURFACE, edgecolor=SPINE, fontsize=9.2, loc="upper right", labelcolor=TEXT)

    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set_title(r"Supervivencia $S(x)$ en escala log-log (recta de pendiente $-\alpha$)", fontsize=11.6, fontweight="bold", pad=7)
    ax2.set_ylabel("$P(X > x)$", fontsize=10.5)
    ax2.set_xlabel("$x$ (escala logarítmica)", fontsize=10)
    ax2.set_xlim(1, 150)
    ax2.set_ylim(1e-6, 1.4)

    plt.tight_layout(h_pad=1.0)
    fig.savefig(os.path.join(OUT_DIR, "pareto_pdf_loglog.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 10. Slide 13: Pareto Exercise Part 1 Chart (PDF + Tail P(X > 20))
# ---------------------------------------------------------------------------
def make_pareto_ex1():
    fig, ax = plt.subplots(figsize=(5.7, 4.45), dpi=300)
    fig.patch.set_facecolor(BG)
    xm, alpha = 10.0, 2.5
    x = np.linspace(xm, 52.0, 600)
    y = alpha * (xm ** alpha) / (x ** (alpha + 1))

    glow_plot(ax, x, y, TEXT, lw=2.4, label=r"$X \sim \mathrm{Pareto}(10,\ 2.5)$")

    xt = x[x >= 20.0]
    ax.fill_between(xt, 0, alpha * (xm ** alpha) / (xt ** (alpha + 1)),
                    color=PAR_HI, alpha=0.40, label=r"$P(X > 20) = 17.68\%$")

    mu = alpha * xm / (alpha - 1)
    ax.axvline(mu, color=EXP_HI, ls="--", lw=1.6)
    ax.text(mu + 0.9, 0.215, rf"$\mu = {mu:.2f}\ \mathrm{{M}}$", color=EXP_HI, fontsize=10.5, fontweight="bold")
    ax.axvline(xm, color=MUTED, ls=":", lw=1.2)
    ax.text(10.5, 0.242, r"$x_m = 10$", color=TEXT_SEC, fontsize=9.8)

    ax.annotate(
        "17.68% superan\n20 millones",
        xy=(24.0, 0.011), xytext=(26.0, 0.088),
        fontsize=10.5, fontweight="bold", color="#FED7AA",
        arrowprops=dict(arrowstyle="->", color=PAR_HI, lw=1.5),
    )

    style_dark_ax(ax)
    ax.set_title("Severidad de siniestros graves (en millones)", fontsize=12, fontweight="bold", pad=8)
    ax.set_xlabel("Monto $x$ (millones)", fontsize=10.5)
    ax.set_ylabel("$f(x)$", fontsize=10.5)
    ax.set_xlim(8, 52)
    ax.set_ylim(0, 0.27)
    ax.legend(frameon=True, facecolor=SURFACE, edgecolor=SPINE, fontsize=9.5, loc="upper right", labelcolor=TEXT)
    plt.tight_layout(pad=0.5)
    fig.savefig(os.path.join(OUT_DIR, "pareto_ex1.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 11. Slide 14: Pareto Exercise Part 2 Chart (CDF + Quantile x_0.95)
# ---------------------------------------------------------------------------
def make_pareto_ex2():
    fig, ax = plt.subplots(figsize=(5.7, 4.45), dpi=300)
    fig.patch.set_facecolor(BG)
    xm, alpha = 10.0, 2.5
    x = np.linspace(xm, 52.0, 600)
    F = 1 - (xm / x) ** alpha
    q95 = xm * (0.05 ** (-1.0 / alpha))
    med = xm * (2.0 ** (1.0 / alpha))

    glow_plot(ax, x, F * 100, PAR_HI, lw=2.6, label=r"$F(x) = 1 - (10/x)^{2.5}$")

    # Mark 95th percentile
    ax.plot([10, q95], [95, 95], color=EXP_HI, ls="--", lw=1.3)
    ax.plot([q95, q95], [0, 95], color=EXP_HI, ls="--", lw=1.3)
    ax.scatter([q95], [95], color=EXP_HI, s=80, edgecolors=TEXT, linewidths=1.4, zorder=6)

    # Mark median
    ax.plot([10, med], [50, 50], color=MUTED, ls=":", lw=1.2)
    ax.plot([med, med], [0, 50], color=MUTED, ls=":", lw=1.2)
    ax.scatter([med], [50], color="#A7F3D0", s=65, zorder=6)

    ax.annotate(
        rf"Percentil 95: $x_{{0.95}} = {q95:.2f}\ \mathrm{{M}}$" + "\n(solo 5% supera este monto)",
        xy=(q95, 95), xytext=(22.5, 62),
        fontsize=10.0, fontweight="bold", color="#BAE6FD",
        bbox=dict(boxstyle="round,pad=0.38", facecolor="#0C2438", edgecolor=EXP_HI, lw=1.1),
        arrowprops=dict(arrowstyle="->", color=EXP_HI, lw=1.5),
    )
    ax.text(med + 0.8, 45, rf"$\mathrm{{Me}} = {med:.2f}\ \mathrm{{M}}$", color="#A7F3D0", fontsize=9.8, fontweight="bold")

    style_dark_ax(ax)
    ax.set_title("Función acumulada $F(x)$ y cálculo de cuantiles", fontsize=12, fontweight="bold", pad=8)
    ax.set_xlabel("Monto del siniestro $x$ (millones)", fontsize=10.5)
    ax.set_ylabel("Probabilidad acumulada (%)", fontsize=10.5)
    ax.set_xlim(9, 52)
    ax.set_ylim(0, 105)
    ax.legend(frameon=True, facecolor=SURFACE, edgecolor=SPINE, fontsize=9.5, loc="lower right", labelcolor=TEXT)
    plt.tight_layout(pad=0.5)
    fig.savefig(os.path.join(OUT_DIR, "pareto_ex2.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 12. Slide 15: Transformation X ~ Exp(alpha) -> Y = e^X ~ Pareto(1, alpha)
# ---------------------------------------------------------------------------
def make_transformation():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.3, 3.6), dpi=300)
    fig.patch.set_facecolor(BG)
    alpha, xm = 2.0, 1.0

    x = np.linspace(0, 3.0, 400)
    fx = alpha * np.exp(-alpha * x)
    glow_plot(ax1, x, fx, EXP_HI, lw=2.4)
    ax1.fill_between(x, 0, fx, color=EXP_HI, alpha=0.14)
    xh = x[x >= 1.0]
    ax1.fill_between(xh, 0, alpha * np.exp(-alpha * xh), color=EXP_HI, alpha=0.42)
    ax1.text(1.45, 0.55, r"$P(X > 1) = e^{-2}$" + "\n$= 13.53\\%$", fontsize=9.5, color="#BAE6FD", fontweight="bold")
    style_dark_ax(ax1)
    ax1.set_title(r"$X \sim \mathrm{Exp}(\alpha = 2)$", fontsize=11.5, fontweight="bold", color=EXP_HI)
    ax1.set_xlabel("$x$", fontsize=10)
    ax1.set_ylabel("$f_X(x)$", fontsize=10)
    ax1.set_xlim(0, 3.0)
    ax1.set_ylim(0, 2.2)

    y = np.linspace(1.0, 9.0, 400)
    fy = alpha / (y ** (alpha + 1))
    glow_plot(ax2, y, fy, PAR_HI, lw=2.4)
    ax2.fill_between(y, 0, fy, color=PAR_HI, alpha=0.14)
    yh = y[y >= np.e]
    ax2.fill_between(yh, 0, alpha / (yh ** (alpha + 1)), color=PAR_HI, alpha=0.42)
    ax2.text(3.7, 0.55, r"$P(Y > e) = e^{-2}$" + "\n$= 13.53\\%$", fontsize=9.5, color="#FED7AA", fontweight="bold")
    style_dark_ax(ax2)
    ax2.set_title(r"$Y = e^X \sim \mathrm{Pareto}(1, 2)$", fontsize=11.5, fontweight="bold", color=PAR_HI)
    ax2.set_xlabel("$y = e^x$", fontsize=10)
    ax2.set_ylabel("$f_Y(y)$", fontsize=10)
    ax2.set_xlim(0.7, 9.0)
    ax2.set_ylim(0, 2.2)

    plt.tight_layout(w_pad=1.2)
    fig.savefig(os.path.join(OUT_DIR, "exp_to_pareto.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 13. Slide 16: Tail Comparison (Matched Mean mu = 2)
# ---------------------------------------------------------------------------
def make_tail_comparison():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.5, 5.35), dpi=300)
    fig.patch.set_facecolor(BG)

    x_lin = np.linspace(1.0, 22.0, 600)
    s_exp = np.exp(-0.5 * x_lin)
    s_par = (1.0 / x_lin) ** 2

    ax1.set_yscale("log")
    glow_plot(ax1, x_lin, s_exp, EXP_HI, lw=2.5, label=r"Exponencial ($\lambda = 0.5,\ \mu = 2$)")
    glow_plot(ax1, x_lin, s_par, PAR_HI, lw=2.5, label=r"Pareto ($x_m = 1,\ \alpha = 2,\ \mu = 2$)")

    xc = 8.613
    ax1.scatter([xc], [np.exp(-0.5 * xc)], color=TEXT, s=55, zorder=6)
    ax1.annotate(
        r"Cruce ($x \approx 8.6$)",
        xy=(xc, np.exp(-0.5 * xc)), xytext=(10.8, 0.14),
        fontsize=9.8, fontweight="bold", color=TEXT,
        arrowprops=dict(arrowstyle="->", color=TEXT_SEC, lw=1.3),
    )
    ax1.annotate(
        "55× mayor en $x = 20$",
        xy=(20.0, 0.0028), xytext=(14.4, 0.055),
        fontsize=9.8, fontweight="bold", color="#FED7AA",
        arrowprops=dict(arrowstyle="->", color=PAR_HI, lw=1.4),
    )
    style_dark_ax(ax1)
    ax1.set_title("Supervivencia $P(X > x)$ · Escala semi-log", fontsize=11.8, fontweight="bold", pad=7)
    ax1.set_ylabel("$P(X > x)$ (log)", fontsize=10)
    ax1.set_xlabel("$x$ (lineal)", fontsize=9.8)
    ax1.set_xlim(1, 22)
    ax1.set_ylim(1e-5, 1.3)
    ax1.legend(frameon=True, facecolor=SURFACE, edgecolor=SPINE, fontsize=9.0, loc="lower left", labelcolor=TEXT)

    x_ll = np.logspace(0, 1.7, 500)
    ax2.set_xscale("log")
    ax2.set_yscale("log")
    glow_plot(ax2, x_ll, np.exp(-0.5 * x_ll), EXP_HI, lw=2.5, label="Exponencial (cae bruscamente)")
    glow_plot(ax2, x_ll, (1.0 / x_ll) ** 2, PAR_HI, lw=2.5, label="Pareto (recta de pendiente −2)")
    style_dark_ax(ax2)
    ax2.set_title("Supervivencia $P(X > x)$ · Escala log-log", fontsize=11.8, fontweight="bold", pad=7)
    ax2.set_ylabel("$P(X > x)$ (log)", fontsize=10)
    ax2.set_xlabel("$x$ (log)", fontsize=9.8)
    ax2.set_xlim(1, 50)
    ax2.set_ylim(1e-9, 1.4)
    ax2.legend(frameon=True, facecolor=SURFACE, edgecolor=SPINE, fontsize=9.0, loc="lower left", labelcolor=TEXT)

    plt.tight_layout(h_pad=1.0)
    fig.savefig(os.path.join(OUT_DIR, "tail_comparison.png"), dpi=300, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 14. Crisp Transparent STIX Math Equations (for Obsidian Canvas)
# ---------------------------------------------------------------------------
def make_equations():
    eqs = [
        # Slide 5: Exponential functions
        ("eq_exp_pdf.png",  r"$f(x) = \lambda e^{-\lambda x}, \quad x \geq 0$", 21, EXP_HI),
        ("eq_exp_cdf.png",  r"$F(x) = 1 - e^{-\lambda x}, \quad x \geq 0$", 21, EXP_HI),
        ("eq_exp_surv.png", r"$S(x) = P(X > x) = e^{-\lambda x}$", 21, EXP_HI),
        ("eq_exp_haz.png",  r"$h(x) = \frac{f(x)}{S(x)} = \lambda \quad (\mathrm{constante})$", 20, EXP_HI),

        # Slide 6: Exponential moments + memoryless
        ("eq_exp_mean.png", r"$\mu = \frac{1}{\lambda}$", 26, TEXT),
        ("eq_exp_var.png",  r"$\sigma^2 = \frac{1}{\lambda^2}$", 26, TEXT),
        ("eq_exp_med.png",  r"$\mathrm{Me} = \frac{\ln 2}{\lambda}$", 26, TEXT),
        ("eq_exp_skew.png", r"$g_1 = 2,\ \ \kappa = 6$", 23, TEXT),
        ("eq_exp_mem.png",  r"$P(X > s + t \mid X > s) = \frac{e^{-\lambda(s+t)}}{e^{-\lambda s}} = e^{-\lambda t} = P(X > t)$", 18.5, EXP_HI),

        # Slide 7: Exp Exercise Part 1
        ("eq_ex1_p1.png", r"$\mu = \frac{1}{\lambda} = 10 \;\Longrightarrow\; \lambda = \frac{1}{10} = 0.1\ \mathrm{min}^{-1}$", 17.5, EXP_HI),
        ("eq_ex1_p2.png", r"$P(X \leq 5) = F(5) = 1 - e^{-0.1(5)} = 1 - e^{-0.5} \approx 0.3935$", 16.5, TEXT),
        ("eq_ex1_p3.png", r"$P(X > 15) = S(15) = e^{-0.1(15)} = e^{-1.5} \approx 0.2231$", 16.5, PAR_SOFT),

        # Slide 8: Exp Exercise Part 2
        ("eq_ex1_p4a.png", r"$P(X > 15 \mid X > 10) = \frac{P(X > 15)}{P(X > 10)} = \frac{e^{-1.5}}{e^{-1.0}} = e^{-0.5} \approx 0.6065$", 16.0, PAR_HI),
        ("eq_ex1_p4b.png", r"\mathrm{Atajo\ sin\ memoria:}\quad P(X > 10 + 5 \mid X > 10) = P(X > 5) = e^{-0.5}", 15.0, EXP_HI),
        ("eq_ex1_p5.png",  r"$F(\mathrm{Me}) = 0.5 \;\Longrightarrow\; \mathrm{Me} = \frac{\ln 2}{0.1} \approx 6.93\ \mathrm{min}$", 16.5, "#A7F3D0"),

        # Slide 11: Pareto functions
        ("eq_par_pdf.png",  r"$f(x) = \frac{\alpha\, x_m^{\alpha}}{x^{\alpha + 1}}, \quad x \geq x_m$", 21.5, PAR_HI),
        ("eq_par_cdf.png",  r"$F(x) = 1 - \left(\frac{x_m}{x}\right)^{\alpha}, \quad x \geq x_m$", 20.5, PAR_HI),
        ("eq_par_surv.png", r"$S(x) = \left(\frac{x_m}{x}\right)^{\alpha} \;\Rightarrow\; \ln S(x) = -\alpha \ln\!\left(\frac{x}{x_m}\right)$", 17.5, PAR_HI),
        ("eq_par_haz.png",  r"$h(x) = \frac{f(x)}{S(x)} = \frac{\alpha}{x} \quad (\mathrm{decreciente})$", 20.5, PAR_HI),

        # Slide 12: Pareto moments
        ("eq_par_mean.png", r"$E[X] = \frac{\alpha\, x_m}{\alpha - 1}, \quad \alpha > 1$", 22, TEXT),
        ("eq_par_var.png",  r"$\mathrm{Var}(X) = \frac{\alpha\, x_m^2}{(\alpha - 1)^2(\alpha - 2)}, \quad \alpha > 2$", 20, TEXT),
        ("eq_par_med.png",  r"$\mathrm{Me} = x_m \cdot 2^{1/\alpha}, \quad \alpha > 0$", 22, TEXT),

        # Slide 13: Pareto Exercise Part 1
        ("eq_ex2_p1.png", r"$E[X] = \frac{2.5 \cdot 10}{2.5 - 1} = \frac{25}{1.5} \approx 16.67\ \mathrm{M}$", 17.5, EXP_HI),
        ("eq_ex2_p2.png", r"$\sigma = \sqrt{\frac{2.5 \cdot 10^2}{(1.5)^2(0.5)}} = \sqrt{222.22} \approx 14.91\ \mathrm{M}$", 17.0, TEXT),
        ("eq_ex2_p3.png", r"$P(X > 20) = \left(\frac{10}{20}\right)^{2.5} = 0.5^{2.5} \approx 0.1768$", 17.5, PAR_HI),

        # Slide 14: Pareto Exercise Part 2
        ("eq_ex2_p4a.png", r"$1 - \left(\frac{10}{x_{0.95}}\right)^{2.5} = 0.95 \;\Longrightarrow\; \left(\frac{10}{x_{0.95}}\right)^{2.5} = 0.05$", 16.0, TEXT),
        ("eq_ex2_p4b.png", r"$x_{0.95} = 10 \cdot (0.05)^{-1/2.5} = 10 \cdot 20^{0.4} \approx 33.14\ \mathrm{M}$", 17.5, EXP_HI),
        ("eq_ex2_8020.png", r"$W(p) = p^{1 - 1/\alpha} \;\Rightarrow\; 0.2^{1 - 1/\alpha} = 0.8 \;\Rightarrow\; \alpha = \frac{\ln 5}{\ln 4} \approx 1.161$", 16.0, PAR_HI),

        # Slide 15: Transformation & MLE
        ("eq_trans_hero.png",  r"$X \sim \mathrm{Exp}(\alpha) \quad \Longleftrightarrow \quad Y = x_m\, e^{X} \sim \mathrm{Pareto}(x_m, \alpha)$", 22, TEXT),
        ("eq_trans_proof.png", r"$P(Y \leq y) = P\!\left(X \leq \ln\frac{y}{x_m}\right) = 1 - e^{-\alpha \ln(y/x_m)} = 1 - \left(\frac{x_m}{y}\right)^{\alpha}$", 15.8, TEXT_SEC),
        ("eq_trans_mle.png",   r"$\hat{\alpha}_{\mathrm{MLE}} = \frac{n}{\sum_{i=1}^{n} \ln(y_i / x_m)}, \qquad \hat{x}_m = \min_i\, y_i$", 18.0, EXP_HI),
    ]
    for fname, tex, fsize, col in eqs:
        if not tex.startswith("$"):
            tex = f"${tex}$"
        render_eq(fname, tex, fontsize=fsize, color=col)


if __name__ == "__main__":
    make_cover()
    make_section_exp_art()
    make_section_par_art()
    make_poisson_timeline()
    make_exp_pdf_cdf()
    make_exp_memoryless()
    make_exp_ex1()
    make_exp_ex2()
    make_pareto_lorenz()
    make_pareto_pdf_loglog()
    make_pareto_ex1()
    make_pareto_ex2()
    make_transformation()
    make_tail_comparison()
    make_equations()
    print(f"Generated {len(os.listdir(OUT_DIR))} dark-keynote assets in {OUT_DIR}")
