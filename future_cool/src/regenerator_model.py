"""Low-temperature (<=40 C) liquid-desiccant regenerator models."""

from dataclasses import dataclass
from src.psychrometrics import MoistAirState
from src.desiccant_properties import (
    licl_vapor_pressure_Pa,
    licl_cp_J_kgK,
    licl_enthalpy_absorption_J_kg,
)
from src.membrane_model import estimate_membrane_contactor
from src.vacuum_model import vacuum_pump_performance


@dataclass(frozen=True)
class RegeneratorResult:
    mode: str
    feasible: bool
    T_reg_C: float
    p_reg_Pa: float
    p_v_sol_Pa: float
    p_v_sink_Pa: float
    delta_pv_Pa: float
    Q_thermal_W: float
    Q_sensible_loss_W: float
    P_vacuum_W: float
    P_sol_pump_W: float
    membrane_area_m2: float
    notes: str


def simulate_thermal_sweep_regenerator(
    outdoor_air: MoistAirState,
    m_dot_water_kg_s: float,
    xi_weak: float,
    xi_strong: float,
    T_reg_C: float,
    T_abs_C: float,
    m_dot_sol_kg_s: float = 0.045,
    hx_eff: float = 0.78,
    outdoor_sweep_m3_s: float = 0.15,
    sol_pump_W: float = 14.0,
) -> RegeneratorResult:
    """Atmospheric sweep-air membrane regenerator heated by <=40 C condenser waste heat. [C]"""
    p_v_sol_weak = licl_vapor_pressure_Pa(xi_weak, T_reg_C)
    p_v_sol_strong = licl_vapor_pressure_Pa(xi_strong, T_reg_C)
    p_v_sol_mean = 0.5 * (p_v_sol_weak + p_v_sol_strong)
    p_v_sink = outdoor_air.p_v_Pa
    delta_pv = p_v_sol_mean - p_v_sink

    if delta_pv <= 80.0:
        return RegeneratorResult(
            mode="thermal_sweep",
            feasible=False,
            T_reg_C=T_reg_C,
            p_reg_Pa=outdoor_air.p_atm_Pa,
            p_v_sol_Pa=p_v_sol_mean,
            p_v_sink_Pa=p_v_sink,
            delta_pv_Pa=delta_pv,
            Q_thermal_W=0.0,
            Q_sensible_loss_W=0.0,
            P_vacuum_W=0.0,
            P_sol_pump_W=0.0,
            membrane_area_m2=float("inf"),
            notes="Infeasible: p_v,sol <= p_v,outdoor at T_reg.",
        )

    h_des = licl_enthalpy_absorption_J_kg(0.5 * (xi_weak + xi_strong), T_reg_C)
    cp_sol = licl_cp_J_kgK(0.5 * (xi_weak + xi_strong), 0.5 * (T_reg_C + T_abs_C))
    q_latent = m_dot_water_kg_s * h_des
    q_sensible = m_dot_sol_kg_s * cp_sol * (T_reg_C - T_abs_C) * (1.0 - hx_eff)
    q_total = (q_latent + q_sensible) * 1.08  # 8% jacket/piping thermal loss [A]

    mem = estimate_membrane_contactor(
        m_dot_water_kg_s, delta_pv, outdoor_sweep_m3_s, T_reg_C, K_m_kg_m2_s_Pa=2.0e-6
    )
    return RegeneratorResult(
        mode="thermal_sweep",
        feasible=True,
        T_reg_C=T_reg_C,
        p_reg_Pa=outdoor_air.p_atm_Pa,
        p_v_sol_Pa=p_v_sol_mean,
        p_v_sink_Pa=p_v_sink,
        delta_pv_Pa=delta_pv,
        Q_thermal_W=q_total,
        Q_sensible_loss_W=q_sensible,
        P_vacuum_W=0.0,
        P_sol_pump_W=sol_pump_W,
        membrane_area_m2=mem.area_m2,
        notes="Positive vapor-pressure ladder at <=40 C.",
    )


