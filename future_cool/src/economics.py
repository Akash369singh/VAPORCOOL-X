"""Engineering BOM and annual economic payback model for VAPORCOOL-X."""

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class BOMItem:
    category: str
    component: str
    spec: str
    unit_cost_INR: float
    provenance: str


def get_vaporcoolx_bom() -> List[BOMItem]:
    """Realistic mass-manufacturing BOM (INR) for 1.5 TR residential retrofit. [A]"""
    return [
        BOMItem("Membrane Modules", "Hydrophobic PTFE flat-plate absorber + regenerator cartridges", "~2.2 m2 total, PP frame", 2400.0, "[A]"),
        BOMItem("Desiccant", "Aqueous LiCl solution (26 wt%, 2.5 L inventory)", "Food/HVAC grade + inhibitor", 750.0, "[A]"),
        BOMItem("Fluid Handling", "Brushless DC magnetic-drive micro-pump (12 V, 12 W)", "PP/PVDF wetted parts", 850.0, "[A]"),
        BOMItem("Heat Recovery", "Compact polymer plate solution-to-solution HX + clip-on condenser coil", "0.78 eff, zero refrigerant cut", 1300.0, "[A]"),
        BOMItem("Condenser Pre-Cooler", "Cellulose evaporative pad + micro-dosing solenoid", "Clip-on outdoor frame", 550.0, "[A]"),
        BOMItem("Air Handling", "Low-static tangential bypass fan (12 V, 10 W)", "Quiet <28 dBA", 600.0, "[A]"),
        BOMItem("ECE Smart Control", "ESP32-S3 + 2x SHT45 T/RH + conductivity + leak + INA226 power", "PCB + SSR + enclosure", 1150.0, "[A]"),
        BOMItem("Plumbing & Safety", "Silicone/PTFE tubing, check valves, dual-wall drip pan, float switch", "Leak-containment tray", 650.0, "[A]"),
        BOMItem("Enclosure", "UV-stabilized ABS/PP indoor & outdoor housings", "Tool-free cartridge latch", 950.0, "[A]"),
    ]


def compute_economics(
    avg_power_saving_W: float,
    operating_hours_yr: float = 1600.0,
    tariff_INR_kWh: float = 8.0,
    retail_markup: float = 1.35,
) -> dict:
    """Calculate BOM cost, estimated retail price, annual savings, and simple payback. [C]"""
    bom = get_vaporcoolx_bom()
    bom_total = sum(item.unit_cost_INR for item in bom)
    retail_price = bom_total * retail_markup
    annual_kwh_saved = (avg_power_saving_W / 1000.0) * operating_hours_yr
    annual_inr_saved = annual_kwh_saved * tariff_INR_kWh
    payback_years = retail_price / annual_inr_saved if annual_inr_saved > 0 else float("inf")
    # India grid emission factor ~0.71 kg CO2/kWh [L] (CEA India)
    annual_co2_kg_saved = annual_kwh_saved * 0.71
    return {
        "bom_total_INR": round(bom_total, 0),
        "estimated_retail_INR": round(retail_price, 0),
        "annual_kWh_saved": round(annual_kwh_saved, 1),
        "annual_INR_saved": round(annual_inr_saved, 0),
        "simple_payback_years": round(payback_years, 2),
        "annual_co2_kg_saved": round(annual_co2_kg_saved, 1),
    }
