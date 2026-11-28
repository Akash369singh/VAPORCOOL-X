# CHANGELOG: VAPORCOOL-X Red-Team Revision

- **v1.0 (`future_cool/`):** Initial concept with isothermal absorber (`24.5 C`), lumped `K_m = 1.6e-6`, `2.2 m2` membrane, `+4.0 K` Tevap lift, and full-condensate C2 assumption (`7.9-8.5%` saving). Preserved unchanged.
- **v2.0 (`VAPORCOOL_X_FINAL_RND/`):**
  - Added 1D (`N=10`) marching absorber & regenerator with closed-loop steady-state solver (`coupled_contactor.py`).
  - Added Bosanquet + Sherwood + Young-Laplace LEP physics (`membrane_physics.py`), increasing membrane area to `4.8 m2`.
  - Enforced First-Law accounting for `Q_abs` and residual-only condensate (`full_system_audit.py`), yielding `4.25-4.50%` net saving.
  - Added 10 independent `pytest` physics tests (`TESTS/test_all_physics.py`).
  - Rebuilt 10-page Round-1 PDF, 30+ Judges' Q&A, Risk Register, and `FINAL_ENGINEERING_VERDICT.md`.
