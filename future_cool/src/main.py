"""Main reproducible simulation runner for VAPORCOOL-X."""

import os
import sys
from pathlib import Path
import yaml
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.psychrometrics import state_from_T_RH
from src.desiccant_properties import licl_vapor_pressure_Pa
from src.vacuum_model import vacuum_pump_performance
from src.system_energy import evaluate_all_systems
from src.economics import get_vaporcoolx_bom, compute_economics
from src.validation import run_validation_checks


def ensure_dirs():
    for sub in ["results/csv", "results/figures", "results/validation", "report/figures", "report/tables"]:
        (ROOT / sub).mkdir(parents=True, exist_ok=True)


def generate_figures(df_sys: pd.DataFrame):
    plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3})

    # Fig 1: LiCl Regeneration Feasibility Map (<= 40 C)
    temps = np.linspace(32, 44, 60)
    fig, ax = plt.subplots(figsize=(7.0, 4.2), dpi=300)
    for xi, col in [(0.22, "#1b9e77"), (0.24, "#2b83ba"), (0.26, "#4daf4a"), (0.30, "#ff7f00"), (0.35, "#e41a1c")]:
        pvs = [licl_vapor_pressure_Pa(xi, float(t)) / 1000.0 for t in temps]
        ax.plot(temps, pvs, label=f"LiCl {int(xi*100)} wt%", linewidth=2.0, color=col)
    ax.axhspan(2.98, 3.40, color="#984ea3", alpha=0.14, label="Indian Humid/Monsoon Outdoor pv (2.98-3.40 kPa)")
    ax.axvline(40.0, color="black", linestyle="--", linewidth=1.4, label="Max Allowed T_reg = 40 C")
    ax.set_xlabel("Regeneration Solution Temperature (C)")
    ax.set_ylabel("Equilibrium Vapor Pressure p_v,sol (kPa)")
    ax.set_title("Regeneration Feasibility Map: Adaptive 24-26% LiCl vs Fixed 30-35% LiCl")
    ax.legend(loc="upper left", fontsize=7.5, ncol=2)
    plt.tight_layout()
    for p in ["results/figures/fig1_licl_regeneration_map.png", "report/figures/fig1_licl_regeneration_map.png"]:
        fig.savefig(ROOT / p, dpi=300)
    plt.close(fig)

    # Fig 2: System Power & Electrical Savings Comparison
    climates = df_sys["climate"].unique()
    systems = df_sys["system"].unique()
    fig, ax = plt.subplots(figsize=(8.2, 4.5), dpi=300)
    x = np.arange(len(climates))
    width = 0.13
    colors = ["#7f7f7f", "#66c2a5", "#fc8d62", "#8da0cb", "#e78ac3", "#1b9e77"]
    for i, sys_name in enumerate(systems):
        sub = df_sys[df_sys["system"] == sys_name]
        vals = [sub[sub["climate"] == c]["total_power_W"].values[0] for c in climates]
        ax.bar(x + (i - 2.5) * width, vals, width, label=sys_name, color=colors[i])
    ax.set_xticks(x)
    ax.set_xticklabels([c.split("(")[0].strip() for c in climates], fontsize=8.5)
    ax.set_ylabel("Total Electrical Power (W)")
    ax.set_title("Total Electrical Input Across 6 Systems & 4 Indian Climates (4.7 kW Cooling Load)")
    ax.legend(fontsize=7.2, ncol=2, loc="upper right")
    plt.tight_layout()
    for p in ["results/figures/fig2_system_power_cop_comparison.png", "report/figures/fig2_system_power_cop_comparison.png"]:
        fig.savefig(ROOT / p, dpi=300)
    plt.close(fig)

    # Fig 3: Vacuum Pump Penalty vs Suction Pressure (1.4 kg/h water)
    p_vacs = np.linspace(800, 3200, 50)
    m_w = 1.4 / 3600.0
    p_cond_35 = [vacuum_pump_performance(m_w, float(pv), 38.0, 35.0, False).electrical_power_W for pv in p_vacs]
    p_atm = [vacuum_pump_performance(m_w, float(pv), 26.0, 35.0, True).electrical_power_W for pv in p_vacs]
    fig, ax = plt.subplots(figsize=(6.8, 4.0), dpi=300)
    ax.plot(p_vacs / 1000.0, p_atm, label="Research A (Discharge to 101.3 kPa)", color="#e41a1c", linewidth=2.0)
    ax.plot(p_vacs / 1000.0, p_cond_35, label="VacReg-LD (Compress to 35 C Condenser, 5.63 kPa)", color="#377eb8", linewidth=2.0)
    ax.axhline(26.0, color="#1b9e77", linestyle="--", linewidth=1.8, label="VAPORCOOL-X Aux Power (~26 W, no vacuum pump)")
    ax.set_xlabel("Regenerator Suction Pressure (kPa)")
    ax.set_ylabel("Auxiliary / Vacuum Electrical Power (W)")
    ax.set_title("Why Non-Thermal & Deep-Vacuum Systems Lose Net Efficiency (1.4 kg/h)")
    ax.legend(fontsize=8)
    plt.tight_layout()
    for p in ["results/figures/fig3_vacuum_vs_sweep_penalty.png", "report/figures/fig3_vacuum_vs_sweep_penalty.png"]:
        fig.savefig(ROOT / p, dpi=300)
    plt.close(fig)

    # Fig 4: Payback Sensitivity to Tariff & Operating Hours
    hours = np.linspace(1000, 2400, 30)
    fig, ax = plt.subplots(figsize=(6.8, 4.0), dpi=300)
    for tariff, col in [(6.0, "#377eb8"), (8.0, "#1b9e77"), (10.0, "#e41a1c")]:
        pbs = [compute_economics(190.0, float(h), tariff)["simple_payback_years"] for h in hours]
        ax.plot(hours, pbs, label=f"Tariff = INR {tariff:.0f}/kWh", linewidth=2.0, color=col)
    ax.set_xlabel("Annual AC Operating Hours (h/yr)")
    ax.set_ylabel("Simple Payback Period (Years)")
    ax.set_title("VAPORCOOL-X Retrofit Payback Sensitivity (Avg ~190 W Net Saving)")
    ax.legend(fontsize=8.5)
    plt.tight_layout()
    for p in ["results/figures/fig4_sensitivity_economics.png", "report/figures/fig4_sensitivity_economics.png"]:
        fig.savefig(ROOT / p, dpi=300)
    plt.close(fig)


