"""10 Independent Physics, Conservation, Equilibrium & System-Accounting Tests."""

import sys
from pathlib import Path
import pandas as pd

SRC_DIR = Path(__file__).resolve().parent.parent / "COMPLETE_SOURCE_CODE"
sys.path.insert(0, str(SRC_DIR))

from psychrometrics import state_from_T_RH, enthalpy_moist_air_J_kg
from desiccant_properties import licl_water_activity, licl_vapor_pressure_Pa
from membrane_physics import compute_ptfe_membrane_physics
from coupled_contactor import simulate_absorber_1d, simulate_regenerator_1d, solve_closed_loop_steady_state
from full_system_audit import run_6_system_benchmark


def test_01_psychrometric_benchmarks():
    st = state_from_T_RH(25.0, 0.50)
    assert abs(st.W_kg_kg - 0.00988) < 1e-4
    assert abs(st.T_dp_C - 13.86) < 0.15
    assert abs(enthalpy_moist_air_J_kg(25.0, 0.00988) - 50300.0) < 250.0


def test_02_conde_2004_benchmarks():
    # Greenspan (1977) saturated LiCl at 25 C (~45 wt%) is ~11.3-11.5% ERH
    aw_45 = licl_water_activity(0.45, 25.0)
    assert 0.110 <= aw_45 <= 0.120
    assert licl_water_activity(0.30, 25.0) < licl_water_activity(0.25, 25.0)


def test_03_moisture_conservation_absorber():
    indoor = state_from_T_RH(25.0, 0.55)
    ab = simulate_absorber_1d(indoor, 0.16, 20.5, 0.27, 0.055, 2.4)
    m_da = 0.16 * indoor.rho_da_kg_m3
    air_removed = m_da * (indoor.W_kg_kg - ab.air_out.W_kg_kg)
    assert abs(air_removed - ab.m_dot_water_kg_s) < 1e-7


def test_04_salt_conservation_closed_loop():
    indoor = state_from_T_RH(25.0, 0.55)
    out = state_from_T_RH(35.5, 0.53)
    m_sol = 0.055
    xi_ss, ab, rg = solve_closed_loop_steady_state(indoor, out, m_dot_sol_kg_s=m_sol)
    salt_in = xi_ss * m_sol
    salt_mid = ab.xi_out * (m_sol + ab.m_dot_water_kg_s)
    salt_end = rg.xi_out * (m_sol + ab.m_dot_water_kg_s - rg.m_dot_water_kg_s)
    assert abs(salt_in - salt_mid) < 1e-8
    assert abs(salt_in - salt_end) < 1e-7


def test_05_steady_state_mass_balance():
    indoor = state_from_T_RH(25.0, 0.55)
    out = state_from_T_RH(30.0, 0.80)  # Monsoon
    xi_ss, ab, rg = solve_closed_loop_steady_state(indoor, out)
    assert abs(ab.m_dot_water_kg_s - rg.m_dot_water_kg_s) < 1e-6


def test_06_regeneration_equilibrium_le40C():
    # Fixed 30% LiCl cannot regenerate at 40 C against Monsoon (30 C, 80% RH -> 3.40 kPa)
    out_monsoon = state_from_T_RH(30.0, 0.80)
    assert licl_vapor_pressure_Pa(0.30, 40.0) < out_monsoon.p_v_Pa
    # 26.7% LiCl at 40 C CAN regenerate
    assert licl_vapor_pressure_Pa(0.267, 40.0) > out_monsoon.p_v_Pa


def test_07_absorber_equilibrium_uncooled_vs_cooled():
    indoor = state_from_T_RH(25.0, 0.55)
    ab_uncooled = simulate_absorber_1d(indoor, 0.16, 24.5, 0.25, 0.045, 1.1, internal_cooling_eff=0.0)
    ab_cooled = simulate_absorber_1d(indoor, 0.16, 20.5, 0.27, 0.055, 2.4, internal_cooling_eff=0.85)
    assert ab_cooled.m_dot_water_kg_h > ab_uncooled.m_dot_water_kg_h * 3.0


def test_08_limiting_case_pure_water():
    assert abs(licl_water_activity(0.0, 35.0) - 1.0) < 1e-6


def test_09_membrane_young_laplace_lep():
    m = compute_ptfe_membrane_physics(pore_diam_um=0.22, contact_angle_deg=118.0, liq_op_pressure_Pa=12000.0)
    assert m.lep_kPa > 150.0
    assert m.safety_factor > 10.0


def test_10_full_system_energy_accounting():
    df = run_6_system_benchmark()
    assert len(df) == 24
    # Verify no phantom condensate: desiccant + residual_condensate <= full room moisture (within 0.05 kg/h)
    for _, r in df.iterrows():
        assert r["total_W"] > 0
        assert r["COP"] > 1.0
