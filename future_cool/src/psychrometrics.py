"""Validated SI-unit psychrometric functions (ASHRAE HOF 2021 / Hyland-Wexler)."""

import math
from dataclasses import dataclass
from scipy.optimize import brentq

R_DA = 287.055          # [L] Gas constant for dry air, J/(kg*K)
R_V = 461.52            # [L] Gas constant for water vapor, J/(kg*K)
M_RATIO = 0.621945      # [L] Ratio of molar masses Mw/Mda
CP_DA = 1006.0          # [L] Specific heat of dry air, J/(kg*K)
CP_V = 1860.0           # [L] Specific heat of water vapor, J/(kg*K)
H_FG0 = 2500900.0       # [L] Latent heat of vaporization at 0 C, J/kg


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
    """Saturation vapor pressure of pure water (Pa) over liquid water [0..200 C].
    ASHRAE Handbook of Fundamentals (2021), Ch. 1 (Hyland & Wexler). [L]
    """
    T = T_C + 273.15
    if T < 273.15:
        raise ValueError(f"Temperature {T_C} C below freezing; liquid correlation invalid.")
    c8 = -5.8002206e3
    c9 = 1.3914993e0
    c10 = -4.8640239e-2
    c11 = 4.1764768e-5
    c12 = -1.4452093e-8
    c13 = 6.5459673e0
    ln_p = c8 / T + c9 + c10 * T + c11 * T**2 + c12 * T**3 + c13 * math.log(T)
    return math.exp(ln_p)


def humidity_ratio_from_pv(p_v_Pa: float, p_atm_Pa: float = 101325.0) -> float:
    """Humidity ratio W (kg_v / kg_da) from vapor partial pressure. [C]"""
    if p_v_Pa >= p_atm_Pa:
        raise ValueError("Vapor pressure cannot equal or exceed total pressure.")
    return M_RATIO * p_v_Pa / (p_atm_Pa - p_v_Pa)


def pv_from_humidity_ratio(W: float, p_atm_Pa: float = 101325.0) -> float:
    """Vapor partial pressure (Pa) from humidity ratio W. [C]"""
    return (W * p_atm_Pa) / (M_RATIO + W)


def enthalpy_moist_air_J_kg(T_C: float, W: float) -> float:
    """Specific enthalpy of moist air (J/kg_da) relative to 0 C dry air & liquid water. [L]"""
    return CP_DA * T_C + W * (H_FG0 + CP_V * T_C)


def dew_point_C(p_v_Pa: float) -> float:
    """Exact dew-point temperature (C) by inverting p_sat(T_dp) = p_v. [C]"""
    if p_v_Pa <= 611.2:
        return 0.0
    return brentq(lambda t: p_sat_water_Pa(t) - p_v_Pa, 0.0, 100.0, xtol=1e-4)


def wet_bulb_C(T_db_C: float, W: float, p_atm_Pa: float = 101325.0) -> float:
    """Thermodynamic wet-bulb temperature (C) via ASHRAE adiabatic saturation balance. [C]"""
    def residual(T_wb: float) -> float:
        p_ws_wb = p_sat_water_Pa(T_wb)
        W_s_wb = humidity_ratio_from_pv(p_ws_wb, p_atm_Pa)
        # ASHRAE Ch. 1 Eq. (35): W = ((2501 - 2.326*Twb)*Ws_wb - 1.006*(Tdb - Twb)) / (2501 + 1.86*Tdb - 4.186*Twb)
        W_calc = ((2501.0 - 2.326 * T_wb) * W_s_wb - 1.006 * (T_db_C - T_wb)) / (
            2501.0 + 1.86 * T_db_C - 4.186 * T_wb
        )
        return W_calc - W

    return brentq(residual, 0.0, T_db_C + 0.01, xtol=1e-4)


def dry_air_density_kg_m3(T_db_C: float, W: float, p_atm_Pa: float = 101325.0) -> float:
    """Mass of dry air per unit volume of moist air mixture (kg_da / m3). [C]"""
    T_K = T_db_C + 273.15
    p_da = p_atm_Pa / (1.0 + W / M_RATIO)
    return p_da / (R_DA * T_K)


def state_from_T_RH(T_db_C: float, rh: float, p_atm_Pa: float = 101325.0) -> MoistAirState:
    """Construct full MoistAirState from dry-bulb temperature (C) and relative humidity [0..1]. [C]"""
    p_sat = p_sat_water_Pa(T_db_C)
    p_v = rh * p_sat
    W = humidity_ratio_from_pv(p_v, p_atm_Pa)
    T_dp = dew_point_C(p_v)
    T_wb = wet_bulb_C(T_db_C, W, p_atm_Pa)
    h = enthalpy_moist_air_J_kg(T_db_C, W)
    rho_da = dry_air_density_kg_m3(T_db_C, W, p_atm_Pa)
    return MoistAirState(
        T_db_C=T_db_C,
        rh=rh,
        p_atm_Pa=p_atm_Pa,
        p_sat_Pa=p_sat,
        p_v_Pa=p_v,
        W_kg_kg=W,
        T_dp_C=T_dp,
        T_wb_C=T_wb,
        h_J_kg=h,
        rho_da_kg_m3=rho_da,
    )


def state_from_T_W(T_db_C: float, W: float, p_atm_Pa: float = 101325.0) -> MoistAirState:
    """Construct full MoistAirState from dry-bulb temperature (C) and humidity ratio W. [C]"""
    p_sat = p_sat_water_Pa(T_db_C)
    p_v = pv_from_humidity_ratio(W, p_atm_Pa)
    rh = min(1.0, max(0.0, p_v / p_sat))
    T_dp = dew_point_C(p_v)
    T_wb = wet_bulb_C(T_db_C, W, p_atm_Pa)
    h = enthalpy_moist_air_J_kg(T_db_C, W)
    rho_da = dry_air_density_kg_m3(T_db_C, W, p_atm_Pa)
    return MoistAirState(
        T_db_C=T_db_C,
        rh=rh,
        p_atm_Pa=p_atm_Pa,
        p_sat_Pa=p_sat,
        p_v_Pa=p_v,
        W_kg_kg=W,
        T_dp_C=T_dp,
        T_wb_C=T_wb,
        h_J_kg=h,
        rho_da_kg_m3=rho_da,
    )
