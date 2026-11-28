"""Membrane contactor mass-transfer and air-side pressure-drop model."""

from dataclasses import dataclass
from src.psychrometrics import R_V


@dataclass(frozen=True)
class MembraneSizingResult:
    area_m2: float
    flux_kg_m2s: float
    delta_pv_Pa: float
    air_pressure_drop_Pa: float
    fan_power_W: float


def estimate_membrane_contactor(
    m_dot_water_kg_s: float,
    delta_pv_mean_Pa: float,
    airflow_m3_s: float,
    T_mean_C: float = 28.0,
    K_m_kg_m2_s_Pa: float = 1.6e-6,  # [L] Typical hydrophobic PTFE/PVDF hollow-fiber/plate module
    face_velocity_m_s: float = 1.8,   # [A] Compact residential module face velocity
    k_dp: float = 18.0,               # [A] Air-side pressure drop coefficient Pa/(m/s)^1.5
    fan_eff: float = 0.55,            # [A] Fan motor + impeller efficiency
) -> MembraneSizingResult:
    """Size membrane area and air-side fan penalty for a given moisture transfer rate. [C]"""
    if delta_pv_mean_Pa <= 10.0:
        return MembraneSizingResult(
            area_m2=float("inf"),
            flux_kg_m2s=0.0,
            delta_pv_Pa=delta_pv_mean_Pa,
            air_pressure_drop_Pa=0.0,
            fan_power_W=0.0,
        )
    flux = K_m_kg_m2_s_Pa * delta_pv_mean_Pa
    area = m_dot_water_kg_s / flux
    dp_air = k_dp * (face_velocity_m_s ** 1.5)
    fan_power = (airflow_m3_s * dp_air) / fan_eff
    return MembraneSizingResult(
        area_m2=area,
        flux_kg_m2s=flux,
        delta_pv_Pa=delta_pv_mean_Pa,
        air_pressure_drop_Pa=dp_air,
        fan_power_W=fan_power,
    )
