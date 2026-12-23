"""How the mid-fill pressure peak scales with the receiver wall (Figure 9).

1. Peak pressure against wall mass per unit volume, equilibrium model and
   closed-form estimate (processes.peak_pressure_estimate).
2. Break-even wall mass: heaviest wall that needs no chilldown on the path
   criterion, starting at 290 K.
3. Break-even stress. A thin spherical shell holding p_max at stress s has
   M_w / V = 1.5 rho_w p_max / s. The stress at which that equals the
   break-even wall mass says how close to an ideal membrane the wall must be.

Run from repo root:  python scripts/run_peak_scaling.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from cryotransfer import processes as P                       # noqa: E402
from cryotransfer.thermo import Fluid, Tank, initial_state    # noqa: E402

P_SUPPLY, SUBCOOL, P_VENT, TARGET, T0 = 400e3, 5.0, 50e3, 0.95, 290.0
FLUIDS = {"Oxygen": "LOX", "Methane": "LCH4"}
COLORS = {"Oxygen": "#1f5aa6", "Methane": "#d9822b"}
DENSITY = {"Al6061": 2700.0, "SS304": 8000.0}    # as in run_sensitivity.py


def peak(f: Fluid, wall: float, material: str) -> float:
    """Model peak pressure [Pa] of an unchilled fill, 1 m3 tank."""
    t = Tank(1.0, wall, material)
    r = P.no_vent_fill(f, t, initial_state(f, t, T0, P_VENT),
                       f.inlet_enthalpy(P_SUPPLY, SUBCOOL), 1e9, TARGET, True)
    return r["p_peak"]


def break_even_wall(f: Fluid, material: str, p_max: float) -> float:
    """Wall mass per volume [kg/m3] at which the peak equals p_max."""
    return brentq(lambda w: peak(f, w, material) - p_max, 2.0, 150.0,
                  xtol=1e-3)


def main():
    curve, even = [], []
    fig, ax = plt.subplots(figsize=(6.5, 4.4))
    walls = np.array([5, 10, 15, 20, 30, 40, 60, 80, 100, 120])
    for name, label in FLUIDS.items():
        f = Fluid(name)
        h_in = f.inlet_enthalpy(P_SUPPLY, SUBCOOL)
        for mat, ls, mk in (("Al6061", "-", "o"), ("SS304", "--", "s")):
            pm = [peak(f, float(w), mat) / 1e3 for w in walls]
            pe = [P.peak_pressure_estimate(
                f, Tank(1.0, float(w), mat), T0, h_in)["p_peak"] / 1e3
                for w in walls]
            ax.plot(walls, pm, mk, color=COLORS[name], ms=5,
                    mfc=COLORS[name] if mat == "Al6061" else "none",
                    label=f"{label}, {mat}, model")
            ax.plot(walls, pe, ls, color=COLORS[name], lw=1)
            curve += [dict(fluid=label, material=mat, wall_kg_per_m3=int(w),
                           peak_model_kPa=round(a, 1),
                           peak_estimate_kPa=round(b, 1))
                      for w, a, b in zip(walls, pm, pe)]
            for p_max in (345e3, 400e3):
                w = break_even_wall(f, mat, p_max)
                even.append(dict(
                    fluid=label, material=mat, p_max_kPa=p_max / 1e3,
                    break_even_wall_kg_per_m3=round(w, 2),
                    break_even_stress_MPa=round(
                        1.5 * DENSITY[mat] * p_max / w / 1e6, 1)))
    ax.axhline(345, color="k", ls=":", lw=1.2)
    ax.text(84, 365, "receiver limit 345 kPa", fontsize=8)
    ax.set(xlabel="Receiver wall mass per unit volume [kg/m$^3$]",
           ylabel="Peak pressure during fill [kPa]", ylim=(0, 2600),
           title="Unchilled fill from 290 K: peak scales with wall mass\n"
                 "(lines: closed-form estimate)")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7)
    fig.savefig(ROOT / "figures" / "fig9_peak_scaling.png", dpi=150,
                bbox_inches="tight")
    for fn, rows in (("peak_scaling.csv", curve),
                     ("peak_break_even.csv", even)):
        with open(ROOT / "results" / fn, "w", newline="") as fh:
            w = csv.DictWriter(fh, rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    for r in even:
        print(r)


if __name__ == "__main__":
    main()