def simulate_vacuum_regenerator(
    outdoor_air: MoistAirState,
    m_dot_water_kg_s: float,
    xi_weak: float,
    xi_strong: float,
    T_reg_C: float = 38.0,
    T_abs_C: float = 24.5,
    p_vac_Pa: float = 1600.0,
    m_dot_sol_kg_s: float = 0.045,
    hx_eff: float = 0.78,
    sol_pump_W: float = 18.0,
) -> RegeneratorResult:
    """Vacuum-assisted membrane distillation regenerator (VacReg-LD). [C]"""
    p_v_sol_mean = 0.5 * (
        licl_vapor_pressure_Pa(xi_weak, T_reg_C) + licl_vapor_pressure_Pa(xi_strong, T_reg_C)
    )
    delta_pv = p_v_sol_mean - p_vac_Pa
    if delta_pv <= 80.0:
        return RegeneratorResult(
            mode="vacuum_membrane",
            feasible=False,
            T_reg_C=T_reg_C,
            p_reg_Pa=p_vac_Pa,
            p_v_sol_Pa=p_v_sol_mean,
            p_v_sink_Pa=p_vac_Pa,
            delta_pv_Pa=delta_pv,
            Q_thermal_W=0.0,
            Q_sensible_loss_W=0.0,
            P_vacuum_W=0.0,
            P_sol_pump_W=0.0,
            membrane_area_m2=float("inf"),
            notes="Vacuum pressure too high for desorption.",
        )

    vac = vacuum_pump_performance(
        m_dot_vapor_kg_s=m_dot_water_kg_s,
        p_suction_Pa=p_vac_Pa,
        T_vapor_C=T_reg_C,
        T_cond_sink_C=outdoor_air.T_db_C,
        discharge_to_atm=False,
    )
    h_des = licl_enthalpy_absorption_J_kg(0.5 * (xi_weak + xi_strong), T_reg_C)
    cp_sol = licl_cp_J_kgK(0.5 * (xi_weak + xi_strong), 0.5 * (T_reg_C + T_abs_C))
    q_latent = m_dot_water_kg_s * h_des
    q_sensible = m_dot_sol_kg_s * cp_sol * (T_reg_C - T_abs_C) * (1.0 - hx_eff)
    q_total = (q_latent + q_sensible) * 1.08

    mem = estimate_membrane_contactor(
        m_dot_water_kg_s, delta_pv, 0.01, T_reg_C, K_m_kg_m2_s_Pa=3.0e-6
    )
    return RegeneratorResult(
        mode="vacuum_membrane",
        feasible=True,
        T_reg_C=T_reg_C,
        p_reg_Pa=p_vac_Pa,
        p_v_sol_Pa=p_v_sol_mean,
        p_v_sink_Pa=vac.p_discharge_Pa,
        delta_pv_Pa=delta_pv,
        Q_thermal_W=q_total,
        Q_sensible_loss_W=q_sensible,
        P_vacuum_W=vac.electrical_power_W,
        P_sol_pump_W=sol_pump_W,
        membrane_area_m2=mem.area_m2,
        notes=f"Vacuum vol flow={vac.volumetric_flow_m3_h:.1f} m3/h; PR={vac.pressure_ratio:.1f}",
    )


def simulate_pressure_swing_nonthermal(
    outdoor_air: MoistAirState,
    m_dot_water_kg_s: float,
    xi_weak: float,
    xi_strong: float,
    T_sol_C: float = 26.0,
    p_vac_Pa: float = 800.0,
) -> RegeneratorResult:
    """Audit of Research A (non-thermal pressure-swing liquid desiccant). [C]
    Without thermal input, evaporation cools the LiCl solution until p_v,sol == p_vac.
    """
    p_v_sol_mean = 0.5 * (
        licl_vapor_pressure_Pa(xi_weak, T_sol_C) + licl_vapor_pressure_Pa(xi_strong, T_sol_C)
    )
    vac = vacuum_pump_performance(
        m_dot_vapor_kg_s=m_dot_water_kg_s,
        p_suction_Pa=p_vac_Pa,
        T_vapor_C=T_sol_C,
        T_cond_sink_C=outdoor_air.T_db_C,
        discharge_to_atm=True,
    )
    # Adiabatic self-cooling still requires latent heat h_fg from ambient/room/heater
    h_des = licl_enthalpy_absorption_J_kg(0.5 * (xi_weak + xi_strong), T_sol_C)
    return RegeneratorResult(
        mode="pressure_swing_nonthermal",
        feasible=False,
        T_reg_C=T_sol_C,
        p_reg_Pa=p_vac_Pa,
        p_v_sol_Pa=p_v_sol_mean,
        p_v_sink_Pa=101325.0,
        delta_pv_Pa=p_v_sol_mean - p_vac_Pa,
        Q_thermal_W=m_dot_water_kg_s * h_des,
        Q_sensible_loss_W=0.0,
        P_vacuum_W=vac.electrical_power_W,
        P_sol_pump_W=18.0,
        membrane_area_m2=2.5,
        notes="Fails continuous non-thermal claim: requires ~2.5 MJ/kg heat or self-cools & stalls.",
    )
