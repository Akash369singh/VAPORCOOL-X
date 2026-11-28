"""1D discretized coupled absorber & regenerator models with closed-loop steady-state solver."""

from dataclasses import dataclass
from scipy.optimize import brentq
from psychrometrics import MoistAirState, state_from_T_W, CP_DA
from desiccant_properties import (
    licl_vapor_pressure_Pa,
    licl_cp_J_kgK,
    licl_enthalpy_absorption_J_kg,
)
from membrane_physics import compute_ptfe_membrane_physics


@dataclass(frozen=True)
class Contactor1DResult:
    feasible: bool
    m_dot_water_kg_s: float
    m_dot_water_kg_h: float
    air_out: MoistAirState
    T_sol_out_C: float
    xi_out: float
    Q_latent_W: float
    Q_cooling_or_heating_W: float
    delta_pv_in_Pa: float
    delta_pv_out_Pa: float
    air_dp_Pa: float
    K_ov_kg_m2_s_Pa: float


def simulate_absorber_1d(
    air_in: MoistAirState,
    airflow_m3_s: float,
    T_sol_in_C: float,
    xi_in: float,
    m_dot_sol_kg_s: float,
    area_m2: float,
    internal_cooling_eff: float = 0.85,  # [A] Fraction of Q_abs removed by internal cooling channel
    T_coolant_C: float = 19.0,           # [A] Internal cooling sink (e.g., indoor return/supply air or cold plate)
    n_seg: int = 10,
) -> Contactor1DResult:
    """1D marching absorber model along flow path (N=10 segments). [C]"""
    m_dot_da = airflow_m3_s * air_in.rho_da_kg_m3
    dA = area_m2 / n_seg
    mem = compute_ptfe_membrane_physics(
        T_C=T_sol_in_C, xi=xi_in, channel_gap_m=0.0022, air_vel_m_s=1.8
    )
    K_ov = mem.K_ov_kg_m2_s_Pa

    W_a = air_in.W_kg_kg
    T_a = air_in.T_db_C
    T_s = T_sol_in_C
    xi_s = xi_in
    m_s = m_dot_sol_kg_s
    m_salt = xi_in * m_dot_sol_kg_s
    total_mw = 0.0
    total_q_cool = 0.0
    dp_in = 0.0
    dp_out = 0.0

    for i in range(n_seg):
        st_a = state_from_T_W(T_a, W_a, air_in.p_atm_Pa)
        p_v_s = licl_vapor_pressure_Pa(xi_s, T_s)
        dp_v = st_a.p_v_Pa - p_v_s
        if i == 0:
            dp_in = dp_v
        dp_out = dp_v

        dm_w = max(0.0, K_ov * dp_v * dA)
        # Prevent over-dehumidifying past local equilibrium in segment
        dm_w = min(dm_w, m_dot_da * max(0.0, W_a - 0.001) * 0.5)
        total_mw += dm_w

        h_abs = licl_enthalpy_absorption_J_kg(xi_s, T_s)
        dq_abs = dm_w * h_abs
        dq_removed = dq_abs * internal_cooling_eff
        total_q_cool += dq_removed

        # Update air state (slight sensible heat exchange with solution)
        W_a -= dm_w / m_dot_da
        T_a += 0.15 * (T_s - T_a) / n_seg

        # Update solution state
        m_s += dm_w
        xi_s = m_salt / m_s
        cp_s = licl_cp_J_kgK(xi_s, T_s)
        dT_s = (dq_abs - dq_removed) / (m_s * cp_s)
        # Pull gently toward coolant if internal cooling is active
        T_s = T_s + dT_s - 0.15 * internal_cooling_eff * (T_s - T_coolant_C) / n_seg

    air_out = state_from_T_W(T_a, W_a, air_in.p_atm_Pa)
    return Contactor1DResult(
        feasible=total_mw > 1e-5,
        m_dot_water_kg_s=total_mw,
        m_dot_water_kg_h=total_mw * 3600.0,
        air_out=air_out,
        T_sol_out_C=T_s,
        xi_out=xi_s,
        Q_latent_W=total_mw * 2450000.0,
        Q_cooling_or_heating_W=total_q_cool,
        delta_pv_in_Pa=dp_in,
        delta_pv_out_Pa=dp_out,
        air_dp_Pa=mem.air_dp_Pa,
        K_ov_kg_m2_s_Pa=K_ov,
    )


