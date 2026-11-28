# VAPORCOOL-X: Techfest IIT Bombay × Voltas Future-Cool Challenge 2026

Autonomous R&D thermodynamic modeling, engineering validation, concept comparison, and Round-1 technical proposal generation for a miniaturized, retrofit liquid-desiccant & condensate-assisted cooling/dehumidification add-on for 1.5 TR residential split air conditioners.

## Project Structure
- `config/inputs.yaml`: All baseline AC, climate, desiccant, membrane, and economic parameters with `[A]`/`[L]`/`[C]`/`[M]` provenance tags.
- `src/`: Modular SI-unit Python simulation package:
  - `psychrometrics.py`: ASHRAE HOF / IAPWS-95 saturation vapor pressure, humidity ratio, enthalpy, dew point, wet-bulb.
  - `desiccant_properties.py`: Conde (2004) aqueous LiCl water activity, vapor pressure, density, specific heat, differential enthalpy of absorption, crystallization limit.
  - `membrane_model.py`: Hollow-fiber / flat-sheet hydrophobic PTFE membrane mass-transfer & air-side pressure-drop model.
  - `vacuum_model.py`: Vacuum pump isentropic/polytropic work, volumetric flow, and condenser feasibility check (for Concepts A & B).
  - `absorber_model.py`: Indoor membrane absorber mass & energy balance.
  - `regenerator_model.py`: Low-temperature ($\le 40^\circ\text{C}$) thermal/membrane/vacuum regenerator models.
  - `condenser_model.py`: Outdoor condenser heat rejection, evaporating-temperature lift compressor savings, and condensate-fed evaporative pre-cooling.
  - `system_energy.py`: Full system integration for 6 configurations across 4 Indian climate scenarios.
  - `economics.py`: Component-level BOM, annual energy consumption, tariff savings, and payback.
  - `validation.py`: Independent conservation, benchmark, and limiting-case verification suite.
  - `main.py`: Reproducible runner generating all CSVs, figures, and validation reports.
- `tests/`: Automated `pytest` verification suite.
- `results/`: Generated CSV tables, engineering plots, and validation logs.
- `report/`: System architecture diagrams and final max 10-page Round-1 PDF proposal.
