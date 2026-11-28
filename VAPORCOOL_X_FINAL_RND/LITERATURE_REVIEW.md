# Independent Literature Review (Verified DOIs & Methods)

All sources below were independently verified via web/DOI lookup. Experimental results are explicitly distinguished from numerical simulations and theoretical analyses.

1. **Conde, M. R. (2004).** *Properties of aqueous solutions of lithium and calcium chlorides: formulations for use in air conditioning equipment design.* **International Journal of Thermal Sciences**, 43(4), 367–382. DOI: `10.1016/j.ijthermalsci.2003.09.003`.
   - *Type:* Experimental data correlation.
   - *Finding:* Provides exact polynomial/reduced-temperature ($\theta = T/647.096\text{ K}$) correlations for LiCl-H2O water activity ($\pi_0\dots\pi_9$), density, specific heat, and viscosity up to the crystallization boundary (~45.8 wt% at 25 °C).
2. **NREL / PTFE Membrane Wetting & LEP Theory:** *Multi-hierarchical structured PTFE membranes for liquid desiccant dewatering* (**Journal of Membrane Science**, 2024, DOI: `10.1016/j.memsci.2024.123449`) and *Estimation of liquid entry pressure in hydrophobic membranes* (**J. Membrane Science**, 2018, DOI: `10.1016/j.memsci.2018.01.061`).
   - *Type:* Experimental + Young-Laplace modeling.
   - *Finding:* Liquid Entry Pressure ($\Delta P_{\text{LEP}} = -B \gamma_L \cos\theta / r_{\text{max}}$) governs salt breakthrough; hierarchical PTFE with $d_p \approx 0.22\ \mu\text{m}$ and $\theta \approx 118^\circ$ achieves $\text{LEP} > 150\text{ kPa}$, though surfactant/dust contamination lowers $\theta$ over time.
3. **Internally-Cooled Plate Membrane Absorbers:** *Performance characteristics of a novel internally-cooled plate membrane liquid desiccant air dehumidification system* (**Applied Thermal Engineering**, 2020, DOI: `10.1016/j.applthermaleng.2020.115193`); *IMLDD analytical approach* (**Int. J. Heat and Mass Transfer**, 2018, DOI: `10.1016/j.ijheatmasstransfer.2017.11.144`).
   - *Type:* Experimental + analytical modeling.
   - *Finding:* Removing the heat of absorption ($Q_{\text{abs}}$) internally is essential to prevent solution temperature rise and equilibrium vapor pressure spike; adiabatic absorbers stall at low concentration.
4. **Heat-Pump-Coupled Liquid Desiccant Reviews:** Venegas, T., Qu, M., Wang, L., Liu, X., Gluesenkamp, K. R., & Gao, Z. (2023), **Energy and Buildings**, DOI: `10.1016/j.enbuild.2022.112655`; Elsheniti et al. (2023), **Energy Conversion and Management**, DOI: `10.1016/j.enconman.2023.117508`; Niu, Xiao, & Ma (2012), **Int. J. Refrigeration**, DOI: `10.1016/j.ijrefrig.2011.08.004`.
   - *Type:* Review + simulation/experimental capacity-matching studies.
   - *Finding:* Gas-side boundary-layer resistance dominates overall mass transfer ($>70\%$ of total resistance); capacity matching between evaporator cooling and condenser regeneration heat is critical.
5. **Vacuum Membrane Distillation (VMD) & Electrodialysis (ED):** *LiCl regeneration by membrane distillation* (**Separation and Purification Technology**, 2017, DOI: `10.1016/j.seppur.2016.12.031`); *Solar-assisted heat pump VMD* (**Energy Conversion and Management**, 2024, DOI: `10.1016/j.enconman.2023.118047`); *ED regeneration of LiCl* (**Int. J. Refrigeration**, 2018, DOI: `10.1016/j.ijrefrig.2018.05.016`).
   - *Type:* Experimental & simulated.
   - *Finding:* VMD operates at $\le 40^\circ\text{C}$ thermally, but residential vacuum vapor compression imposes severe electrical penalties; ED achieves COP 1.16–5.0 but has high ion-exchange stack cost.
6. **Condensate-Fed Evaporative Condenser Pre-Cooling (C2):** Sawan, Ghali, & Al-Hindi (2012), **HVAC&R Research**, DOI: `10.1080/10789669.2012.619395`; Ibrahim, Al-Farayedhi, & Gandhidasan (2017), **Applied Thermal Engineering**, DOI: `10.1016/j.applthermaleng.2016.09.042`; Ahmed, Ramana, & Jayakumar (2025), **Scientific Reports**, DOI: `10.1038/s41598-024-82863-0`.
   - *Type:* Experimental on split ACs.
   - *Finding:* Evaporator condensate pre-cooling drops condenser inlet temperature and boosts COP by 3–15% depending on wet-bulb depression, with minimal auxiliary power.
