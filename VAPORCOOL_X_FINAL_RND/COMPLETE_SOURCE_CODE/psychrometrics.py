"""Validated SI-unit psychrometric functions (ASHRAE HOF 2021 / Hyland-Wexler). [L]"""

import math
from dataclasses import dataclass
from scipy.optimize import brentq

R_DA = 287.055          # [L] J/(kg*K)
R_V = 461.52            # [L] J/(kg*K)
M_RATIO = 0.621945      # [L] Mw/Mda
CP_DA = 1006.0          # [L] J/(kg*K)
CP_V = 1860.0           # [L] J/(kg*K)
H_FG0 = 2500900.0       # [L] J/kg at 0 C


@dataclass(frozen=True)
class MoistAirState:
    T_db_C: float
    rh: float
    p_atm_Pa: float
    p_sat_Pa: float
    p_v_Pa: float
    W_kg_kg: float
    T_dp_C: float
    T_wb_C: float
    h_J_kg: float
    rho_da_kg_m3: float


def p_sat_water_Pa(T_C: float) -> float:
    """Saturation vapor pressure of pure water (Pa) over liquid water [0..200 C]. [L]"""
    T = T_C + 273.15
    if T < 273.15 or T > 473.15:
        raise ValueError(f"Temperature {T_C} C outside [0, 200] C range.")
    c8 = -5.8002206e3
    c9 = 1.3914993e0
    c10 = -4.8640239e-2
    c11 = 4.1764768e-5
    c12 = -1.4452093e-8
    c13 = 6.5459673e0
    return math.exp(c8 / T + c9 + c10 * T + c11 * T**2 + c12 * T**3 + c13 * math.log(T))


def humidity_ratio_from_pv(p_v_Pa: float, p_atm_Pa: float = 101325.0) -> float:
    if p_v_Pa < 0.0 or p_v_Pa >= p_atm_Pa:
        raise ValueError(f"Invalid vapor pressure p_v={p_v_Pa} Pa.")
    return M_RATIO * p_v_Pa / (p_atm_Pa - p_v_Pa)


def pv_from_humidity_ratio(W: float, p_atm_Pa: float = 101325.0) -> float:
    if W < 0.0:
        raise ValueError(f"Humidity ratio W={W} cannot be negative.")
    return (W * p_atm_Pa) / (M_RATIO + W)


def enthalpy_moist_air_J_kg(T_C: float, W: float) -> float:
    return CP_DA * T_C + W * (H_FG0 + CP_V * T_C)


def dew_point_C(p_v_Pa: float) -> float:
    if p_v_Pa <= 611.2:
        return 0.0
    return brentq(lambda t: p_sat_water_Pa(t) - p_v_Pa, 0.0, 100.0, xtol=1e-4)


def wet_bulb_C(T_db_C: float, W: float, p_atm_Pa: float = 101325.0) -> float:
    def residual(T_wb: float) -> float:
        p_ws_wb = p_sat_water_Pa(T_wb)
        W_s_wb = humidity_ratio_from_pv(p_ws_wb, p_atm_Pa)
        W_calc = ((2501.0 - 2.326 * T_wb) * W_s_wb - 1.006 * (T_db_C - T_wb)) / (
            2501.0 + 1.86 * T_db_C - 4.186 * T_wb
        )
        return W_calc - W
    return brentq(residual, 0.0, min(99.0, T_db_C + 0.05), xtol=1e-4)


def dry_air_density_kg_m3(T_db_C: float, W: float, p_atm_Pa: float = 101325.0) -> float:
    T_K = T_db_C + 273.15
    p_da = p_atm_Pa / (1.0 + W / M_RATIO)
    return p_da / (R_DA * T_K)


def state_from_T_RH(T_db_C: float, rh: float, p_atm_Pa: float = 101325.0) -> MoistAirState:
    p_sat = p_sat_water_Pa(T_db_C)
    p_v = max(0.0, min(p_sat, rh * p_sat))
    W = humidity_ratio_from_pv(p_v, p_atm_Pa)
    return MoistAirState(
        T_db_C=T_db_C, rh=rh, p_atm_Pa=p_atm_Pa, p_sat_Pa=p_sat, p_v_Pa=p_v,
        W_kg_kg=W, T_dp_C=dew_point_C(p_v), T_wb_C=wet_bulb_C(T_db_C, W, p_atm_Pa),
        h_J_kg=enthalpy_moist_air_J_kg(T_db_C, W),
        rho_da_kg_m3=dry_air_density_kg_m3(T_db_C, W, p_atm_Pa),
    )


def state_from_T_W(T_db_C: float, W: float, p_atm_Pa: float = 101325.0) -> MoistAirState:
    p_sat = p_sat_water_Pa(T_db_C)
    p_v = pv_from_humidity_ratio(W, p_atm_Pa)
    rh = min(1.0, max(0.0, p_v / p_sat))
    return MoistAirState(
        T_db_C=T_db_C, rh=rh, p_atm_Pa=p_atm_Pa, p_sat_Pa=p_sat, p_v_Pa=p_v,
        W_kg_kg=W, T_dp_C=dew_point_C(p_v), T_wb_C=wet_bulb_C(T_db_C, W, p_atm_Pa),
        h_J_kg=enthalpy_moist_air_J_kg(T_db_C, W),
        rho_da_kg_m3=dry_air_density_kg_m3(T_db_C, W, p_atm_Pa),
    )
