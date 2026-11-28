"""Thermophysical properties of aqueous LiCl-H2O solutions.
Primary correlation: Conde, M. R. (2004), Int. J. Thermal Sciences 43(4), 367-382. [L]
Valid range: 0 <= xi <= 0.458 (at 25 C) up to crystallization limit, 273 K <= T <= 400 K.
"""

import math
from src.psychrometrics import p_sat_water_Pa

# Conde (2004) Table 3 parameters for LiCl-H2O water activity [L]
_PI = (0.28, 4.30, 0.60, 0.21, 5.10, 0.49, 0.362, -4.75, -0.40, 0.03)
_T_CRIT_WATER_K = 647.096  # [L]


def licl_crystallization_limit_xi(T_C: float) -> float:
    """Approximate LiCl solubility (crystallization) mass fraction limit vs T (C). [L]
    At 20 C: ~0.453, 25 C: ~0.458, 40 C: ~0.473.
    """
    return min(0.50, 0.435 + 0.00095 * max(0.0, T_C))


def licl_water_activity(xi: float, T_C: float) -> float:
    """Water activity a_w = p_v,sol / p_sat(T) for aqueous LiCl (Conde 2004). [L]
    xi: mass fraction of LiCl (kg_salt / kg_sol), valid 0.0 <= xi <= crystallization limit.
    """
    if xi < 0.0 or xi > 0.50:
        raise ValueError(f"LiCl mass fraction xi={xi:.3f} outside valid correlation range [0, 0.50].")
    if xi == 0.0:
        return 1.0
    T_K = T_C + 273.15
    theta = T_K / _T_CRIT_WATER_K
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, pi8, pi9 = _PI
    A = 2.0 - (1.0 + (xi / pi0) ** pi1) ** pi2
    B = (1.0 + (xi / pi3) ** pi4) ** pi5 - 1.0
    f_theta = A + B * theta
    pi25 = 1.0 - (1.0 + (xi / pi6) ** pi7) ** pi8 - pi9 * math.exp(-((xi - 0.1) ** 2) / 0.005)
    aw = f_theta * pi25
    return max(0.0, min(1.0, aw))


def licl_vapor_pressure_Pa(xi: float, T_C: float) -> float:
    """Equilibrium water vapor partial pressure (Pa) above aqueous LiCl solution. [C]"""
    return licl_water_activity(xi, T_C) * p_sat_water_Pa(T_C)


def licl_density_kg_m3(xi: float, T_C: float) -> float:
    """Approximate density of aqueous LiCl (kg/m3) for 0 <= xi <= 0.45, 15..50 C. [L]
    Fitted to Conde (2004) / Perry's Handbook aqueous LiCl density data.
    """
    rho_w = 1000.0 * (1.0 - 0.00025 * (T_C - 4.0))
    return rho_w * (1.0 + 0.54 * xi + 0.22 * xi**2)


def licl_cp_J_kgK(xi: float, T_C: float) -> float:
    """Approximate specific heat capacity of aqueous LiCl (J/(kg*K)). [L]
    Pure water ~4182 J/(kg*K), decreases linearly/quadratically with LiCl mass fraction.
    """
    cp_w = 4182.0 + 0.1 * (T_C - 25.0)
    return cp_w * (1.0 - 1.18 * xi + 0.28 * xi**2)


def licl_enthalpy_absorption_J_kg(xi: float, T_C: float) -> float:
    """Effective enthalpy of water absorption/desorption (J/kg_water). [L]
    Includes latent heat of water vaporization plus differential heat of dilution (~50-150 kJ/kg).
    """
    h_fg = 2500900.0 - 2370.0 * T_C  # Pure water latent heat vs T
    dh_dil = 420000.0 * (xi ** 1.8)   # Differential heat of dilution rises with concentration
    return h_fg + dh_dil
