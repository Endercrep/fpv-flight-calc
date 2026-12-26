"""16:9 klasik akademik grafik üreticisi (AUW taraması ve datasheet karşılaştırması)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from model import load_inputs, evaluate_datasheet_efficiency, sweep_auw

KOK = Path(__file__).resolve().parent.parent
GORSEL_DIR = KOK / "gorsel"

# Stil 1 — Klasik Akademik / Makale paleti
BG = "#FFFFFF"
INK = "#1A1A1A"
MUTED = "#4A5568"
GRID = "#D8DCE2"
SPINE = "#2B2B2B"
NAVY = "#1D3557"
BRICK = "#9B2226"

# 12.8 x 7.2 inc @ 250 DPI = tam 3200 x 1800 px (16:9)
FIG_SIZE = (12.8, 7.2)
OUT_DPI = 250


def _setup_style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",  # İstersen "DejaVu Serif" yapabilirsin
        "mathtext.fontset": "cm",
        "font.size": 10,
        "text.color": INK,
        "axes.labelcolor": INK,
        "axes.edgecolor": SPINE,
        "axes.linewidth": 0.9,
        "axes.facecolor": BG,
        "xtick.color": INK,
        "ytick.color": INK,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "figure.facecolor": BG,
        "savefig.facecolor": BG,
        "legend.frameon": True,
        "legend.facecolor": "#FFFFFF",
        "legend.edgecolor": "#C8CED6",
        "legend.framealpha": 0.95,
    })


def _clean_ax(ax):
    ax.grid(True, which="major", color=GRID, linewidth=0.65, linestyle="-")
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color(SPINE)
        spine.set_linewidth(0.85)


def _subtitle_from_cfg(cfg):
    bat = cfg["battery"]
    drone = cfg["drone"]
    s = bat["cells_series"]
    mah = bat["capacity_mah"]
    fu = int(round(bat["usable_fraction"] * 100))
    r_cell = bat["cell_internal_resistance_mohm"]
    i_aux = drone["aux_current_a"]
    return (
        f"{s}S {mah:.0f} mAh LiPo (%{fu} kullanılabilir kapasite, "
        f"R_hücre = {r_cell:.0f} mΩ, I_aux = {i_aux:.2f} A)"
    )


def plot_auw_sweep(cfg, df):
    sw_lin = sweep_auw(cfg, df, extrap_method="linear")
    sw_mom = sweep_auw(cfg, df, extrap_method="momentum")

    auw = sw_lin["auw_g"].to_numpy()
    t_lin = sw_lin["flight_time_min"].to_numpy()
    t_mom = sw_mom["flight_time_min"].to_numpy()
    tw = sw_lin["tw_ratio"].to_numpy()

    auw_base = cfg["drone"]["auw_base_g"]
    n_m = cfg["geometry_and_env"]["motor_count"]
    auw_interp_start = float(df["thrust_g"].min()) * n_m

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=FIG_SIZE, dpi=OUT_DPI)
    fig.subplots_adjust(left=0.075, right=0.965, top=0.805, bottom=0.145, wspace=0.22)

    # Sol panel: Uçuş süresi ve ekstrapolasyon belirsizlik bandı
    _clean_ax(ax1)
    y_min = float(np.floor(min(t_lin.min(), 4.2)))
    y_max = float(np.ceil(t_mom.max() + 0.8))

    ax1.fill_between(
        auw, t_lin, t_mom,
        color=NAVY, alpha=0.10, linewidth=0,
        label="Ekstrapolasyon belirsizlik bandı",
    )
    ax1.plot(
        auw, t_lin, color=NAVY, lw=2.0, linestyle="-",
        marker="o", markersize=5.0, markerfacecolor=NAVY,
        label="Doğrusal taban (alt sınır)",
    )
    ax1.plot(
        auw, t_mom, color=BRICK, lw=1.8, linestyle="--",
        marker="s", markersize=4.5, markerfacecolor="#FFFFFF", markeredgewidth=1.4,
        label=r"Momentum ($T^{3/2}$) ölçeklemesi",
    )

    ax1.axvline(auw_base, color=MUTED, ls=":", lw=1.2)
    ax1.text(
        auw_base + 7, y_min + 0.2, f"Baz AUW\n({auw_base:.0f} g)",
        color=INK, fontsize=8.8, va="bottom", ha="left",
    )
    ax1.axvline(auw_interp_start, color=SPINE, ls="-.", lw=1.1, alpha=0.75)
    ax1.text(
        auw_interp_start - 7, y_min + 2.35,
        "%20 gaz sınırı\n(solu ekstrapolasyon)",
        color=MUTED, fontsize=8.5, va="bottom", ha="right",
    )

    ax1.set_title("(a) Kalkış Ağırlığı – Tahmini Uçuş Süresi", fontsize=11.5, fontweight="bold", pad=10)
    ax1.set_xlabel("Toplam Kalkış Ağırlığı, AUW (g)", fontsize=10.5, labelpad=6)
    ax1.set_ylabel("Tahmini Hover Uçuş Süresi (dk)", fontsize=10.5, labelpad=6)
    ax1.set_xlim(auw.min() - 15, auw.max() + 15)
    ax1.set_ylim(y_min, y_max)
    ax1.legend(loc="upper right", fontsize=8.7)

    # Sağ panel: Maksimum T/W oranı
    _clean_ax(ax2)
    ax2.plot(
        auw, tw, color=NAVY, lw=2.1, linestyle="-",
        marker="o", markersize=5.0, markerfacecolor=NAVY,
        label="Maks. T/W oranı",
    )
    ax2.axhline(5.0, color=BRICK, ls="--", lw=1.25, label="Tipik freestyle alt sınırı (5:1)")
    ax2.axvline(auw_base, color=MUTED, ls=":", lw=1.2)

    base_tw = float(np.interp(auw_base, auw, tw))
    ax2.scatter([auw_base], [base_tw], color=BRICK, zorder=5, s=42)
    ax2.annotate(
        f"Baz: T/W = {base_tw:.2f}",
        xy=(auw_base, base_tw),
        xytext=(24, 24),
        textcoords="offset points",
        color=INK,
        fontsize=9.0,
        fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=SPINE, lw=0.9),
    )

    ax2.set_title("(b) Kalkış Ağırlığı – Maksimum İtki-Ağırlık Oranı", fontsize=11.5, fontweight="bold", pad=10)
    ax2.set_xlabel("Toplam Kalkış Ağırlığı, AUW (g)", fontsize=10.5, labelpad=6)
    ax2.set_ylabel("İtki-Ağırlık Oranı, T/W (–)", fontsize=10.5, labelpad=6)
    ax2.set_xlim(auw.min() - 15, auw.max() + 15)
    ax2.set_ylim(0, max(tw) * 1.15)
    ax2.legend(loc="upper right", fontsize=8.7)

    motor = cfg["metadata"]["motor_model"]
    prop = cfg["metadata"]["propeller_model"]
    fig.suptitle(f"FPV Dron Performans Analizi — {motor} + {prop}", fontsize=13.5, fontweight="bold", y=0.945)
    fig.text(0.5, 0.892, _subtitle_from_cfg(cfg), ha="center", color=MUTED, fontsize=9.8)
    fig.text(
        0.965, 0.032,
        "Kaynak: T-Motor V2207 V3 Test Report | Endercrep/fpv-flight-calc",
        ha="right", color=MUTED, fontsize=8.2,
    )

    out_path = GORSEL_DIR / "tw_ve_ucus_suresi.png"
    fig.savefig(out_path, dpi=OUT_DPI)
    plt.close(fig)
    print(f"yazıldı: {out_path}")


def plot_theory_vs_datasheet(cfg, df):
    eff_df = evaluate_datasheet_efficiency(cfg, df)
    t_g = eff_df["thrust_g"].to_numpy()
    p_meas = eff_df["power_w"].to_numpy()
    p_ideal = eff_df["p_ideal_w"].to_numpy()
    eta_pct = eff_df["eta_tot"].to_numpy() * 100.0
    throttle = eff_df["throttle_pct"].to_numpy()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=FIG_SIZE, dpi=OUT_DPI)
    fig.subplots_adjust(left=0.075, right=0.965, top=0.805, bottom=0.145, wspace=0.22)

    # Sol panel: Ölçülen güç vs. ideal momentum alt sınırı
    _clean_ax(ax1)
    ax1.fill_between(
        t_g, p_ideal, p_meas,
        color=NAVY, alpha=0.08, linewidth=0,
        label="Toplam kayıp (pervane + motor + ESC)",
    )
    ax1.plot(
        t_g, p_meas, color=NAVY, lw=2.1, linestyle="-",
        marker="o", markersize=5.5, markerfacecolor=NAVY,
        label="Ölçülen elektriksel güç (datasheet)",
    )
    ax1.plot(
        t_g, p_ideal, color=BRICK, lw=1.9, linestyle="--",
        marker="s", markersize=4.8, markerfacecolor="#FFFFFF", markeredgewidth=1.4,
        label="İdeal momentum gücü (fiziksel alt sınır)",
    )

    for x, y, th in zip(t_g, p_meas, throttle):
        ax1.annotate(
            f"%{th:.0f}",
            xy=(x, y),
            xytext=(0, 9),
            textcoords="offset points",
            ha="center",
            color=MUTED,
            fontsize=8.6,
        )

    ax1.set_title("(a) Tek Motor: Ölçülen Güç – İdeal Momentum Sınırı", fontsize=11.5, fontweight="bold", pad=10)
    ax1.set_xlabel("Tek Motor İtkisi (g)", fontsize=10.5, labelpad=6)
    ax1.set_ylabel("Güç (W)", fontsize=10.5, labelpad=6)
    ax1.set_xlim(100, t_g.max() + 120)
    ax1.set_ylim(0, p_meas.max() * 1.15)
    ax1.legend(loc="upper left", fontsize=8.7)

    # Sağ panel: Gaz yüzdesine göre toplam elektriksel verim
    _clean_ax(ax2)
    ax2.plot(
        throttle, eta_pct, color=BRICK, lw=2.1, linestyle="-",
        marker="o", markersize=5.5, markerfacecolor=BRICK,
        label=r"Toplam verim ($\eta_{\mathrm{tot}} = P_{\mathrm{ideal}} / P_{\mathrm{elec}}$)",
    )
    for x, y in zip(throttle, eta_pct):
        ax2.annotate(
            f"%{y:.1f}",
            xy=(x, y),
            xytext=(0, 9),
            textcoords="offset points",
            ha="center",
            color=INK,
            fontsize=8.9,
        )

    ax2.set_title("(b) Gaz Yüzdesine Göre Toplam Verim", fontsize=11.5, fontweight="bold", pad=10)
    ax2.set_xlabel("Gaz Yüzdesi (%)", fontsize=10.5, labelpad=6)
    ax2.set_ylabel("Toplam Verim (%)", fontsize=10.5, labelpad=6)
    ax2.set_xlim(12, 108)
    ax2.set_ylim(22, 42)
    ax2.set_xticks(throttle)
    ax2.legend(loc="lower right", fontsize=8.7)

    motor = cfg["metadata"]["motor_model"]
    prop = cfg["metadata"]["propeller_model"]
    fig.suptitle(f"Model Doğrulama: {motor} + {prop}", fontsize=13.5, fontweight="bold", y=0.945)
    v_min = df["voltage_v"].min()
    v_max = df["voltage_v"].max()
    fig.text(
        0.5, 0.892,
        f"Tezgâh ölçüm aralığı: {v_min:.1f}–{v_max:.1f} V, statik hava, %20–%100 gaz",
        ha="center", color=MUTED, fontsize=9.8,
    )
    fig.text(
        0.965, 0.032,
        "Kaynak: T-Motor V2207 V3 Test Report | Endercrep/fpv-flight-calc",
        ha="right", color=MUTED, fontsize=8.2,
    )

    out_path = GORSEL_DIR / "teori_vs_datasheet.png"
    fig.savefig(out_path, dpi=OUT_DPI)
    plt.close(fig)
    print(f"yazıldı: {out_path}")


def main():
    _setup_style()
    GORSEL_DIR.mkdir(parents=True, exist_ok=True)
    cfg, df = load_inputs()
    plot_auw_sweep(cfg, df)
    plot_theory_vs_datasheet(cfg, df)


if __name__ == "__main__":
    main()
