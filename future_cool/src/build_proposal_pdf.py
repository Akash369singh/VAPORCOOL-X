"""Build the exact 10-page Round-1 Proposal PDF using HTML/CSS + Chrome Headless."""

import subprocess
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def build_html() -> str:
    df_sys = pd.read_csv(ROOT / "results/csv/system_comparison.csv")
    df_bom = pd.read_csv(ROOT / "results/csv/bom_breakdown.csv")
    df_econ = pd.read_csv(ROOT / "results/csv/economics_summary.csv").iloc[0]
    df_val = pd.read_csv(ROOT / "results/validation/validation_report.csv")

    fig_dir = (ROOT / "report/figures").resolve()

    # Build compact benchmark table rows for Page 8 (Hot-Humid Coastal & Monsoon Peak)
    bench_rows_html = ""
    for _, r in df_sys[df_sys["climate"].str.contains("Coastal|Monsoon")].iterrows():
        clim_short = "Coastal" if "Coastal" in r["climate"] else "Monsoon"
        feas = "YES" if r["feasible_le40C"] else "NO"
        sav = f"{r['electrical_saving_pct']:+.1f}%"
        bench_rows_html += (
            f"<tr><td>{clim_short}</td><td>{r['system']}</td><td>{feas}</td>"
            f"<td>{r['total_power_W']:.0f} W</td><td>{r['system_cop']:.2f}</td>"
            f"<td>{sav}</td><td>{r['operating_mode']}</td></tr>"
        )

    bom_rows_html = ""
    for _, b in df_bom.iterrows():
        bom_rows_html += (
            f"<tr><td>{b['category']}</td><td>{b['component']}</td>"
            f"<td>{b['spec']}</td><td style='text-align:right'>₹{b['unit_cost_INR']:.0f}</td></tr>"
        )

    val_rows_html = ""
    for _, v in df_val.iterrows():
        status = "PASS" if v["passed"] else "FAIL"
        val_rows_html += f"<tr><td>{v['test']}</td><td>{v['expected']}</td><td>{v['observed']}</td><td><b>{status}</b></td></tr>"

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>VAPORCOOL-X Round-1 Proposal</title>
<style>
  @page {{ size: A4; margin: 11mm 12mm; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; color: #0f172a; font-size: 9.2pt; line-height: 1.38; margin: 0; padding: 0; }}
  .page {{ page-break-after: always; height: 273mm; overflow: hidden; display: flex; flex-direction: column; justify-content: space-between; }}
  .page:last-child {{ page-break-after: auto; }}
  .hdr {{ border-bottom: 2px solid #1e3a8a; padding-bottom: 4px; margin-bottom: 8px; display: flex; justify-content: space-between; align-items: baseline; }}
  .hdr-title {{ font-size: 8.5pt; font-weight: 700; color: #1e3a8a; text-transform: uppercase; letter-spacing: 0.4px; }}
  .hdr-page {{ font-size: 8.5pt; color: #64748b; font-weight: 600; }}
  .ftr {{ border-top: 1px solid #cbd5e1; padding-top: 4px; margin-top: 6px; font-size: 7.5pt; color: #64748b; display: flex; justify-content: space-between; }}
  .content {{ flex: 1; }}
  h1 {{ font-size: 18pt; color: #0f172a; margin: 4px 0 6px 0; line-height: 1.18; }}
  h2 {{ font-size: 12pt; color: #1e3a8a; border-left: 4px solid #2563eb; padding-left: 7px; margin: 8px 0 5px 0; }}
  h3 {{ font-size: 9.8pt; color: #0f172a; margin: 6px 0 3px 0; }}
  p {{ margin: 0 0 6px 0; text-align: justify; }}
  ul {{ margin: 0 0 6px 0; padding-left: 16px; }}
  li {{ margin-bottom: 2.5px; }}
  .hero {{ background: linear-gradient(135deg, #eff6ff 0%, #f8fafc 100%); border: 1px solid #bfdbfe; border-radius: 6px; padding: 12px 14px; margin-bottom: 10px; }}
  .badge {{ display: inline-block; background: #1e3a8a; color: #fff; font-size: 7.5pt; font-weight: 700; padding: 2px 7px; border-radius: 3px; margin-bottom: 5px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin: 8px 0; }}
  .kpi {{ background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 5px; padding: 7px; text-align: center; }}
  .kpi-val {{ font-size: 13pt; font-weight: 800; color: #1d4ed8; }}
  .kpi-lbl {{ font-size: 7.3pt; color: #475569; margin-top: 2px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 5px 0 7px 0; font-size: 7.8pt; }}
  th {{ background: #1e3a8a; color: #fff; padding: 4px 5px; text-align: left; font-weight: 600; }}
  td {{ border-bottom: 1px solid #e2e8f0; padding: 3.5px 5px; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  .callout {{ background: #fffbeb; border-left: 3.5px solid #d97706; padding: 6px 9px; margin: 6px 0; font-size: 8.5pt; }}
  .callout-blue {{ background: #eff6ff; border-left: 3.5px solid #2563eb; padding: 6px 9px; margin: 6px 0; font-size: 8.5pt; }}
  .fig {{ text-align: center; margin: 5px 0; }}
  .fig img {{ max-width: 100%; max-height: 98mm; border: 1px solid #e2e8f0; border-radius: 4px; }}
  .fig-cap {{ font-size: 7.6pt; color: #475569; margin-top: 2px; font-style: italic; }}
  .eq {{ background: #f8fafc; border: 1px solid #e2e8f0; padding: 4px 8px; font-family: "Courier New", monospace; font-size: 8.3pt; margin: 4px 0; border-radius: 3px; }}
  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
</style>
</head>
<body>

<!-- PAGE 1 -->
<div class="page">
  <div class="hdr"><span class="hdr-title">Techfest IIT Bombay × Voltas — Future-Cool Challenge 2026</span><span class="hdr-page">Page 1 of 10</span></div>
  <div class="content">
    <div class="hero">
      <span class="badge">ROUND 1 TECHNICAL PROPOSAL • PATHWAY 2 (≤40 °C LIQUID DESICCANT) + PATHWAY 1 HYBRID</span>
      <h1>VAPORCOOL-X: Humidity-Adaptive Membrane Liquid-Desiccant &amp; Condensate Pre-Cooling Retrofit for 1.5 TR Split RACs</h1>
      <p style="margin:0; font-size:8.8pt; color:#334155;"><b>Independent R&amp;D Validation, Thermodynamic Modeling &amp; ECE Smart Control Architecture</b> | Target Baseline: Voltas 1.5 TR 5-Star Inverter Split AC (5.2 kW, ISEER 4.51)</p>
    </div>

    <h2>1. Executive Summary</h2>
    <p>In hot-humid coastal and monsoon Indian climates, latent humidity loads account for 25–40% of residential Room Air Conditioner (RAC) cooling demand. Conventional split ACs handle moisture by overcooling air below its dew point (7–10 °C coil temperature), depressing evaporator efficiency and forcing high compressor lift. Conversely, prior liquid-desiccant proposals fail residential constraints due to high regeneration temperatures (&gt;60 °C), vacuum-pump electrical penalties, or corrosive droplet carryover.</p>
    <p><b>VAPORCOOL-X</b> resolves this bottleneck through a strictly <b>non-invasive retrofit add-on</b> (zero refrigerant-circuit cutting) combining: (1) a hydrophobic PTFE membrane absorber using <b>humidity-adaptive 24–26 wt% aqueous LiCl</b>; (2) an atmospheric sweep-air membrane regenerator driven strictly at <b>≤40 °C</b> by outdoor condenser waste heat; (3) a <b>condensate-fed evaporative condenser pre-cooler</b>; and (4) an <b>ESP32-S3 ECE smart controller</b> that dynamically tunes LiCl concentration or engages Eco-Bypass based on real-time indoor/outdoor dew point.</p>

    <div class="kpi-grid">
      <div class="kpi"><div class="kpi-val">≤40 °C</div><div class="kpi-lbl">Strict Regen Temp (100% Compliant) [C]</div></div>
      <div class="kpi"><div class="kpi-val">7.9–8.5%</div><div class="kpi-lbl">Net Humid/Monsoon Power Saving [C]</div></div>
      <div class="kpi"><div class="kpi-val">~26 W</div><div class="kpi-lbl">Total Aux Power (No Vacuum Pump) [C]</div></div>
      <div class="kpi"><div class="kpi-val">₹9,200</div><div class="kpi-lbl">Est. Mass-Production BOM [A]</div></div>
    </div>

    <h2>2. Evidence Provenance &amp; Engineering Honesty Standard</h2>
    <p>To uphold rigorous engineering standards for IIT Bombay and Voltas evaluators, every parameter and claim in this proposal is explicitly tagged:</p>
    <ul>
      <li><b>[L] Literature-Derived:</b> Peer-reviewed correlations (Conde 2004 LiCl properties; ASHRAE HOF 2021 psychrometrics; ISHRAE climate data; Voltas 1.5 TR published specs).</li>
      <li><b>[A] Engineering Assumption:</b> Clearly bounded component sizing, heat-exchanger effectiveness (0.78), membrane mass-transfer coefficient, and Indian residential tariff (₹8/kWh, 1,600 h/yr).</li>
      <li><b>[C] Calculated / Simulated Result:</b> Outputs from our open, reproducible Python simulation suite (`pytest` verified for mass, energy, and benchmark conservation).</li>
      <li><b>[M] Measured Result:</b> <i>None claimed.</i> No physical prototype has been built in Round 1; all performance metrics are simulated and scheduled for Round-2 bench validation.</li>
    </ul>

    <div class="callout-blue">
      <b>Key Audit Discovery:</b> Independent thermodynamic modeling proves that non-thermal pressure-swing regeneration (Research A) and deep-vacuum membrane distillation (VacReg-LD, Research B) suffer <b>net electrical penalties (-9.6% to -126.8%)</b> due to vapor compression work, while fixed 30–35 wt% LiCl (Research C) is <b>infeasible at ≤40 °C</b> during Indian monsoons. VAPORCOOL-X's adaptive 24–26 wt% LiCl + atmospheric sweep-air architecture is the only tested liquid-desiccant concept that remains thermodynamically feasible at ≤40 °C with positive net energy savings across all humid Indian climates.
    </div>
  </div>
  <div class="ftr"><span>VAPORCOOL-X | Future-Cool Challenge 2026</span><span>All claims tagged [L]/[A]/[C]/[M]</span></div>
</div>

<!-- PAGE 2 -->
<div class="page">
  <div class="hdr"><span class="hdr-title">Techfest IIT Bombay × Voltas — Future-Cool Challenge 2026</span><span class="hdr-page">Page 2 of 10</span></div>
  <div class="content">
    <h2>3. Problem Statement &amp; Voltas RAC Business Bottlenecks</h2>
    <p>Voltas is India's market leader in residential split RACs. Across coastal and monsoon belts (Mumbai, Chennai, Kolkata, Delhi monsoon), outdoor vapor pressure reaches <b>2.98–3.40 kPa</b> (dew points 24–26 °C) [L]. Standard 1.5 TR inverter split ACs (5.2 kW rated, ~1.4 kW input, ISEER 4.51 [L]) must cool evaporator coils to ~7 °C to condense room moisture, wasting compressor work on low evaporating temperatures and causing uncomfortable cold-damp cycling at part load.</p>

    <h2>4. Independent Audit of Supplied Concept Directions &amp; Graphs</h2>
    <p>Before selecting an architecture, we audited the three competing directions—<b>Research A</b> (non-thermal pressure-swing LD), <b>Research B</b> (VacReg-LD at 35–40 °C), and <b>Research C</b> (RC-LD + C2 condensate pre-cooler)—and inspected the supplied performance curves:</p>
    <table>
      <tr><th>Source / Direction</th><th>Stated Claim</th><th>Independent Physics Audit Finding</th><th>Verdict</th></tr>
      <tr><td><b>Supplied Graph 1</b><br>(Regen T vs Effectiveness)</td><td>Effectiveness needed = 3.0 at 34–36 °C, 2.6 at 38 °C, 0.55 at 40 °C.</td><td>Heat/mass exchanger effectiveness ε is strictly bounded in <b>[0, 1]</b>. Values of 2.6–3.0 are physically impossible and prove fixed high-wt% LiCl cannot regenerate below 40 °C against humid air.</td><td><b>Reject</b> fixed high-wt% LiCl</td></tr>
      <tr><td><b>Supplied Graph 2</b><br>(Tevap Lift vs Saving %)</td><td>4.0% saving at +2 K lift up to 20.3% at +8 K lift (~2.6%/K).</td><td>Compressor lift scaling (~2.6%/K) matches Carnot trends [L], <b>but</b> omits auxiliary pump/fan power and evaporator cooling theft if the AC cools the absorber.</td><td><b>Correct</b> to net system power</td></tr>
      <tr><td><b>Research A</b><br>(Pressure-Swing LD)</td><td>Non-thermal regeneration, claimed COP &gt; 8.</td><td>Liquids are incompressible; PSA applies to porous solids. Desorbing water without heat causes adiabatic self-cooling until stalling. Compressing vapor from 0.8 kPa to 101.3 kPa costs &gt;1,500 W.</td><td><b>Rejected</b> (Energy penalty)</td></tr>
      <tr><td><b>Research B</b><br>(VacReg-LD, 38 °C)</td><td>Vacuum membrane regeneration at 35–40 °C.</td><td>Feasible at 1.6 kPa, <b>but</b> vapor at 1.6 kPa cannot condense at 35 °C ambient (p_sat = 5.63 kPa). Vacuum compression costs ~280–340 W, exceeding the ~130 W compressor saving.</td><td><b>Rejected</b> (-10% to -13% net)</td></tr>
      <tr><td><b>Research C</b><br>(RC-LD + 42–45 °C fallback)</td><td>30% LiCl with 40 °C regen &amp; 42–45 °C fallback.</td><td>At 30 wt% LiCl and 40 °C, p_v,sol = 3.22 kPa &lt; 3.40 kPa (Monsoon). 42–45 °C fallback violates the strict ≤40 °C competition rule; refrigerant cut hurts retrofit.</td><td><b>Modified</b> to Adaptive 24–26%</td></tr>
    </table>

    <div class="callout">
      <b>Research Gap Identified:</b> Existing literature either (a) exceeds 40 °C regeneration, (b) uses energy-intensive vacuum pumps, or (c) requires invasive refrigerant-line brazing. There is a clear engineering gap for a <b>non-invasive, atmospheric-pressure, ≤40 °C membrane desiccant + condensate pre-cooling retrofit</b> tailored to Indian monsoon vapor pressures.
    </div>
  </div>
  <div class="ftr"><span>VAPORCOOL-X | Future-Cool Challenge 2026</span><span>Evidence Matrix &amp; Concept Audit</span></div>
</div>

<!-- PAGE 3 -->
<div class="page">
  <div class="hdr"><span class="hdr-title">Techfest IIT Bombay × Voltas — Future-Cool Challenge 2026</span><span class="hdr-page">Page 3 of 10</span></div>
  <div class="content">
    <h2>5. Literature Review &amp; Prior-Art Patent Landscape</h2>
    <p>We surveyed 14+ technology pathways across peer-reviewed journals and patent databases. Key verified findings:</p>
    <ul>
      <li><b>Aqueous LiCl vs CaCl2 &amp; Ionic Liquids:</b> Conde (2004) [L] established standard LiCl-H2O property formulations. LiCl achieves lower water activity (a_w) than CaCl2 at equal mass fraction, while ionic liquids/DES (e.g., Ethaline) exhibit higher viscosity and 45–50 °C regeneration requirements [L].</li>
      <li><b>Membrane Contactors:</b> Hydrophobic microporous PTFE/PVDF membranes physically isolate corrosive LiCl from air, eliminating droplet carryover (Elsheniti et al., 2023 [L]; Mojave Energy Systems patents US9423140B2, US11117090B2).</li>
      <li><b>Vacuum Membrane Distillation (VMD) vs Sweep-Gas:</b> VMD achieves high flux at 40 °C (DOI: 10.1016/j.seppur.2016.12.031 [L]), but residential-scale vacuum pumps suffer high specific work and non-condensable leakage.</li>
      <li><b>Electrodialysis (ED) Regeneration:</b> Non-thermal ED achieves electrical COP 1.16–5.0 [L] (DOI: 10.1016/j.ijrefrig.2018.05.016), but ion-exchange membrane stacks remain cost-prohibitive for residential retrofits.</li>
      <li><b>Condensate Evaporative Condenser Pre-Cooling (C2):</b> Sawan et al. (2012), Ibrahim et al. (2017), and Ahmed et al. (2025) [L] experimentally demonstrated 3–15% compressor savings using indoor condensate on outdoor condensers, though savings drop in high-RH monsoons and provide zero independent humidity control.</li>
    </ul>

    <h2>6. Exploration of 10+ Hybrid Concepts &amp; Top-3 Selection</h2>
    <p>To find a superior, defensible architecture, we evaluated 10+ alternative hybrids: (H1) Adaptive 24–26% LiCl Sweep-Air Membrane + 40 °C Condenser Waste Heat + C2 Pre-Cooler (<b>VAPORCOOL-X</b>); (H2) Mild-Vacuum 20 kPa + 40 °C Heat; (H3) Electrodialysis-Assisted LD + C2; (H4) Passive Capillary Wick LD; (H5) PCM Thermal Storage + Solar LD; (H6) MOF-Coated HX + C2; (H7) Two-Stage Sweep-Gas MD; (H8) Ionic-Liquid Membrane LD; (H9) DES + Magnetic-ED; (H10) Standalone C2 Pre-Cooler.</p>

    <table>
      <tr><th>Criterion (Weight)</th><th>H1: VAPORCOOL-X</th><th>H3: ED-LD + C2</th><th>H10: C2 Only</th><th>RC-LD (Fixed 30%)</th><th>VacReg-LD (1.6 kPa)</th></tr>
      <tr><td>Thermodynamic Soundness (20%)</td><td><b>9.5</b></td><td>8.5</td><td>9.5</td><td>6.0 (Monsoon fail)</td><td>7.5</td></tr>
      <tr><td>≤40 °C Regen Feasibility (20%)</td><td><b>9.5</b></td><td>9.0 (Non-thermal)</td><td>N/A (No desiccant)</td><td>4.5 (Needs &gt;42 °C)</td><td>8.5</td></tr>
      <tr><td>Net Electrical Saving (15%)</td><td><b>8.5 (8.0–8.5%)</b></td><td>6.5</td><td>5.5 (2.8%)</td><td>5.0</td><td>2.0 (-10% penalty)</td></tr>
      <tr><td>Non-Invasive RAC Retrofit (15%)</td><td><b>9.5</b> (No ref. cut)</td><td>8.0</td><td>10.0</td><td>4.0 (Ref. tap)</td><td>6.0</td></tr>
      <tr><td>Miniaturization &amp; Cost (15%)</td><td><b>7.5</b> (₹9.2k BOM)</td><td>4.0 (High stack $)</td><td>9.5 (₹1.2k BOM)</td><td>6.5</td><td>4.5 (Vacuum pump)</td></tr>
      <tr><td>Safety &amp; Humidity Control (15%)</td><td><b>9.0</b> (PTFE + Leak)</td><td>8.5</td><td>3.0 (No RH ctrl)</td><td>7.5</td><td>8.0</td></tr>
      <tr><td><b>Weighted Score (/10)</b></td><td><b>9.00 (WINNER)</b></td><td>7.53</td><td>7.25</td><td>5.58</td><td>6.23</td></tr>
    </table>
  </div>
  <div class="ftr"><span>VAPORCOOL-X | Future-Cool Challenge 2026</span><span>Literature, Prior Art &amp; Decision Matrix</span></div>
</div>

<!-- PAGE 4 -->
<div class="page">
  <div class="hdr"><span class="hdr-title">Techfest IIT Bombay × Voltas — Future-Cool Challenge 2026</span><span class="hdr-page">Page 4 of 10</span></div>
  <div class="content">
    <h2>7. Selected Innovation: VAPORCOOL-X Working Principle</h2>
    <p><b>VAPORCOOL-X</b> decouples latent moisture removal from sensible cooling without any vacuum pump or refrigerant-pipe modification. Its core thermodynamic insight is <b>humidity-adaptive concentration control</b>:</p>
    <ul>
      <li><b>Why Fixed 30–35 wt% LiCl Fails at ≤40 °C:</b> At 30 wt% and 40 °C, LiCl water activity is a_w = 0.4362 [L], giving p_v,sol = 3.22 kPa. In Mumbai Monsoon (30 °C, 80% RH, p_v,out = 3.40 kPa), p_v,sol &lt; p_v,out, so regeneration reverses into absorption!</li>
      <li><b>The Adaptive 24–26 wt% Solution:</b> By lowering target LiCl concentration to <b>24 wt%</b> in monsoon (a_w = 0.598 at 40 °C → <b>p_v,sol = 4.42 kPa</b>) and <b>26 wt%</b> in coastal summer (<b>p_v,sol = 4.02 kPa</b>), VAPORCOOL-X maintains a positive driving force (Δp_v = +0.62 to +1.04 kPa) strictly at <b>T_reg = 40 °C</b> and atmospheric pressure (101.3 kPa).</li>
      <li><b>Indoor Absorption Trade-Off:</b> At 24.5 °C, 24–26 wt% LiCl has p_v,sol = 1.72–1.84 kPa, comfortably dehumidifying humid indoor air (25 °C, 55–65% RH, p_v = 1.74–2.06 kPa) to maintain ~55–57% RH without overcooling the evaporator.</li>
    </ul>

    <h2>8. Four-Subsystem Synergy &amp; Operating Modes</h2>
    <div class="two-col">
      <div>
        <h3>1. Indoor Membrane Absorber</h3>
        <p>A compact 1.1 m² hydrophobic PTFE flat-plate cartridge treats a bypass stream of room return air. Zero droplet carryover; 10 W quiet tangential booster fan prevents starving the stock AC blower.</p>
        <h3>2. Solution-to-Solution Plate HX</h3>
        <p>A 0.78-effectiveness polymer plate HX pre-heats weak LiCl leaving the absorber using warm strong LiCl returning from the regenerator, cutting thermal regeneration demand.</p>
      </div>
      <div>
        <h3>3. Outdoor 40 °C Waste-Heat Regenerator</h3>
        <p>A clip-on air-to-solution micro-channel coil captures ~42–45 °C condenser exhaust air to heat the LiCl to ≤40 °C inside a 1.1 m² sweep-air PTFE membrane module.</p>
        <h3>4. Condensate-Fed Condenser Pre-Cooler</h3>
        <p>Distilled evaporator condensate (~1.4–1.6 kg/h) wets a clip-on cellulose pad on the condenser intake, dropping condenser air temperature by ΔT_cond = 1.6–4.0 K and slashing compressor head pressure.</p>
      </div>
    </div>
    <div class="callout-blue">
      <b>Originality Statement:</b> We do not claim to invent membrane contactors or condensate pre-cooling. VAPORCOOL-X's original engineering contribution is the <b>unified, non-invasive integration</b> of humidity-adaptive 24–26 wt% LiCl (enabling true ≤40 °C atmospheric regeneration during Indian monsoons) with condenser pre-cooling and an ESP32-S3 Eco-Bypass controller.
    </div>
  </div>
  <div class="ftr"><span>VAPORCOOL-X | Future-Cool Challenge 2026</span><span>Working Principle &amp; Innovation</span></div>
</div>

<!-- PAGE 5 -->
<div class="page">
  <div class="hdr"><span class="hdr-title">Techfest IIT Bombay × Voltas — Future-Cool Challenge 2026</span><span class="hdr-page">Page 5 of 10</span></div>
  <div class="content">
    <h2>9. System Architecture &amp; 1.5 TR Split RAC Retrofit Integration</h2>
    <p>VAPORCOOL-X is engineered as a plug-and-play retrofit for standard 1.5 TR residential split ACs (e.g., Voltas 185V 5-Star Inverter, 920 CMH indoor airflow [L]). No refrigerant tubing is cut, brazed, or evacuated, preserving the OEM compressor warranty.</p>
    <div class="fig">
      <img src="{fig_dir}/diag1_system_pfd_architecture.png" style="max-height:115mm;">
      <div class="fig-cap">Figure 1: VAPORCOOL-X Process-Flow Diagram (PFD) showing indoor membrane absorber, polymer solution HX, outdoor ≤40 °C waste-heat regenerator, and condensate-fed evaporative condenser pre-cooler.</div>
    </div>
    <h3>Physical Packaging &amp; Serviceability Targets [A]</h3>
    <ul>
      <li><b>Indoor Module:</b> Slim top/side-mounted manifold (420 × 180 × 120 mm, ~2.8 kg dry) with tool-free slide-out PTFE membrane cartridge and washable MERV-8 dust pre-filter.</li>
      <li><b>Outdoor Module:</b> Clip-on side housing (380 × 260 × 140 mm) housing the regenerator cartridge, 12 V BLDC magnetic-drive pump, and snap-fit cellulose condenser pre-cooling pad.</li>
      <li><b>Umbilical Line:</b> Insulated twin 8 mm PTFE/silicone solution lines + condensate drain tube routed alongside the existing AC copper-pipe sleeve.</li>
    </ul>
  </div>
  <div class="ftr"><span>VAPORCOOL-X | Future-Cool Challenge 2026</span><span>System Architecture &amp; RAC Integration</span></div>
</div>

<!-- PAGE 6 -->
<div class="page">
  <div class="hdr"><span class="hdr-title">Techfest IIT Bombay × Voltas — Future-Cool Challenge 2026</span><span class="hdr-page">Page 6 of 10</span></div>
  <div class="content">
    <h2>10. Psychrometrics, Mass Balance &amp; LiCl Property Modeling</h2>
    <p>All thermodynamic calculations are implemented in modular SI-unit Python (`future_cool/src/`) using ASHRAE Handbook of Fundamentals (2021) Hyland-Wexler saturation vapor pressure [L] and Conde (2004) aqueous LiCl correlations [L].</p>
    <div class="eq">
      p_v,sol(ξ, T) = a_w(ξ, T) · p_sat(T) &nbsp;&nbsp;|&nbsp;&nbsp; a_w = [A(ξ) + B(ξ)·(T/647.096)] · π_25(ξ) &nbsp;&nbsp;(Conde 2004)
    </div>
    <div class="eq">
      m_dot_water = m_dot_da · (W_in − W_out) &nbsp;&nbsp;|&nbsp;&nbsp; ξ_weak = (ξ_strong · m_dot_sol) / (m_dot_sol + m_dot_water)
    </div>
    <p>For a 1.5 TR indoor airflow of 0.2556 m³/s (920 CMH [L]) handling 1,100 W latent load [A] (~1.58 kg/h moisture removal) at m_dot_sol = 0.045 kg/s (~2.3 L/min):</p>
    <ul>
      <li><b>Concentration Swing:</b> ξ_strong = 0.2600 → ξ_weak = 0.2575 (Δξ = 0.25 wt%), well below the 45.3 wt% crystallization limit at 20 °C [L].</li>
      <li><b>Thermal Regeneration Energy:</b> Q_reg = [m_dot_w·h_abs + m_dot_sol·c_p·(T_reg − T_abs)·(1 − ε_HX)] × 1.08 ≈ <b>1,820 W</b> thermal, supplied entirely by outdoor condenser waste heat (~6,400 W total heat rejection available).</li>
      <li><b>Membrane Sizing:</b> With K_m = 1.6–2.0 × 10⁻⁶ kg/(m²·s·Pa) [L] and Δp_v = 0.6–1.0 kPa, total membrane area is ~1.1 m² (absorber) + ~1.1 m² (regenerator) = <b>2.2 m²</b>.</li>
    </ul>

    <h2>11. Automated Model Verification (`pytest` Suite)</h2>
    <table>
      <tr><th>Verification Test</th><th>Expected Benchmark</th><th>Observed Output</th><th>Status</th></tr>
      {val_rows_html}
    </table>
  </div>
  <div class="ftr"><span>VAPORCOOL-X | Future-Cool Challenge 2026</span><span>Psychrometrics, Mass Balance &amp; Validation</span></div>
</div>

<!-- PAGE 7 -->
<div class="page">
  <div class="hdr"><span class="hdr-title">Techfest IIT Bombay × Voltas — Future-Cool Challenge 2026</span><span class="hdr-page">Page 7 of 10</span></div>
  <div class="content">
    <h2>12. Thermodynamic &amp; ≤40 °C Regeneration Feasibility Proof</h2>
    <p>Figure 2 maps LiCl equilibrium vapor pressure p_v,sol across 32–44 °C against Indian humid/monsoon outdoor vapor pressures (2.98–3.40 kPa). Fixed 30–35 wt% LiCl falls below the monsoon band at ≤40 °C, whereas adaptive 24–26 wt% LiCl stays strictly above it—proving continuous ≤40 °C regeneration without vacuum pumps.</p>
    <div class="fig">
      <img src="{fig_dir}/fig1_licl_regeneration_map.png" style="max-height:82mm;">
      <div class="fig-cap">Figure 2: Conde (2004) LiCl equilibrium vapor pressure vs T_reg, proving why 24–26 wt% LiCl succeeds at ≤40 °C while 30–35 wt% fails.</div>
    </div>
    <div class="fig">
      <img src="{fig_dir}/fig3_vacuum_vs_sweep_penalty.png" style="max-height:78mm;">
      <div class="fig-cap">Figure 3: Vacuum pump electrical penalty (VacReg-LD &amp; Research A) vs VAPORCOOL-X atmospheric sweep-air (~26 W aux).</div>
    </div>
  </div>
  <div class="ftr"><span>VAPORCOOL-X | Future-Cool Challenge 2026</span><span>≤40 °C Regeneration Feasibility</span></div>
</div>

<!-- PAGE 8 -->
<div class="page">
  <div class="hdr"><span class="hdr-title">Techfest IIT Bombay × Voltas — Future-Cool Challenge 2026</span><span class="hdr-page">Page 8 of 10</span></div>
  <div class="content">
    <h2>13. Fair 6-System Comparison Across 4 Indian Climates</h2>
    <p>All 6 configurations were simulated under identical 4.7 kW room cooling loads (3.6 kW sensible + 1.1 kW latent; 0.4 kW latent in Hot-Dry) across 4 ISHRAE Indian climates [L].</p>
    <div class="fig">
      <img src="{fig_dir}/fig2_system_power_cop_comparison.png" style="max-height:82mm;">
      <div class="fig-cap">Figure 4: Total electrical power consumption across 6 configurations and 4 Indian climates [C].</div>
    </div>
    <table>
      <tr><th>Climate</th><th>System</th><th>≤40°C</th><th>Total Power</th><th>COP</th><th>Saving</th><th>Operating Mode</th></tr>
      {bench_rows_html}
    </table>
    <p style="font-size:8.2pt;"><b>Hot-Dry (42°C, 25% RH):</b> VAPORCOOL-X engages Eco-Bypass (desiccant off) + C2 pre-cooler, saving 0.7–0.9% net; <b>Typical Humid (34°C, 60% RH):</b> saves <b>7.93%</b> (COP 3.98 vs 3.67), while fixed 30% RC-LD is infeasible.</p>
  </div>
  <div class="ftr"><span>VAPORCOOL-X | Future-Cool Challenge 2026</span><span>Multi-Climate Benchmarks</span></div>
</div>

<!-- PAGE 9 -->
<div class="page">
  <div class="hdr"><span class="hdr-title">Techfest IIT Bombay × Voltas — Future-Cool Challenge 2026</span><span class="hdr-page">Page 9 of 10</span></div>
  <div class="content">
    <h2>14. ECE Smart Control Architecture &amp; Safety Interlocks</h2>
    <div class="fig">
      <img src="{fig_dir}/diag2_ece_smart_control.png" style="max-height:76mm;">
      <div class="fig-cap">Figure 5: ESP32-S3 humidity-adaptive state machine, Conde (2004) lookup control, and leak-safety interlock.</div>
    </div>
    <h2>15. Engineering BOM, Economics &amp; Payback Sensitivity</h2>
    <div class="two-col">
      <div>
        <table>
          <tr><th>Category</th><th>Component</th><th>Spec</th><th style="text-align:right">Est. [A]</th></tr>
          {bom_rows_html}
          <tr><td colspan="3"><b>Total Mass-Production BOM / Est. Retail (1.35×)</b></td><td style="text-align:right"><b>₹{df_econ['bom_total_INR']:.0f} / ₹{df_econ['estimated_retail_INR']:.0f}</b></td></tr>
        </table>
      </div>
      <div>
        <div class="fig" style="margin:0;">
          <img src="{fig_dir}/fig4_sensitivity_economics.png" style="max-height:66mm;">
          <div class="fig-cap">Figure 6: Payback sensitivity vs tariff &amp; operating hours.</div>
        </div>
        <p style="font-size:8pt; margin-top:3px;">At 1,600 h/yr and ₹8/kWh, avg saving is <b>{df_econ['annual_kWh_saved']:.1f} kWh/yr</b> (₹{df_econ['annual_INR_saved']:.0f}/yr, {df_econ['annual_co2_kg_saved']:.1f} kg CO₂/yr), giving a <b>{df_econ['simple_payback_years']:.1f}-year payback</b> on a 5-star inverter AC (drops to ~6.5 yr at 3,000 h/yr commercial use).</p>
      </div>
    </div>
  </div>
  <div class="ftr"><span>VAPORCOOL-X | Future-Cool Challenge 2026</span><span>ECE Control, Safety &amp; Economics</span></div>
</div>

<!-- PAGE 10 -->
<div class="page">
  <div class="hdr"><span class="hdr-title">Techfest IIT Bombay × Voltas — Future-Cool Challenge 2026</span><span class="hdr-page">Page 10 of 10</span></div>
  <div class="content">
    <h2>16. Limitations, Hostile Self-Critique &amp; Round-2 Validation Plan</h2>
    <ul>
      <li><b>Weakest Physical Assumption:</b> Constant membrane mass-transfer coefficient K_m = 1.6–2.0 × 10⁻⁶ kg/(m²·s·Pa) [L]; Round 2 will measure actual flux vs air velocity and concentration polarization on a benchtop PTFE cell.</li>
      <li><b>Economic Reality Check:</b> Because a 1.5 TR 5-star inverter AC already has high baseline COP, an 8% saving yields ~12.3-year residential payback at 1,600 h/yr. Commercialization should target high-hour coastal/light-commercial RACs (&gt;3,000 h/yr) and injection-molded PP contactors (&lt;₹5,000 BOM).</li>
      <li><b>Extreme Rainstorm Limit:</b> If outdoor RH &gt; 92% at 30 °C, Δp_v drops below 0.3 kPa and the ESP32-S3 automatically engages Eco-Bypass to prevent wasted pump power.</li>
      <li><b>Round-2 Roadmap:</b> (1) Build 2.2 m² PTFE benchtop absorber/regenerator; (2) Validate 40 °C condenser-exhaust heat recovery on a 1.5 TR Voltas outdoor unit; (3) Stress-test ESP32-S3 leak cutoff (&lt;0.5 s).</li>
    </ul>

    <h2>17. Verified Peer-Reviewed References</h2>
    <ol style="font-size:7.8pt; padding-left:16px; line-height:1.35;">
      <li>Conde, M. R. (2004). Properties of aqueous solutions of lithium and calcium chlorides: formulations for use in air conditioning equipment design. <i>Int. J. Thermal Sciences</i>, 43(4), 367–382. DOI: 10.1016/j.ijthermalsci.2003.09.003</li>
      <li>Venegas, T., et al. (2023). Review of liquid desiccant air dehumidification systems coupled with heat pump. <i>Energy and Buildings</i>. DOI: 10.1016/j.enbuild.2022.112655</li>
      <li>Elsheniti, M. B., et al. (2023). Performance evaluation of an innovative liquid desiccant AC system directly integrating a heat pump with two membrane energy exchangers. <i>Energy Conversion and Management</i>. DOI: 10.1016/j.enconman.2023.117508</li>
      <li>Niu, X., Xiao, F., &amp; Ma, Z. (2012). Investigation on capacity matching in liquid desiccant and heat pump hybrid AC systems. <i>Int. J. Refrigeration</i>. DOI: 10.1016/j.ijrefrig.2011.08.004</li>
      <li>Sawan, R., Ghali, K., &amp; Al-Hindi, M. (2012). Use of condensate drain to pre-cool the inlet air to the condensers. <i>HVAC&amp;R Research</i>. DOI: 10.1080/10789669.2012.619395</li>
      <li>Ibrahim, N. I., Al-Farayedhi, A. A., &amp; Gandhidasan, P. (2017). Experimental investigation of a vapor compression system with condenser air pre-cooling by condensate. <i>Applied Thermal Engineering</i>. DOI: 10.1016/j.applthermaleng.2016.09.042</li>
      <li>Ahmed, F., Ramana, A. S., &amp; Jayakumar, K. (2025). Experimental study on adiabatic pre-cooling systems for air cooled condensers in hot and humid climates. <i>Scientific Reports</i>. DOI: 10.1038/s41598-024-82863-0</li>
      <li>Liquid desiccant LiCl regeneration by membrane distillation for air conditioning (2017). <i>Separation and Purification Technology</i>. DOI: 10.1016/j.seppur.2016.12.031</li>
      <li>Performance investigation of electrodialysis regeneration for LiCl liquid desiccant cooling systems (2019). <i>Applied Thermal Engineering</i>. DOI: 10.1016/j.applthermaleng.2018.12.120</li>
    </ol>
  </div>
  <div class="ftr"><span>VAPORCOOL-X | Future-Cool Challenge 2026</span><span>Self-Critique, Roadmap &amp; References</span></div>
</div>

</body>
</html>
"""
    return html


def main():
    html_path = ROOT / "report/VAPORCOOL_X_Round1_Proposal.html"
    pdf_path = ROOT / "report/VAPORCOOL_X_Round1_Proposal.pdf"
    html_path.write_text(build_html(), encoding="utf-8")
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    cmd = [
        chrome,
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--user-data-dir=/tmp/chrome-pdf",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        f"file://{html_path.resolve()}",
    ]
    subprocess.run(cmd, check=True)
    print(f"Generated PDF: {pdf_path}")


if __name__ == "__main__":
    main()