def main():
    ensure_dirs()
    with open(ROOT / "config/inputs.yaml", "r") as f:
        cfg = yaml.safe_load(f)

    # 1. Validation
    val_df = pd.DataFrame(run_validation_checks())
    val_df.to_csv(ROOT / "results/validation/validation_report.csv", index=False)
    print("=== VALIDATION CHECKS ===")
    print(val_df.to_string(index=False))
    assert val_df["passed"].all(), "One or more validation checks failed!"

    # 2. System comparison
    sys_rows = evaluate_all_systems(cfg)
    df_sys = pd.DataFrame([r.__dict__ for r in sys_rows])
    df_sys.to_csv(ROOT / "results/csv/system_comparison.csv", index=False)
    print("\n=== SYSTEM COMPARISON (SUMMARY) ===")
    cols = ["climate", "system", "feasible_le40C", "total_power_W", "system_cop", "electrical_saving_pct", "operating_mode"]
    print(df_sys[cols].to_string(index=False))

    # 3. Regeneration feasibility map CSV
    reg_rows = []
    for t in [34, 36, 38, 40, 42]:
        for xi in [0.22, 0.24, 0.26, 0.30, 0.35]:
            pv = licl_vapor_pressure_Pa(xi, float(t))
            reg_rows.append({
                "T_reg_C": t,
                "xi_LiCl": xi,
                "p_v_sol_kPa": round(pv / 1000.0, 3),
                "feasible_coastal_2.98kPa": pv > 3080.0,
                "feasible_monsoon_3.40kPa": pv > 3500.0,
            })
    pd.DataFrame(reg_rows).to_csv(ROOT / "results/csv/regeneration_feasibility_map.csv", index=False)

    # 4. Economics & BOM
    bom_df = pd.DataFrame([b.__dict__ for b in get_vaporcoolx_bom()])
    bom_df.to_csv(ROOT / "results/csv/bom_breakdown.csv", index=False)

    # Average power saving of VAPORCOOL-X vs Baseline across 4 climates
    base_p = df_sys[df_sys["system"] == "1. Baseline Split AC"]["total_power_W"].mean()
    hx_p = df_sys[df_sys["system"] == "6. VAPORCOOL-X (Proposed Hybrid)"]["total_power_W"].mean()
    avg_saving_W = base_p - hx_p
    econ = compute_economics(
        avg_saving_W,
        cfg["economics"]["operating_hours_per_year"],
        cfg["economics"]["electricity_tariff_INR_kWh"],
    )
    pd.DataFrame([econ]).to_csv(ROOT / "results/csv/economics_summary.csv", index=False)
    print("\n=== ECONOMICS SUMMARY ===")
    print(econ)

    # 5. Figures
    generate_figures(df_sys)
    print("\nAll CSVs, validation reports, and 300 DPI figures generated successfully.")


if __name__ == "__main__":
    main()
