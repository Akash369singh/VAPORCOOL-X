"""PTFE membrane mass-transfer resistance & Young-Laplace LEP model."""

import math
from dataclasses import dataclass
from desiccant_properties import licl_surface_tension_N_m, licl_viscosity_Pa_s, licl_density_kg_m3

M_WATER = 0.01801528  # kg/mol
R_UNIV = 8.31446      # J/(mol*K)


@dataclass(frozen=True)
class MembranePhysicsResult:
    K_ov_kg_m2_s_Pa: float
    R_gas_pct: float
    R_mem_pct: float
    R_liq_pct: float
    lep_Pa: float
    lep_kPa: float
    safety_factor: float
    air_dp_Pa: float


def compute_ptfe_membrane_physics(
    T_C: float = 28.0,
    xi: float = 0.27,
    pore_diam_um: float = 0.22,        # [L] Commercial hydrophobic PTFE
    porosity: float = 0.78,             # [L]
    thickness_um: float = 65.0,         # [L] Active PTFE layer thickness
    tortuosity: float = 1.6,            # [L]
    contact_angle_deg: float = 118.0,   # [L] PTFE-aqueous LiCl contact angle
    B_geom: float = 0.70,               # [L] Non-cylindrical pore geometry factor
    channel_gap_m: float = 0.004,       # [A] 4 mm air-channel spacing
    air_vel_m_s: float = 1.5,           # [A] Air velocity in plate channel
    liq_op_pressure_Pa: float = 12000.0 # [A] 12 kPa max solution pump head
) -> MembranePhysicsResult:
    """Compute series mass-transfer resistances (gas + membrane + liquid) & LEP. [C]"""
    T_K = T_C + 273.15
    d_p = pore_diam_um * 1e-6
    delta = thickness_um * 1e-6

    # 1. Membrane resistance via Bosanquet (Knudsen + Molecular diffusion)
    D_mol = 2.55e-5 * ((T_K / 298.15) ** 1.75)  # Water vapor in air, m2/s [L]
    D_kn = (d_p / 3.0) * math.sqrt((8.0 * R_UNIV * T_K) / (math.pi * M_WATER))
    D_eff = (porosity / tortuosity) / (1.0 / D_mol + 1.0 / D_kn)
    K_mem = (D_eff * M_WATER) / (delta * R_UNIV * T_K)
    R_mem = 1.0 / K_mem

    # 2. Gas-side boundary layer resistance (laminar parallel-plate Sh ~ 7.54)
    d_h = 2.0 * channel_gap_m
    Sh = 7.54
    k_g_m_s = Sh * D_mol / d_h
    K_gas = (k_g_m_s * M_WATER) / (R_UNIV * T_K)
    R_gas = 1.0 / K_gas

    # 3. Liquid-side concentration-polarization resistance (~15% of gas resistance for thin falling film)
    R_liq = 0.15 * R_gas

    R_tot = R_gas + R_mem + R_liq
    K_ov = 1.0 / R_tot

    # 4. Young-Laplace Liquid Entry Pressure (LEP)
    gamma_L = licl_surface_tension_N_m(xi, T_C)
    r_max = 0.5 * d_p * 1.25  # Allow 25% max-to-mean pore size factor [A]
    theta_rad = math.radians(contact_angle_deg)
    lep_Pa = -B_geom * gamma_L * math.cos(theta_rad) / r_max
    sf = lep_Pa / max(100.0, liq_op_pressure_Pa)

    # 5. Laminar/transitional air-side pressure drop for 0.35 m flow length + entrance/exit
    L_flow = 0.35
    rho_a = 1.16
    mu_a = 1.85e-5
    Re = rho_a * air_vel_m_s * d_h / mu_a
    f_darcy = 96.0 / max(100.0, Re) if Re < 2300 else 0.316 / (Re ** 0.25)
    dp_air = (f_darcy * (L_flow / d_h) + 1.5) * 0.5 * rho_a * (air_vel_m_s ** 2)

    return MembranePhysicsResult(
        K_ov_kg_m2_s_Pa=K_ov,
        R_gas_pct=100.0 * R_gas / R_tot,
        R_mem_pct=100.0 * R_mem / R_tot,
        R_liq_pct=100.0 * R_liq / R_tot,
        lep_Pa=lep_Pa,
        lep_kPa=lep_Pa / 1000.0,
        safety_factor=sf,
        air_dp_Pa=dp_air,
    )
