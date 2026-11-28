# 30 Difficult Judges' Questions & Honest, Evidence-Based Answers (IIT Bombay × Voltas)

1. **Why did your Red-Team Audit reject the original uncooled 24–26 wt% LiCl concept?**
   Because $Q_{\text{abs}}$ (~1,100 W) heats an uncooled solution by +8 K, raising $p_{v,\text{sol}}$ above indoor air $p_v$ (1.74 kPa at 25 °C, 55% RH), stalling absorption. Cooling the absorber to 20.5 °C and shifting steady-state LiCl to 26.7–28.0 wt% fixes this.
2. **Why does 26.7–28.0 wt% LiCl absorb enough moisture indoors?**
   At 20.5 °C, 27.5 wt% LiCl has $p_{v,\text{sol}} = 1.18\text{ kPa} < 1.74\text{ kPa}$ ($\Delta p_v = 0.56\text{ kPa}$), removing 0.74–0.86 kg/h (~50% of room latent load) with a 2.4 m² absorber.
3. **How is regeneration sustained at $\le 40^\circ\text{C}$ during Monsoon Peak?**
   At 40 °C, 26.7 wt% LiCl has $p_{v,\text{sol}} = 3.89\text{ kPa} > 3.40\text{ kPa}$ (30 °C, 80% RH Monsoon). Closed-loop `brentq` solver confirms $\dot{m}_{\text{abs}} = \dot{m}_{\text{reg}} = 0.739\text{ kg/h}$.
4. **Can outdoor condenser exhaust air alone heat the solution to 40 °C?**
   **No** in Monsoon (30 °C ambient $\rightarrow$ 37–39 °C exhaust air). We must use a **non-invasive clip-on aluminum thermal saddle** on the condenser return bends (45–48 °C wall) to reach 39.5–40.0 °C without cutting refrigerant lines.
5. **Is the originally proposed 2.2 m² membrane area adequate?**
   **No.** Bosanquet + laminar Sherwood modeling shows $K_{\text{ov}} \approx 1.3\text{–}3.0\times 10^{-7}\text{ kg/(m}^2\cdot\text{s}\cdot\text{Pa)}$ (74% gas-side resistance), requiring **4.8 m² total** (2.4 m² absorber + 2.4 m² regenerator) for ~0.8 kg/h.
6. **How is salt carryover prevented, and can you guarantee zero leakage?**
   0.22 µm hydrophobic PTFE gives Young-Laplace $\text{LEP} \approx 198\text{ kPa}$ (16.5× safety factor at 12 kPa pump head). **We do not claim absolute zero leakage**; a dual-wall drip tray with leak strip shuts off the pump in `<0.5 s`.
7. **What happens during peak monsoon (>90% RH)?**
   ESP32-S3 State 4/6 detects $\Delta p_v < 200\text{ Pa}$ and engages **Eco-Bypass**, shutting off the desiccant pump/fans (0 W wasted).
8. **What happens during hot-dry weather (42 °C, 25% RH)?**
   ESP32-S3 State 5 bypasses the desiccant loop and runs **Condensate Pre-Cooling (C2)** only (+0.71% net saving).
9. **What is the actual net electrical saving?**
   Honest First-Law accounting (+2.5 K $T_{\text{evap}}$ lift = 6.5% compressor saving, + residual condensate C2, minus 42 W aux power) yields **4.25–4.50%** (~44–60 W) in humid/monsoon climates—NOT 8–20%.
10. **Why not use all 1.58 kg/h condensate in the pre-cooler?**
    If the desiccant removes 0.80 kg/h, the indoor evaporator only condenses the remaining **0.78 kg/h**. Using 1.58 kg/h would be phantom condensate.
11. **Does the internally cooled absorber steal evaporator cooling capacity?**
    **Yes**, 435–509 W of $Q_{\text{abs}}$ is rejected to the indoor cooling sink, which is why the net gain is strictly from the **+2.5 K evaporating temperature lift** (not "free" latent removal).
12. **What happens if the solution pump fails?**
    Hall-effect flow sensor triggers State 8 (Fault Shutdown), closes the bypass damper, and reverts the split AC to normal operation with zero loss of sensible cooling.
13. **What happens if the membrane wets?**
    Conductivity/leak strip in the air-side drip tray trips State 8 immediately and logs the fault in LittleFS.
14. **Is the design affordable for a 1.5 TR residential AC?**
    **No, honestly.** At ₹13,905 estimated retail and ₹600/yr maintenance vs ₹563/yr gross savings (1,600 h/yr, ₹8/kWh), residential payback is **infinite** (maintenance > savings). It is only viable for **commercial/DOAS >3,000 h/yr** or high-latent fresh-air units.
15. **Why is C2 (Condensate Pre-Cooler Only) better for residential ROI?**
    C2 saves 2.8–2.9% (~33–38 W) at ~₹1,200 BOM with no LiCl or membranes.
16. **Why did Research A (Pressure-Swing) fail?**
    Compressing vapor from 0.8 kPa to 101.3 kPa costs >1,500 W (-37% to -127% net energy penalty).
17. **Why did Research B (VacReg-LD) fail?**
    Compressing vapor from 1.6 kPa to a 35 °C condenser (5.63 kPa) costs ~290 W, exceeding the ~100 W compressor saving (-16.6% to -19.8% net).
18. **How is LiCl concentration measured?**
    Temperature-compensated electrical conductivity (EC) probe mapped to Conde (2004) lookup curves (±1 wt% accuracy; requires annual 2-point calibration).
19. **Does this use AI?**
    **No.** It uses a deterministic 9-state Finite-State Machine (FSM) with psychrometric thresholds—no AI claims are made.
20. **What is the air-side pressure drop?**
    ~9.2 Pa in 4 mm channels; ~22 Pa in 2.2 mm channels, handled by a 10 W tangential booster fan.
21. **How is LiCl corrosion prevented?**
    Zero metallic wetted parts: PP/PVDF membrane frames, polymer plate HX, magnetic-drive PP pump, silicone/PTFE tubing.
22. **What is the solution inventory?**
    ~3.0 L of 27–28 wt% LiCl (~0.95 kg dry LiCl).
23. **Can LiCl crystallize in winter?**
    At 27–28 wt%, crystallization only occurs below -15 °C; safe across all Indian climates.
24. **How often must membranes be replaced?**
    Every 2–3 years (`[A]`), costing ~₹1,500–2,000 per cartridge set.
25. **What is the single most uncertain parameter?**
    Long-term $K_{\text{ov}}$ degradation due to indoor dust/bio-fouling and thermal contact resistance of the clip-on condenser-tube saddle.
26. **How would you test the condenser-tube saddle?**
    Instrument a 1.5 TR Voltas outdoor unit with K-type thermocouples on condenser return bends and measure solution $\Delta T$ vs refrigerant discharge pressure.
27. **Why not use CaCl2 instead of LiCl?**
    $\text{CaCl}_2$ has higher $a_w$ at equal wt% and crystallizes earlier (~30 wt% at 0 °C), narrowing the operating window.
28. **Why not use Electrodialysis (ED)?**
    Ion-exchange membrane stacks cost 3–5× more than PTFE contactors and consume ~150–250 W electrical power.
29. **What has actually been measured experimentally?**
    **Nothing (`[M] = 0`).** All performance figures are simulated `[C]` using verified `[L]` correlations and `[A]` component parameters.
30. **Is VAPORCOOL-X v2 ready for Round-1 submission?**
    **Yes**, as a rigorously audited, physically honest engineering study that identifies both the exact $\le 40^\circ\text{C}$ thermodynamic window and the commercial/residential economic boundary.
