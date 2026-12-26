"""FPV dron ucus suresi, T/W orani ve pil desarj (sag) hesaplama modeli."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

KOK = Path(__file__).resolve().parent.parent
VERI_DIR = KOK / "veri"


def load_inputs(config_path=None, csv_path=None):
    config_path = Path(config_path) if config_path else VERI_DIR / "config.json"
    csv_path = Path(csv_path) if csv_path else VERI_DIR / "datasheet_raw.csv"
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    df = pd.read_csv(csv_path).sort_values("thrust_g").reset_index(drop=True)
    return cfg, df


def disk_area_m2(prop_diameter_in: float) -> float:
    d_m = prop_diameter_in * 0.0254
    return float(np.pi * (d_m / 2.0) ** 2)


def ideal_momentum_power_w(thrust_n: float, rho: float, area_m2: float) -> float:
    """Surtunmesiz, tekduze akis icin ideal alt sinir mekanik gucu (W)."""
    return float((thrust_n ** 1.5) / np.sqrt(2.0 * rho * area_m2))


def evaluate_datasheet_efficiency(cfg: dict, df: pd.DataFrame) -> pd.DataFrame:
    """Her tezgah olcum noktasi icin ideal guc ve toplam elektriksel verimi hesaplar."""
    env = cfg["geometry_and_env"]
    g = env["gravity_m_s2"]
    rho = env["air_density_kg_m3"]
    area = disk_area_m2(env["prop_diameter_in"])

    out = df.copy()
    out["thrust_n"] = (out["thrust_g"] / 1000.0) * g
    out["p_ideal_w"] = out["thrust_n"].apply(lambda t: ideal_momentum_power_w(t, rho, area))
    out["eta_tot"] = out["p_ideal_w"] / out["power_w"]
    out["p_vi_check_w"] = out["voltage_v"] * out["current_a"]
    out["eff_g_per_w_check"] = out["thrust_g"] / out["power_w"]
    return out


def _interp_or_extrap(thrust_g: float, df: pd.DataFrame, method: str = "linear") -> dict:
    """Datasheet'ten tek motor hover gaz %, guc ve voltaj degerlerini ceker."""
    t_min = float(df["thrust_g"].iloc[0])
    p_min = float(df["power_w"].iloc[0])
    th_min = float(df["throttle_pct"].iloc[0])
    v_min = float(df["voltage_v"].iloc[0])

    if thrust_g >= t_min:
        regime = "interpolasyon"
        throttle = float(np.interp(thrust_g, df["thrust_g"], df["throttle_pct"]))
        power_w = float(np.interp(thrust_g, df["thrust_g"], df["power_w"]))
        voltage_v = float(np.interp(thrust_g, df["thrust_g"], df["voltage_v"]))
        rpm = float(np.interp(thrust_g, df["thrust_g"], df["rpm"]))
    else:
        regime = "ekstrapolasyon"
        ratio = thrust_g / t_min
        throttle = th_min * ratio
        voltage_v = v_min
        rpm = float(df["rpm"].iloc[0]) * (ratio ** 0.5)
        if method == "momentum":
            power_w = p_min * (ratio ** 1.5)
        elif method == "linear":
            power_w = p_min * ratio
        else:
            raise ValueError(f"Gecersiz ekstrapolasyon yontemi: {method}")

    return {
        "regime": regime,
        "throttle_pct": throttle,
        "power_test_w": power_w,
        "voltage_test_v": voltage_v,
        "rpm": rpm,
    }


def compute_point(auw_g: float, cfg: dict, df: pd.DataFrame, extrap_method: str = "linear") -> dict:
    env = cfg["geometry_and_env"]
    drone = cfg["drone"]
    bat = cfg["battery"]

    n_m = env["motor_count"]
    g = env["gravity_m_s2"]
    rho = env["air_density_kg_m3"]
    area = disk_area_m2(env["prop_diameter_in"])

    t_hover_g = auw_g / n_m
    t_hover_n = (t_hover_g / 1000.0) * g
    t_max_g = float(df["thrust_g"].max())
    tw_ratio = (n_m * t_max_g) / auw_g

    ds = _interp_or_extrap(t_hover_g, df, method=extrap_method)
    p_ideal_1m = ideal_momentum_power_w(t_hover_n, rho, area)

    v_nom = bat["cells_series"] * bat["cell_nominal_v"]
    v_full = bat["cells_series"] * bat["cell_full_v"]
    cap_ah = bat["capacity_mah"] / 1000.0
    q_use_ah = cap_ah * bat["usable_fraction"]
    r_pack_ohm = bat["cells_series"] * bat["cell_internal_resistance_mohm"] / 1000.0

    # Esdeger guc altinda nominal voltajdaki motor akimi
    i_motor_nom = ds["power_test_w"] / v_nom
    i_total_nom = n_m * i_motor_nom + drone["aux_current_a"]

    flight_time_min = (q_use_ah / i_total_nom) * 60.0
    c_rate = i_total_nom / cap_ah
    v_sag_hover = i_total_nom * r_pack_ohm
    v_load_nom = v_nom - v_sag_hover

    return {
        "auw_g": auw_g,
        "extrap_method": extrap_method,
        "regime": ds["regime"],
        "t_hover_g": t_hover_g,
        "tw_ratio": tw_ratio,
        "hover_throttle_pct": ds["throttle_pct"],
        "hover_rpm": ds["rpm"],
        "p_ideal_1m_w": p_ideal_1m,
        "p_meas_1m_w": ds["power_test_w"],
        "eta_tot": p_ideal_1m / ds["power_test_w"],
        "i_motor_nom_a": i_motor_nom,
        "i_total_nom_a": i_total_nom,
        "flight_time_min": flight_time_min,
        "c_rate": c_rate,
        "v_nom_v": v_nom,
        "v_full_v": v_full,
        "v_sag_hover_v": v_sag_hover,
        "v_load_nom_v": v_load_nom,
        "r_pack_ohm": r_pack_ohm,
    }


def sweep_auw(cfg: dict, df: pd.DataFrame, extrap_method: str = "linear") -> pd.DataFrame:
    d = cfg["drone"]
    masses = np.arange(
        d["auw_sweep_min_g"],
        d["auw_sweep_max_g"] + 1e-9,
        d["auw_sweep_step_g"],
    )
    rows = [compute_point(float(m), cfg, df, extrap_method=extrap_method) for m in masses]
    return pd.DataFrame(rows)
