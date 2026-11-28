"""Thermophysical properties of aqueous LiCl-H2O (Conde 2004). [L]"""

import math
from psychrometrics import p_sat_water_Pa

_PI = (0.28, 4.30, 0.60, 0.21, 5.10, 0.49, 0.362, -4.75, -0.40, 0.03)
_T_CRIT_WATER_K = 647.096


def licl_crystallization_limit_xi(T_C: float) -> float:
    """Solubility limit mass fraction vs T (C). [L]"""
    return min(0.50, 0.435 + 0.00095 * max(0.0, T_C))


def licl_water_activity(xi: float, T_C: float) -> float:
    """Water activity a_w = p_v,sol / p_sat(T) for aqueous LiCl (Conde 2004). [L]"""
    if xi < 0.0 or xi > 0.50:
        raise ValueError(f"LiCl mass fraction xi={xi:.3f} outside [0, 0.50].")
    if xi == 0.0:
        return 1.0
    theta = (T_C + 273.15) / _T_CRIT_WATER_K
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, pi8, pi9 = _PI
    A = 2.0 - (1.0 + (xi / pi0) ** pi1) ** pi2
    B = (1.0 + (xi / pi3) ** pi4) ** pi5 - 1.0
    pi25 = 1.0 - (1.0 + (xi / pi6) ** pi7) ** pi8 - pi9 * math.exp(-((xi - 0.1) ** 2) / 0.005)
    return max(0.0, min(1.0, (A + B * theta) * pi25))


def licl_vapor_pressure_Pa(xi: float, T_C: float) -> float:
    return licl_water_activity(xi, T_C) * p_sat_water_Pa(T_C)


def licl_density_kg_m3(xi: float, T_C: float) -> float:
    rho_w = 1000.0 * (1.0 - 0.00025 * (T_C - 4.0))
    return rho_w * (1.0 + 0.54 * xi + 0.22 * xi**2)


def licl_cp_J_kgK(xi: float, T_C: float) -> float:
    cp_w = 4182.0 + 0.1 * (T_C - 25.0)
    return cp_w * (1.0 - 1.18 * xi + 0.28 * xi**2)


def licl_viscosity_Pa_s(xi: float, T_C: float) -> float:
    """Dynamic viscosity of aqueous LiCl (Pa*s) [L] (Conde 2004 trend)."""
    mu_w = 0.001002 * math.exp(-0.022 * (T_C - 20.0))
    return mu_w * math.exp(3.4 * xi + 4.2 * xi**2)


def licl_surface_tension_N_m(xi: float, T_C: float) -> float:
    """Surface tension of aqueous LiCl (N/m) [L] (increases with salt concentration)."""
    gamma_w = 0.0728 - 0.000155 * (T_C - 20.0)
    return gamma_w + 0.042 * xi


def licl_enthalpy_absorption_J_kg(xi: float, T_C: float) -> float:
    """Effective enthalpy of water absorption/desorption (J/kg_water). [L]"""
    h_fg = 2500900.0 - 2370.0 * T_C
    dh_dil = 420000.0 * (xi ** 1.8)
    return h_fg + dh_dil
