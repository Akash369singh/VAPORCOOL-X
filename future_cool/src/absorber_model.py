"""Indoor membrane absorber mass and energy balance model."""

from dataclasses import dataclass
from src.psychrometrics import MoistAirState, state_from_T_W
from src.desiccant_properties import (
    licl_vapor_pressure_Pa,
    licl_enthalpy_absorption_J_kg,
    licl_crystallization_limit_xi,
)
from src.membrane_model import estimate_membrane_contactor


@dataclass(frozen=True)
class AbsorberResult:
    feasible: bool
    m_dot_water_kg_s: float
    m_dot_water_kg_h: float
    latent_cooling_W: float
    W_in: float
    W_out: float
    air_out: MoistAirState
    xi_strong: float
    xi_weak: float
    p_v_air_in_Pa: float
    p_v_sol_Pa: float
    delta_pv_mean_Pa: float
    Q_absorption_W: float
    membrane_area_m2: float
    air_dp_Pa: float
    fan_power_W: float


def simulate_absorber(
    air_in: MoistAirState,
    airflow_m3_s: float,
    xi_strong: float,
    T_sol_abs_C: float,
    m_dot_sol_kg_s: float = 0.045,       # [A] Compact residential circulation rate (~2.3 L/min)
    target_latent_W: float = 1100.0,     # [A] Target latent load to decouple
    contactor_eff: float = 0.72,         # [A] Membrane absorber effectiveness
) -> AbsorberResult:
    """Simulate indoor membrane liquid-desiccant absorber. [C]"""
    if xi_strong >= licl_crystallization_limit_xi(T_sol_abs_C):
        raise ValueError(f"xi_strong={xi_strong:.3f} exceeds crystallization limit at {T_sol_abs_C} C.")

    m_dot_da = airflow_m3_s * air_in.rho_da_kg_m3
    p_v_sol = licl_vapor_pressure_Pa(xi_strong, T_sol_abs_C)
    p_v_air_in = air_in.p_v_Pa

    if p_v_air_in <= p_v_sol + 50.0:
        return AbsorberResult(
            feasible=False,
            m_dot_water_kg_s=0.0,
            m_dot_water_kg_h=0.0,
            latent_cooling_W=0.0,
            W_in=air_in.W_kg_kg,
            W_out=air_in.W_kg_kg,
            air_out=air_in,
            xi_strong=xi_strong,
            xi_weak=xi_strong,
            p_v_air_in_Pa=p_v_air_in,
            p_v_sol_Pa=p_v_sol,
            delta_pv_mean_Pa=p_v_air_in - p_v_sol,
            Q_absorption_W=0.0,
            membrane_area_m2=0.0,
            air_dp_Pa=0.0,
            fan_power_W=0.0,
        )

    # Equilibrium humidity ratio at solution surface
    from src.psychrometrics import humidity_ratio_from_pv
    W_eq = humidity_ratio_from_pv(p_v_sol, air_in.p_atm_Pa)
    max_water_kg_s = m_dot_da * max(0.0, air_in.W_kg_kg - W_eq) * contactor_eff
    h_abs = licl_enthalpy_absorption_J_kg(xi_strong, T_sol_abs_C)

    req_water_kg_s = target_latent_W / h_abs
    m_dot_water = min(req_water_kg_s, max_water_kg_s)
    W_out = air_in.W_kg_kg - m_dot_water / m_dot_da
    air_out = state_from_T_W(air_in.T_db_C, W_out, air_in.p_atm_Pa)

    # Desiccant mass conservation: m_salt = xi_strong * m_dot_sol = xi_weak * (m_dot_sol + m_dot_water)
    m_salt = xi_strong * m_dot_sol_kg_s
    xi_weak = m_salt / (m_dot_sol_kg_s + m_dot_water)

    # Log-mean / arithmetic-mean vapor pressure driving force
    p_v_sol_weak = licl_vapor_pressure_Pa(xi_weak, T_sol_abs_C)
    dp_in = p_v_air_in - p_v_sol
    dp_out = max(50.0, air_out.p_v_Pa - p_v_sol_weak)
    delta_pv_mean = 0.5 * (dp_in + dp_out)

    mem = estimate_membrane_contactor(m_dot_water, delta_pv_mean, airflow_m3_s, T_sol_abs_C)
    q_abs = m_dot_water * h_abs

    return AbsorberResult(
        feasible=True,
        m_dot_water_kg_s=m_dot_water,
        m_dot_water_kg_h=m_dot_water * 3600.0,
        latent_cooling_W=m_dot_water * 2450000.0,
        W_in=air_in.W_kg_kg,
        W_out=W_out,
        air_out=air_out,
        xi_strong=xi_strong,
        xi_weak=xi_weak,
        p_v_air_in_Pa=p_v_air_in,
        p_v_sol_Pa=p_v_sol,
        delta_pv_mean_Pa=delta_pv_mean,
        Q_absorption_W=q_abs,
        membrane_area_m2=mem.area_m2,
        air_dp_Pa=mem.air_pressure_drop_Pa,
        fan_power_W=mem.fan_power_W,
    )
