# Engineering Risk & Uncertainty Register

| ID | Risk Description | Severity | Likelihood | Mitigation / Design Correction |
| :--- | :--- | :--- | :--- | :--- |
| **R1** | **Economic Unviability on 1.5 TR 5-Star Residential AC:** Net saving of ~44 W (4.25–4.50%) yields ₹563/yr gross vs ₹600/yr maintenance (`payback = inf` at 1,600 h/yr). | **Critical** | **High** | Target high-latent commercial/DOAS RACs (>3,000 h/yr) or deploy **C2 Pre-Cooler** alone for residential ROI. |
| **R2** | **Membrane Fouling & Pore Wetting:** Dust/surfactants reduce PTFE contact angle $\theta$ below $90^\circ$, causing LiCl breakthrough. | **High** | **Medium** | Washable MERV-8 pre-filter; pump head capped <12 kPa (16.5× LEP margin); dual-wall leak tray + `<0.5 s` cutoff. |
| **R3** | **Condenser-Tube Saddle Thermal Contact Resistance:** Exhaust air at 37–39 °C in Monsoon cannot heat solution to 40 °C; requires direct tube-wall saddle (45–48 °C). | **High** | **Medium** | Use high-conductivity thermal paste + spring-loaded aluminum saddle on condenser return bends (no pipe cut). |
| **R4** | **Gas-Side Mass-Transfer Dominance (74% Resistance):** Requires 4.8 m² total PTFE membrane (2.4 m² each), increasing cartridge size and BOM (₹3,200 mass-prod). | **Medium** | **High** | Use 2.2 mm corrugated air spacers to enhance Sherwood number without excessive $\Delta P$. |
| **R5** | **Extreme Monsoon Stalling (RH > 90%):** Outdoor $p_v$ approaches $p_{v,\text{sol}}(40^\circ\text{C})$, stopping regeneration. | **Medium** | **Medium** | ESP32-S3 State 4/6 detects $\Delta p_v < 200\text{ Pa}$ and engages **Eco-Bypass** (0 W desiccant power). |
