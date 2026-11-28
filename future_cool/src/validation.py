"""Independent thermodynamic, conservation, and benchmark validation suite."""

from src.psychrometrics import state_from_T_RH, p_sat_water_Pa
from src.desiccant_properties import licl_water_activity, licl_vapor_pressure_Pa
from src.absorber_model import simulate_absorber


def run_validation_checks() -> list[dict]:
    """Run independent benchmark, conservation, and limiting-case checks. [C]"""
    checks = []

    # 1. Psychrometric benchmark: 25 C, 50% RH -> W ~ 0.00988 kg/kg, Tdp ~ 13.86 C
    st = state_from_T_RH(25.0, 0.50)
    checks.append({
        "test": "Psychrometric Benchmark (25C, 50% RH)",
        "expected": "W=0.00988 kg/kg, Tdp=13.86 C",
        "observed": f"W={st.W_kg_kg:.5f} kg/kg, Tdp={st.T_dp_C:.2f} C",
        "passed": abs(st.W_kg_kg - 0.00988) < 0.0001 and abs(st.T_dp_C - 13.86) < 0.15,
    })

    # 2. Conde (2004) LiCl benchmark vs Greenspan (1977) saturated ERH at 25 C (~45% -> ~11.3-11.5%)
    aw_45 = licl_water_activity(0.45, 25.0)
    checks.append({
        "test": "Conde (2004) LiCl Water Activity (45 wt%, 25C)",
        "expected": "0.110 <= aw <= 0.120",
        "observed": f"aw={aw_45:.4f}",
        "passed": 0.110 <= aw_45 <= 0.120,
    })

    # 3. Pure water limit (xi = 0.0 -> aw = 1.0)
    aw_0 = licl_water_activity(0.0, 30.0)
    checks.append({
        "test": "Limiting Case: Pure Water (xi=0.0)",
        "expected": "aw=1.0000",
        "observed": f"aw={aw_0:.4f}",
        "passed": abs(aw_0 - 1.0) < 1e-6,
    })

    # 4. Absorber salt & water mass conservation
    air_in = state_from_T_RH(26.0, 0.65)
    m_sol = 0.045
    res = simulate_absorber(air_in, 0.2556, xi_strong=0.26, T_sol_abs_C=24.5, m_dot_sol_kg_s=m_sol)
    salt_in = 0.26 * m_sol
    salt_out = res.xi_weak * (m_sol + res.m_dot_water_kg_s)
    checks.append({
        "test": "Absorber Salt & Water Mass Conservation",
        "expected": f"salt_in={salt_in:.6f} kg/s",
        "observed": f"salt_out={salt_out:.6f} kg/s",
        "passed": abs(salt_in - salt_out) < 1e-9,
    })

    # 5. Vapor pressure ladder check at 40 C in Mumbai Monsoon (30C, 80% RH -> pv = 3396 Pa)
    out_monsoon = state_from_T_RH(30.0, 0.80)
    pv_24 = licl_vapor_pressure_Pa(0.24, 40.0)
    pv_32 = licl_vapor_pressure_Pa(0.32, 40.0)
    checks.append({
        "test": "Regeneration Ladder at 40C (Monsoon pv_out=3.40 kPa)",
        "expected": "24% LiCl > pv_out (feasible); 32% LiCl < pv_out (infeasible)",
        "observed": f"pv(24%)={pv_24/1000:.2f} kPa, pv(32%)={pv_32/1000:.2f} kPa",
        "passed": pv_24 > out_monsoon.p_v_Pa and pv_32 < out_monsoon.p_v_Pa,
    })

    return checks
