"""Vacuum pump thermodynamic work and volumetric flow model (for Concepts A & B)."""

from dataclasses import dataclass
from src.psychrometrics import R_V, p_sat_water_Pa


@dataclass(frozen=True)
class VacuumPumpResult:
    p_suction_Pa: float
    p_discharge_Pa: float
    pressure_ratio: float
    volumetric_flow_m3_h: float
    specific_work_J_kg: float
    electrical_power_W: float
    condenser_feasible_at_ambient: bool


def vacuum_pump_performance(
    m_dot_vapor_kg_s: float,
    p_suction_Pa: float,
    T_vapor_C: float,
    T_cond_sink_C: float,
    discharge_to_atm: bool = False,
    gamma: float = 1.33,        # [L] Water vapor heat capacity ratio
    eta_pump: float = 0.42,     # [L] Small oil-free diaphragm/rotary vacuum pump efficiency
    air_leakage_factor: float = 1.15,  # [A] 15% non-condensable air in-leakage margin
) -> VacuumPumpResult:
    """Calculate vacuum pump power and volumetric displacement for water-vapor extraction. [C]"""
    p_cond_sink = p_sat_water_Pa(T_cond_sink_C)
    p_discharge = 101325.0 if discharge_to_atm else max(p_cond_sink, p_suction_Pa * 1.05)
    condenser_feasible = p_suction_Pa > p_cond_sink

    T_K = T_vapor_C + 273.15
    pr = p_discharge / max(100.0, p_suction_Pa)
    # Polytropic/isentropic shaft work per kg of vapor: (gamma/(gamma-1)) * R_v * T * (pr^((gamma-1)/gamma) - 1)
    exp_k = (gamma - 1.0) / gamma
    w_isen = (gamma / (gamma - 1.0)) * R_V * T_K * (pr ** exp_k - 1.0)
    w_elec = (w_isen / eta_pump) * air_leakage_factor

    rho_v_suction = p_suction_Pa / (R_V * T_K)
    v_dot_m3_s = (m_dot_vapor_kg_s / max(1e-5, rho_v_suction)) * air_leakage_factor
    p_elec = m_dot_vapor_kg_s * w_elec

    return VacuumPumpResult(
        p_suction_Pa=p_suction_Pa,
        p_discharge_Pa=p_discharge,
        pressure_ratio=pr,
        volumetric_flow_m3_h=v_dot_m3_s * 3600.0,
        specific_work_J_kg=w_elec,
        electrical_power_W=p_elec,
        condenser_feasible_at_ambient=condenser_feasible,
    )
