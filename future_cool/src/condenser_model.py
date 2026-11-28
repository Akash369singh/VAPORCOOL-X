"""Outdoor condenser, evaporative pre-cooler (C2), and compressor power model."""

from dataclasses import dataclass
from src.psychrometrics import MoistAirState, state_from_T_W


@dataclass(frozen=True)
class CondenserPreCoolResult:
    T_cond_air_in_C: float
    T_cond_air_cooled_C: float
    delta_T_cond_K: float
    water_evap_kg_h: float
    compressor_saving_pct: float


def simulate_evaporative_precooler(
    outdoor_air: MoistAirState,
    condenser_airflow_m3_s: float = 0.65,
    pad_effectiveness: float = 0.65,  # [L] Compact cellulose pad + condensate mist (Ahmed 2025)
    available_condensate_kg_h: float = 1.6,
    saving_pct_per_K: float = 2.2,
) -> CondenserPreCoolResult:
    """Simulate condensate-fed evaporative pre-cooling of condenser inlet air. [C]"""
    wet_bulb_depression = max(0.0, outdoor_air.T_db_C - outdoor_air.T_wb_C)
    max_temp_drop = pad_effectiveness * wet_bulb_depression
    T_cooled = outdoor_air.T_db_C - max_temp_drop

    # Water required to achieve max_temp_drop adiabatically (h_fg ~ 2430 kJ/kg)
    m_dot_da = condenser_airflow_m3_s * outdoor_air.rho_da_kg_m3
    req_water_kg_s = (m_dot_da * 1006.0 * max_temp_drop) / 2430000.0
    req_water_kg_h = req_water_kg_s * 3600.0

    # Cap by available condensate (or operate in partial/pulsed mode)
    if req_water_kg_h > available_condensate_kg_h and req_water_kg_h > 0:
        fraction = available_condensate_kg_h / req_water_kg_h
        actual_drop = max_temp_drop * fraction
        actual_water_kg_h = available_condensate_kg_h
    else:
        actual_drop = max_temp_drop
        actual_water_kg_h = req_water_kg_h

    T_final = outdoor_air.T_db_C - actual_drop
    saving_pct = actual_drop * saving_pct_per_K

    return CondenserPreCoolResult(
        T_cond_air_in_C=outdoor_air.T_db_C,
        T_cond_air_cooled_C=T_final,
        delta_T_cond_K=actual_drop,
        water_evap_kg_h=actual_water_kg_h,
        compressor_saving_pct=saving_pct,
    )
