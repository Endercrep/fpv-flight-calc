"""Model dogrulama, datasheet saglamasi ve temel ozet raporu."""
from model import load_inputs, evaluate_datasheet_efficiency, compute_point, sweep_auw


def main():
    cfg, df = load_inputs()
    eff_df = evaluate_datasheet_efficiency(cfg, df)

    print("=== 1. DATASHEET ARITMETIK SAGLAMASI VE TOPLAM VERIM ===")
    cols = [
        "throttle_pct", "voltage_v", "current_a", "thrust_g",
        "power_w", "p_vi_check_w", "efficiency_g_per_w", "p_ideal_w", "eta_tot"
    ]
    print(eff_df[cols].to_string(index=False, float_format=lambda x: f"{x:.3f}"))

    # Temel dogrulama kontrolleri (assert)
    max_eff_diff = (eff_df["efficiency_g_per_w"] - eff_df["eff_g_per_w_check"]).abs().max()
    assert max_eff_diff < 0.02, f"Verim sutununda beklenmeyen sapma: {max_eff_diff}"
    assert (eff_df["eta_tot"] > 0).all() and (eff_df["eta_tot"] < 1).all(), "Fizik disi verim!"

    auw_base = cfg["drone"]["auw_base_g"]
    lin = compute_point(auw_base, cfg, df, extrap_method="linear")
    mom = compute_point(auw_base, cfg, df, extrap_method="momentum")

    print(f"\n=== 2. BAZ KONFIGURASYON ({auw_base:.0f} g AUW) ===")
    print(f"Rejim: {lin['regime']} (tek motor hover itkisi: {lin['t_hover_g']:.2f} g)")
    print(f"Maks. T/W orani: {lin['tw_ratio']:.2f}")
    print(f"Hover gaz tahmini: %{lin['hover_throttle_pct']:.1f}")
    print(f"Dogrusal ekstrapolasyon -> I_top: {lin['i_total_nom_a']:.2f} A | "
          f"Ucus: {lin['flight_time_min']:.2f} dk | C-rate: {lin['c_rate']:.2f} C | "
          f"Sag: {lin['v_sag_hover_v']:.2f} V")
    print(f"Momentum ekstrapolasyon -> I_top: {mom['i_total_nom_a']:.2f} A | "
          f"Ucus: {mom['flight_time_min']:.2f} dk | C-rate: {mom['c_rate']:.2f} C | "
          f"Sag: {mom['v_sag_hover_v']:.2f} V")

    print("\n=== 3. AUW TARAMASI (Dogrusal Taban) ===")
    sw = sweep_auw(cfg, df, extrap_method="linear")
    sw_cols = ["auw_g", "regime", "tw_ratio", "hover_throttle_pct", "i_total_nom_a", "flight_time_min", "v_sag_hover_v"]
    print(sw[sw_cols].to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    print("\nTum temel denetim kontrolleri basarili.")


if __name__ == "__main__":
    main()
