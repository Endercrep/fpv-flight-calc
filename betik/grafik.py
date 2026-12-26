"""16:9 teknik grafik ureticisi: AUW taramasi ve datasheet/teori karsilastirmasi."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from model import load_inputs, evaluate_datasheet_efficiency, sweep_auw

KOK = Path(__file__).resolve().parent.parent
GORSEL_DIR = KOK / "gorsel"

# Ozgun renk paleti (Koyu Arduvaz & Amber)
BG = "#1B2430"
GRID = "#2E3B4D"
INK = "#F5F7FA"
MUTED = "#A3B1C6"
ACCENT = "#F2A541"
ACCENT_ALT = "#4FD1C5"


def _setup_style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "text.color": INK,
        "axes.labelcolor": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "axes.edgecolor": GRID,
        "axes.facecolor": BG,
        "figure.facecolor": BG,
        "savefig.facecolor": BG,
    })


def _clean_ax(ax):
    ax.grid(True, color=GRID, linewidth=0.75, alpha=0.85)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)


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

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 9), dpi=200)
    fig.subplots_adjust(left=0.07, right=0.95, top=0.82, bottom=0.14, wspace=0.22)

    # Sol panel: Ucus suresi + ekstrapolasyon bandi
    _clean_ax(ax1)
    ax1.fill_between(
        auw, t_lin, t_mom,
        color=ACCENT, alpha=0.18,
        label="Ekstrapolasyon belirsizlik bandi (Dogrusal - Momentum)",
    )
    ax1.plot(auw, t_lin, color=ACCENT, lw=2.4, marker="o", ms=5, label="Dogrusal taban (alt sinir)")
    ax1.plot(auw, t_mom, color=ACCENT_ALT, lw=2.0, ls="--", marker="s", ms=4, label=r"Momentum ($T^{3/2}$) olceklemesi")
    ax1.axvline(auw_base, color=INK, ls=":", lw=1.2, alpha=0.7)
    ax1.text(auw_base + 8, ax1.get_ylim()[0] + 0.15, f"Baz AUW ({auw_base:.0f} g)", color=INK, fontsize=9, va="bottom")
    ax1.axvline(auw_interp_start, color=MUTED, ls="-.", lw=1.2, alpha=0.8)
    ax1.text(auw_interp_start - 10, t_mom.max() * 0.96, "%20 gaz siniri\n(solu ekstrapolasyon)",
             color=MUTED, fontsize=8.5, ha="right", va="top")

    ax1.set_title("Kalkis Agirligi vs. Tahmini Ucus Suresi (%80 Kurali)", color=INK, fontsize=13, pad=12, fontweight="bold")
    ax1.set_xlabel("Toplam Kalkis Agirligi - AUW (g)", fontsize=11)
    ax1.set_ylabel("Tahmini Hover Ucus Suresi (dk)", fontsize=11)
    ax1.legend(loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.8)

    # Sag panel: Maks. T/W orani
    _clean_ax(ax2)
    ax2.plot(auw, tw, color=ACCENT, lw=2.5, marker="o", ms=5, label="Maks. T/W orani")
    ax2.axhline(5.0, color=MUTED, ls="--", lw=1.1, label="Tipik freestyle alt siniri (5:1)")
    ax2.axvline(auw_base, color=INK, ls=":", lw=1.2, alpha=0.7)
    base_tw = float(np.interp(auw_base, auw, tw))
    ax2.scatter([auw_base], [base_tw], color=INK, zorder=5, s=50)
    ax2.annotate(f"T/W = {base_tw:.2f}", xy=(auw_base, base_tw), xytext=(auw_base + 30, base_tw + 0.6),
                 color=INK, fontsize=9.5, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=INK, lw=1.0))

    ax2.set_title("Kalkis Agirligi vs. Maksimum T/W Orani", color=INK, fontsize=13, pad=12, fontweight="bold")
    ax2.set_xlabel("Toplam Kalkis Agirligi - AUW (g)", fontsize=11)
    ax2.set_ylabel("Itki-Agirlik Orani (T/W)", fontsize=11)
    ax2.set_ylim(0, max(tw) * 1.15)
    ax2.legend(loc="upper right", frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.8)

    motor = cfg["metadata"]["motor_model"]
    prop = cfg["metadata"]["propeller_model"]
    fig.suptitle(f"FPV Dron Performans Analizi — {motor} + {prop}", fontsize=16, fontweight="bold", y=0.94)
    fig.text(0.5, 0.895, "6S 1300 mAh (%80 kullanilabilir kapasite, R_cell = 12 mOhm, I_aux = 0.35 A)",
             ha="center", color=MUTED, fontsize=10.5)
    fig.text(0.95, 0.04, "Kaynak: T-Motor V2207 V3 Test Report | Endercrep/fpv-flight-calc",
             ha="right", color=MUTED, fontsize=8.5)

    out_path = GORSEL_DIR / "tw_ve_ucus_suresi.png"
    fig.savefig(out_path, dpi=200)
    plt.close(fig)
    print(f"yazildi: {out_path}")


def plot_theory_vs_datasheet(cfg, df):
    eff_df = evaluate_datasheet_efficiency(cfg, df)
    t_g = eff_df["thrust_g"].to_numpy()
    p_meas = eff_df["power_w"].to_numpy()
    p_ideal = eff_df["p_ideal_w"].to_numpy()
    eta_pct = eff_df["eta_tot"].to_numpy() * 100.0
    throttle = eff_df["throttle_pct"].to_numpy()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 9), dpi=200)
    fig.subplots_adjust(left=0.07, right=0.95, top=0.82, bottom=0.14, wspace=0.22)

    # Sol panel: Olculen guc vs Ideal momentum alt siniri
    _clean_ax(ax1)
    ax1.plot(t_g, p_meas, color=ACCENT, lw=2.5, marker="o", ms=6, label="Olculen elektriksel guc (Datasheet)")
    ax1.plot(t_g, p_ideal, color=ACCENT_ALT, lw=2.2, ls="--", marker="s", ms=5, label="Ideal momentum gucu (fiziksel alt sinir)")
    ax1.fill_between(t_g, p_ideal, p_meas, color=ACCENT, alpha=0.12, label="Toplam kayip (pervane + motor + ESC)")

    for x, y, th in zip(t_g, p_meas, throttle):
        ax1.text(x, y + 22, f"%{th:.0f}", color=MUTED, fontsize=8.5, ha="center")

    ax1.set_title("Tek Motor: Olculen Guc vs. Ideal Momentum Teorisi", color=INK, fontsize=13, pad=12, fontweight="bold")
    ax1.set_xlabel("Tek Motor Itkisi (g)", fontsize=11)
    ax1.set_ylabel("Guc (W)", fontsize=11)
    ax1.legend(loc="upper left", frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.8)

    # Sag panel: Toplam elektriksel verim (eta_tot)
    _clean_ax(ax2)
    ax2.plot(throttle, eta_pct, color=ACCENT_ALT, lw=2.5, marker="o", ms=6, label=r"Toplam verim ($\eta_{tot} = P_{ideal} / P_{olculen}$)")
    for x, y in zip(throttle, eta_pct):
        ax2.text(x, y + 0.9, f"%{y:.1f}", color=INK, fontsize=9, ha="center")

    ax2.set_title("Gaz Yuzdesine Gore Toplam Verim", color=INK, fontsize=13, pad=12, fontweight="bold")
    ax2.set_xlabel("Gaz Yuzdesi (%)", fontsize=11)
    ax2.set_ylabel("Toplam Verim (%)", fontsize=11)
    ax2.set_ylim(20, 44)
    ax2.set_xticks(throttle)
    ax2.legend(loc="lower right", frameon=True, facecolor=BG, edgecolor=GRID, fontsize=8.8)

    motor = cfg["metadata"]["motor_model"]
    prop = cfg["metadata"]["propeller_model"]
    fig.suptitle(f"Model Dogrulama: {motor} + {prop}", fontsize=16, fontweight="bold", y=0.94)
    fig.text(0.5, 0.895, "Olcumler tezgah test raporundan alinmistir (23.4 - 24.0 V, statik hava)",
             ha="center", color=MUTED, fontsize=10.5)
    fig.text(0.95, 0.04, "Kaynak: T-Motor V2207 V3 Test Report | Endercrep/fpv-flight-calc",
             ha="right", color=MUTED, fontsize=8.5)

    out_path = GORSEL_DIR / "teori_vs_datasheet.png"
    fig.savefig(out_path, dpi=200)
    plt.close(fig)
    print(f"yazildi: {out_path}")


def main():
    _setup_style()
    GORSEL_DIR.mkdir(parents=True, exist_ok=True)
    cfg, df = load_inputs()
    plot_auw_sweep(cfg, df)
    plot_theory_vs_datasheet(cfg, df)


if __name__ == "__main__":
    main()
