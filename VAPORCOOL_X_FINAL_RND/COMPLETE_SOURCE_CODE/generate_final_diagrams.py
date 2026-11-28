"""Generate corrected System Architecture & 9-State ECE FSM Control Diagrams."""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ROOT = Path(__file__).resolve().parent.parent


def _box(ax, x, y, w, h, title, sub="", fc="#f8fafc", ec="#1e3a8a", lw=1.5, ts=8.2):
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.03", fc=fc, ec=ec, lw=lw))
    if sub:
        ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center", fontsize=ts, fontweight="bold", color="#0f172a")
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center", fontsize=6.7, color="#334155")
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=ts, fontweight="bold", color="#0f172a")


def _arr(ax, x1, y1, x2, y2, lbl="", col="#1d4ed8", ls="-", lx=0.0, ly=0.0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>,head_width=0.22,head_length=0.4", color=col, lw=1.5, ls=ls))
    if lbl:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, lbl, ha="center", va="center", fontsize=6.8, color=col, fontweight="bold")


def draw_arch():
    fig, ax = plt.subplots(figsize=(9.5, 4.8), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    ax.add_patch(patches.Rectangle((0.2, 0.3), 4.3, 4.5, fc="#eff6ff", ec="#93c5fd", ls="--", lw=1.2))
    ax.text(2.35, 4.62, "INDOOR UNIT (Internally-Cooled 3-Fluid Absorber)", ha="center", fontsize=8.8, fontweight="bold", color="#1e40af")
    ax.add_patch(patches.Rectangle((5.5, 0.3), 4.3, 4.5, fc="#fff7ed", ec="#fdba74", ls="--", lw=1.2))
    ax.text(7.65, 4.62, "OUTDOOR UNIT (Tube-Saddle <=40 C Regenerator)", ha="center", fontsize=8.8, fontweight="bold", color="#9a3412")

    _box(ax, 0.45, 2.75, 2.0, 1.4, "3-Fluid PTFE Absorber", "2.4 m2 (2 mm gap)\n26.7-28.0% LiCl @ 20.5 C\nInternally Cooled (85%)", fc="#dbeafe", ec="#1d4ed8")
    _box(ax, 2.65, 2.75, 1.65, 1.4, "1.5 TR Evaporator", "+2.5 K Tevap Lift\nHandles Q_sens + Q_abs\n+ Residual Latent", fc="#e0f2fe", ec="#0284c7")
    _box(ax, 1.4, 0.6, 2.0, 1.0, "Sealed Sump + Tray", "3.0 L Inventory\nFloat + Leak Interlock", fc="#f1f5f9", ec="#475569")
    _box(ax, 4.45, 1.85, 1.1, 1.2, "Polymer\nPlate HX", "eff = 0.78\nPP/PVDF", fc="#fef3c7", ec="#b45309")

    _box(ax, 5.75, 2.75, 2.0, 1.4, "PTFE Sweep Regenerator", "2.4 m2 (LEP=198 kPa)\nTube-Saddle Heat <=40 C\n101.3 kPa Sweep Air", fc="#ffedd5", ec="#c2410c")
    _box(ax, 7.95, 2.75, 1.65, 1.4, "Condenser + Res. C2", "45-48 C Tube Saddle\n(No Pipe Cut!)\n+ Residual Evap Pad", fc="#fee2e2", ec="#b91c1c")
    _box(ax, 6.6, 0.6, 2.1, 1.0, "12V BLDC Mag-Pump", "12 W (<12 kPa Head)\n+ 14 W Sweep Fan", fc="#f1f5f9", ec="#475569")

    _arr(ax, 0.2, 3.55, 0.45, 3.55, "", "#0369a1")
    _arr(ax, 2.45, 3.45, 2.65, 3.45, "Pre-Dried", "#0369a1", ly=0.18)
    _arr(ax, 4.3, 3.45, 4.55, 3.45, "", "#0369a1")
    _arr(ax, 1.4, 2.75, 1.9, 1.6, "Weak LiCl", "#dc2626", lx=-0.45)
    _arr(ax, 3.4, 1.1, 4.45, 2.15, "To HX", "#dc2626", ly=-0.2)
    _arr(ax, 5.55, 2.65, 5.75, 3.05, "Preheated", "#dc2626", ly=0.22)
    _arr(ax, 7.75, 3.45, 7.95, 3.45, "<=40C", "#b91c1c")
    _arr(ax, 6.75, 2.75, 6.75, 1.6, "Strong LiCl", "#15803d", lx=0.48)
    _arr(ax, 6.6, 1.1, 5.55, 2.05, "", "#15803d")
    _arr(ax, 4.45, 2.65, 2.45, 3.05, "Cooled Strong LiCl", "#15803d", ly=0.22)
    _arr(ax, 3.45, 2.75, 8.75, 2.75, "Residual Evaporator Condensate Only (0.72-0.84 kg/h)", "#0d9488", ls="--", ly=-0.18)

    ax.set_title("VAPORCOOL-X v2: Corrected First-Law System Architecture (No Phantom Condensate)", fontsize=10.5, fontweight="bold", pad=8)
    plt.tight_layout()
    fig.savefig(ROOT / "SYSTEM_ARCHITECTURE_DIAGRAM.png", dpi=300)
    plt.close(fig)


def draw_ece():
    fig, ax = plt.subplots(figsize=(9.2, 4.4), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.8)
    ax.axis("off")

    _box(ax, 0.3, 3.0, 2.3, 1.3, "Air & Temp Sensors", "2x SHT45 (I2C Mux)\n2x DS18B20 (T_abs, T_reg)\nT_dp & p_v Calculation", fc="#e0f2fe", ec="#0284c7")
    _box(ax, 0.3, 1.45, 2.3, 1.25, "Solution & Power", "EC Probe (xi_LiCl +/-1%)\nFlow Hall + Float Level\nINA226 (V/I/W)", fc="#fef3c7", ec="#d97706")
    _box(ax, 0.3, 0.25, 2.3, 0.95, "Safety Interlocks", "Dual-Wall Leak Strip\nWatchdog Timer (WDT)", fc="#fee2e2", ec="#b91c1c")

    _box(ax, 3.4, 1.4, 2.9, 2.2, "ESP32-S3-WROOM-1\n9-State FSM Controller", "1: Startup/Self-Check\n2: Normal Dehumid\n3: <=40C Regen  4: Eco-Bypass\n5: Hot-Dry  6: High-Humidity\n7: Low-Heat  8: Leak Shutdown\n9: Safe Recovery", fc="#dcfce7", ec="#15803d", ts=8.4)

    _box(ax, 7.1, 3.1, 2.5, 1.1, "PWM Actuators", "BLDC Pump (MOSFET PWM)\nAbsorber & Sweep Fans", fc="#dbeafe", ec="#1d4ed8")
    _box(ax, 7.1, 1.7, 2.5, 1.1, "Valves & Bypass", "3-Way Bypass Damper\nCondensate Solenoid", fc="#f1f5f9", ec="#475569")
    _box(ax, 7.1, 0.35, 2.5, 1.05, "Fault Log & Telemetry", "LittleFS Ring Buffer\nBLE/Wi-Fi Status + Buzzer", fc="#ffedd5", ec="#c2410c")

    _arr(ax, 2.6, 3.65, 3.4, 2.9, "I2C / 1-Wire", "#0284c7")
    _arr(ax, 2.6, 2.05, 3.4, 2.4, "ADC / I2C", "#d97706")
    _arr(ax, 2.6, 0.72, 3.4, 1.7, "HW IRQ", "#b91c1c")
    _arr(ax, 6.3, 2.9, 7.1, 3.65, "PWM", "#15803d")
    _arr(ax, 6.3, 2.4, 7.1, 2.25, "GPIO/Relay", "#475569")
    _arr(ax, 6.3, 1.8, 7.1, 0.85, "SPI/UART", "#c2410c")

    ax.set_title("VAPORCOOL-X v2: ESP32-S3 9-State Finite-State Machine & Safety Architecture", fontsize=10.5, fontweight="bold", pad=8)
    plt.tight_layout()
    fig.savefig(ROOT / "ECE_CONTROL_DIAGRAM.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    draw_arch()
    draw_ece()
    print("Final diagrams generated.")
