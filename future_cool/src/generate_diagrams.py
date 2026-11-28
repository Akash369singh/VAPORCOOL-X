"""Generate crisp 300 DPI engineering architecture, retrofit, and ECE control diagrams."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ROOT = Path(__file__).resolve().parent.parent


def _box(ax, x, y, w, h, title, subtitle="", fc="#f0f4f8", ec="#1e3a5f", lw=1.6, title_size=8.5):
    rect = patches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03",
        facecolor=fc, edgecolor=ec, linewidth=lw
    )
    ax.add_patch(rect)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.64, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color="#0f172a")
        ax.text(x + w / 2, y + h * 0.28, subtitle, ha="center", va="center", fontsize=7.0, color="#334155")
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color="#0f172a")


def _arrow(ax, x1, y1, x2, y2, label="", color="#1d4ed8", lw=1.6, ls="-", lx=0.0, ly=0.025):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.45", color=color, lw=lw, linestyle=ls)
    )
    if label:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, ha="center", va="center", fontsize=7.0, color=color, fontweight="bold")


def draw_system_pfd():
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    # Zone backgrounds
    ax.add_patch(patches.Rectangle((0.2, 0.3), 4.3, 4.5, fc="#eff6ff", ec="#93c5fd", ls="--", lw=1.2))
    ax.text(2.35, 4.62, "INDOOR UNIT RETROFIT (No Refrigerant Cut)", ha="center", fontsize=9, fontweight="bold", color="#1e40af")

    ax.add_patch(patches.Rectangle((5.5, 0.3), 4.3, 4.5, fc="#fff7ed", ec="#fdba74", ls="--", lw=1.2))
    ax.text(7.65, 4.62, "OUTDOOR UNIT RETROFIT (<=40 C Waste Heat)", ha="center", fontsize=9, fontweight="bold", color="#9a3412")

    # Indoor components
    _box(ax, 0.45, 2.8, 1.9, 1.3, "Membrane Absorber", "PTFE Flat-Plate (1.1 m2)\n24-26% LiCl @ ~24.5 C", fc="#dbeafe", ec="#1d4ed8")
    _box(ax, 2.6, 2.8, 1.65, 1.3, "1.5 TR Evaporator", "Lifted T_evap (+4 K)\nSensible Cooling", fc="#e0f2fe", ec="#0284c7")
    _box(ax, 1.4, 0.65, 2.0, 1.0, "Sump + Leak Tray", "2.5 L Inventory\nFloat & EC Sensor", fc="#f1f5f9", ec="#475569")

    # Solution HX in middle
    _box(ax, 4.45, 1.9, 1.1, 1.2, "Solution\nPlate HX", "eff = 0.78\nPolymer", fc="#fef3c7", ec="#b45309")

    # Outdoor components
    _box(ax, 5.8, 2.8, 1.9, 1.3, "Membrane Regenerator", "Sweep-Air PTFE (1.1 m2)\nT_reg <= 40 C (101 kPa)", fc="#ffedd5", ec="#c2410c")
    _box(ax, 7.95, 2.8, 1.65, 1.3, "Condenser + C2 Pad", "Waste Heat HX (40 C)\n+ Evap Pre-Cooler", fc="#fee2e2", ec="#b91c1c")
    _box(ax, 6.6, 0.65, 2.1, 1.0, "BLDC Micro-Pump", "12 V, 12 W Mag-Drive\n+ Condensate Valve", fc="#f1f5f9", ec="#475569")

    # Air flows
    _arrow(ax, 0.25, 3.65, 0.45, 3.65, "", color="#0369a1")
    ax.text(0.18, 3.92, "Room\nAir", fontsize=7, color="#0369a1", fontweight="bold")
    _arrow(ax, 2.35, 3.45, 2.6, 3.45, "Dry", color="#0369a1")
    _arrow(ax, 4.25, 3.45, 4.5, 3.45, "", color="#0369a1")
    ax.text(4.38, 3.72, "Cool\nDry Air", fontsize=7, color="#0369a1", fontweight="bold")

    # Solution loop
    _arrow(ax, 1.4, 2.8, 1.9, 1.65, "Weak LiCl", color="#dc2626", lx=-0.45, ly=0.0)
    _arrow(ax, 3.4, 1.15, 4.45, 2.2, "To HX", color="#dc2626", lx=0.0, ly=-0.22)
    _arrow(ax, 5.55, 2.7, 5.8, 3.1, "Preheated", color="#dc2626", lx=-0.1, ly=0.22)
    _arrow(ax, 7.7, 3.45, 7.95, 3.45, "40C", color="#b91c1c")
    _arrow(ax, 6.75, 2.8, 6.75, 1.65, "Strong LiCl", color="#15803d", lx=0.45, ly=0.0)
    _arrow(ax, 6.6, 1.15, 5.55, 2.1, "", color="#15803d")
    _arrow(ax, 4.45, 2.7, 2.35, 3.1, "Cooled Strong LiCl", color="#15803d", lx=0.0, ly=0.22)

    # Condensate line
    _arrow(ax, 3.4, 2.8, 8.75, 2.8, "Recovered Condensate -> Evap Pre-Cooler", color="#0d9488", ls="--", ly=-0.18)

    ax.set_title("VAPORCOOL-X: Process-Flow Diagram & Retrofit Integration", fontsize=11, fontweight="bold", pad=8)
    plt.tight_layout()
    for p in ["results/figures/diag1_system_pfd_architecture.png", "report/figures/diag1_system_pfd_architecture.png"]:
        fig.savefig(ROOT / p, dpi=300)
    plt.close(fig)


def draw_ece_control():
    fig, ax = plt.subplots(figsize=(9.0, 4.3), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    _box(ax, 0.4, 2.8, 2.3, 1.3, "Environmental Sensors", "2x SHT45 (Indoor/Outdoor)\nT_db, RH -> T_dp, p_v", fc="#e0f2fe", ec="#0284c7")
    _box(ax, 0.4, 0.8, 2.3, 1.3, "Solution & Safety", "EC Conductivity (xi_LiCl)\nFloat + Drip Leak + INA226", fc="#fef3c7", ec="#d97706")

    _box(ax, 3.6, 1.5, 2.7, 1.8, "ESP32-S3 Smart MCU", "Conde(2004) Lookup Table\nMode Selector & PID\nFault & Leak Interlock", fc="#dcfce7", ec="#15803d", title_size=9.5)

    _box(ax, 7.2, 3.0, 2.4, 1.1, "Mode 1: Hot-Dry", "Bypass Desiccant (0 W)\nRun C2 Evap Pre-Cooler", fc="#f1f5f9", ec="#475569")
    _box(ax, 7.2, 1.75, 2.4, 1.1, "Mode 2: Humid/Monsoon", "Adaptive 24-26% LiCl\n40 C Reg + C2 Pre-Cool", fc="#dbeafe", ec="#1d4ed8")
    _box(ax, 7.2, 0.5, 2.4, 1.1, "Mode 3: Fault / Safe", "p_v,sol <= p_v,out or Leak\nShutdown Pump + Alarm", fc="#fee2e2", ec="#b91c1c")

    _arrow(ax, 2.7, 3.45, 3.6, 2.7, "I2C", color="#0284c7")
    _arrow(ax, 2.7, 1.45, 3.6, 2.1, "ADC / GPIO", color="#d97706")
    _arrow(ax, 6.3, 2.8, 7.2, 3.55, "PWM / SSR", color="#15803d")
    _arrow(ax, 6.3, 2.4, 7.2, 2.3, "PWM", color="#1d4ed8")
    _arrow(ax, 6.3, 1.9, 7.2, 1.05, "Trip", color="#b91c1c")

    ax.set_title("ECE Smart Control Architecture (ESP32-S3 Humidity-Adaptive State Machine)", fontsize=10.5, fontweight="bold", pad=8)
    plt.tight_layout()
    for p in ["results/figures/diag2_ece_smart_control.png", "report/figures/diag2_ece_smart_control.png"]:
        fig.savefig(ROOT / p, dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    draw_system_pfd()
    draw_ece_control()
    print("Diagrams generated successfully.")