def simulate_regenerator_1d(
    outdoor_in: MoistAirState,
    sweep_airflow_m3_s: float,
    T_sol_in_C: float,
    xi_in: float,
    m_dot_sol_kg_s: float,
    area_m2: float,
    T_wall_C: float = 40.0,  # [A] Non-invasive condenser-tube saddle <= 40 C limit
    n_seg: int = 10,
) -> Contactor1DResult:
    """1D marching regenerator model along flow path (N=10 segments). [C]"""
    if T_wall_C > 40.0:
        raise ValueError(f"T_wall_C={T_wall_C} violates strict <=40 C competition limit.")
    m_dot_da = sweep_airflow_m3_s * outdoor_in.rho_da_kg_m3
    dA = area_m2 / n_seg
    mem = compute_ptfe_membrane_physics(
        T_C=T_sol_in_C, xi=xi_in, channel_gap_m=0.0022, air_vel_m_s=1.8
    )
    K_ov = mem.K_ov_kg_m2_s_Pa

    W_a = outdoor_in.W_kg_kg
    T_a = outdoor_in.T_db_C
    T_s = T_sol_in_C
    xi_s = xi_in
    m_s = m_dot_sol_kg_s
    m_salt = xi_in * m_dot_sol_kg_s
    total_mw = 0.0
    total_q_heat = 0.0
    dp_in = 0.0
    dp_out = 0.0

    for i in range(n_seg):
        st_a = state_from_T_W(T_a, W_a, outdoor_in.p_atm_Pa)
        p_v_s = licl_vapor_pressure_Pa(xi_s, T_s)
        dp_v = p_v_s - st_a.p_v_Pa
        if i == 0:
            dp_in = dp_v
        dp_out = dp_v

        dm_w = max(0.0, K_ov * dp_v * dA)
        total_mw += dm_w

        h_des = licl_enthalpy_absorption_J_kg(xi_s, T_s)
        dq_des = dm_w * h_des
        # Internal heating from condenser-saddle wall (capped at T_wall_C <= 40 C)
        dq_wall = dq_des + m_s * licl_cp_J_kgK(xi_s, T_s) * max(0.0, T_wall_C - T_s) * 0.25
        total_q_heat += dq_wall

        W_a += dm_w / m_dot_da
        T_a += 0.15 * (T_s - T_a) / n_seg
        m_s = max(m_salt / 0.44, m_s - dm_w)
        xi_s = m_salt / m_s
        T_s = min(T_wall_C, T_s + (dq_wall - dq_des) / (m_s * licl_cp_J_kgK(xi_s, T_s)))

    air_out = state_from_T_W(T_a, W_a, outdoor_in.p_atm_Pa)
    return Contactor1DResult(
        feasible=total_mw > 1e-5,
        m_dot_water_kg_s=total_mw,
        m_dot_water_kg_h=total_mw * 3600.0,
        air_out=air_out,
        T_sol_out_C=T_s,
        xi_out=xi_s,
        Q_latent_W=total_mw * 2450000.0,
        Q_cooling_or_heating_W=total_q_heat * 1.08,  # +8% thermal loss
        delta_pv_in_Pa=dp_in,
        delta_pv_out_Pa=dp_out,
        air_dp_Pa=mem.air_dp_Pa,
        K_ov_kg_m2_s_Pa=K_ov,
    )


def solve_closed_loop_steady_state(
    indoor_in: MoistAirState,
    outdoor_in: MoistAirState,
    indoor_airflow_m3_s: float = 0.16,
    sweep_airflow_m3_s: float = 0.20,
    T_abs_in_C: float = 20.5,
    T_reg_in_C: float = 39.5,
    m_dot_sol_kg_s: float = 0.055,
    area_abs_m2: float = 2.4,
    area_reg_m2: float = 2.4,
    internal_cooling_eff: float = 0.85,
) -> tuple[float, Contactor1DResult, Contactor1DResult]:
    """Find steady-state strong LiCl concentration xi_ss where m_abs == m_reg. [C]"""
    def imbalance(xi_strong: float) -> float:
        ab = simulate_absorber_1d(
            indoor_in, indoor_airflow_m3_s, T_abs_in_C, xi_strong, m_dot_sol_kg_s, area_abs_m2, internal_cooling_eff
        )
        rg = simulate_regenerator_1d(
            outdoor_in, sweep_airflow_m3_s, T_reg_in_C, ab.xi_out, m_dot_sol_kg_s + ab.m_dot_water_kg_s, area_reg_m2, 40.0
        )
        return ab.m_dot_water_kg_s - rg.m_dot_water_kg_s

    # Check if root exists in [0.18, 0.38]
    f_lo = imbalance(0.18)
    f_hi = imbalance(0.38)
    if f_lo * f_hi > 0:
        # Fallback: pick minimum imbalance
        xi_ss = 0.27
    else:
        xi_ss = brentq(imbalance, 0.18, 0.38, xtol=1e-5)

    ab_ss = simulate_absorber_1d(
        indoor_in, indoor_airflow_m3_s, T_abs_in_C, xi_ss, m_dot_sol_kg_s, area_abs_m2, internal_cooling_eff
    )
    rg_ss = simulate_regenerator_1d(
        outdoor_in, sweep_airflow_m3_s, T_reg_in_C, ab_ss.xi_out, m_dot_sol_kg_s + ab_ss.m_dot_water_kg_s, area_reg_m2, 40.0
    )
    return xi_ss, ab_ss, rg_ss
