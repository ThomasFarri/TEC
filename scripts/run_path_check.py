"""Does the pressure stay under the limit DURING a no-vent fill? (Figure 8)

The original studies judged a fill only by the pressure at the end. This
script also follows the equilibrium pressure along the fill and compares:
  end  : pressure at 95 % fill is under the limit (optimistic)
  path : pressure is under the limit at every point of the fill
It also computes the path peak for the NASA LH2 fills of Validation 1.

Run from repo root:  python scripts/run_path_check.py
"""

from __future__ import annotations

import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import validate_nvf as V                                      # noqa: E402
from cryotransfer import processes as P                       # noqa: E402
from cryotransfer.thermo import Fluid, Tank, initial_state    # noqa: E402

P_SUPPLY, P_MAX, P_VENT, TARGET, T0 = 400e3, 345e3, 50e3, 0.95, 290.0
LABEL = {"Oxygen": "LOX", "Methane": "LCH4", "Hydrogen": "LH2"}
COLORS = {"Oxygen": "#1f5aa6", "Methane": "#d9822b"}
CASES = [(n, float(s), w) for n in ("Oxygen", "Methane")
         for s in (0, 2, 3, 5, 7, 10, 15, 20) for w in (40.0,)]
CASES += [(n, float(s), 1e-3) for n in ("Oxygen", "Methane")
          for s in (0, 5)] + [("Hydrogen", 5.0, 40.0)]


def loss_case(case: tuple) -> dict:
    """Chilldown loss under both criteria for (fluid, subcooling, wall)."""
    name, sub, wall = case
    f, tank = Fluid(name), Tank(1.0, wall)
    h_in = f.inlet_enthalpy(P_SUPPLY, sub)
    load = TARGET * f.rho_sat_liq_T(f.T_sat(P_MAX)) * tank.volume
    s0 = initial_state(f, tank, T0, P_VENT)
    out = dict(fluid=LABEL[name], subcool_K=sub, wall_kg=wall)
    for crit, cp in (("end", False), ("path", True)):
        c = P.charge_hold_vent(f, tank, s0, h_in, P_MAX, P_VENT, P_MAX,
                               TARGET, 40, cp)
        ok = c.reached_target
        out[f"{crit}_cycles"] = c.cycles if ok else np.nan
        out[f"{crit}_chv_pct"] = 100 * c.vented_mass / load if ok else np.nan
        ft = P.min_flow_through(f, tank, T0, h_in, P_VENT, P_MAX, TARGET, cp)
        for k, q in (("m_best", "ft_best_pct"), ("m_worst", "ft_worst_pct")):
            out[f"{crit}_{q}"] = 100 * ft.get(k, np.nan) / load
        out[f"{crit}_ft_T_end_K"] = ft.get("T_end", np.nan)
    return out


def nasa_case(t: dict) -> dict:
    """Equilibrium path peak for one NASA fill (no heat leak, 7 kPa start)."""
    f = Fluid("ParaHydrogen")
    k = V.TANKS[t["source"]]
    tank = Tank(k["volume"], k["wall"])
    Tw = t["wall_T"]
    p0 = min(V.P0_BASE, 0.9 * f.p_sat(Tw)) if Tw < f.T_crit else V.P0_BASE
    h_in = f.sat_liquid(f.p_sat(t["inlet_T"]))["h"]
    r = P.no_vent_fill(f, tank, initial_state(f, tank, Tw, p0), h_in, 1e9,
                       t["fill"] or TARGET, check_path=True)
    return dict(source=t["source"], test=t["test"], wall_T_K=Tw,
                p_test_final_kPa=t["p_final"] / 1e3,
                p_model_end_kPa=r["p_at_target"] / 1e3,
                p_model_peak_kPa=r["p_peak"] / 1e3, failed=t["fill"] <= 0)


def _write(name, rows):
    with open(ROOT / "results" / name, "w", newline="") as fh:
        w = csv.DictWriter(fh, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows({k: round(v, 3) if isinstance(v, float) else v
                     for k, v in r.items()} for r in rows)


def main():
    with ProcessPoolExecutor() as ex:
        loss = list(ex.map(loss_case, CASES))
        nasa = list(ex.map(nasa_case, V.load_tests()))
    _write("path_check_loss.csv", loss)
    _write("path_check_nasa.csv", nasa)

    plt.rcParams.update({"font.size": 9, "axes.grid": True,
                         "grid.alpha": 0.3, "figure.dpi": 150,
                         "savefig.bbox": "tight"})
    fig, axs = plt.subplots(1, 3, figsize=(13, 4))
    ax = axs[0]
    for name, col in COLORS.items():
        f, tank = Fluid(name), Tank(1.0, 40.0)
        for sub, ls in ((5.0, "-"), (10.0, "--")):
            h_in = f.inlet_enthalpy(P_SUPPLY, sub)
            s0 = initial_state(f, tank, T0, P_VENT)
            r = P.no_vent_fill(f, tank, s0, h_in, 1e9, TARGET)
            path = P.fill_path(f, tank, s0, h_in, r["m_added"], 120)
            ax.plot([100 * m / r["m_added"] for m, _ in path],
                    [q.p / 1e3 for _, q in path], ls, color=col,
                    label=f"{LABEL[name]}, {sub:.0f} K subcooled")
    ax.axhline(345, color="k", ls=":", lw=1.2, label="receiver limit 345 kPa")
    ax.set(xscale="log", xlim=(0.05, 100), ylim=(0, 950),
           xlabel="Mass added [% of final load]",
           ylabel="Equilibrium pressure [kPa]",
           title="No-vent fill from a 290 K wall, no chilldown")
    ax.legend(fontsize=7)
    ax = axs[1]
    for name, col in COLORS.items():
        r = [q for q in loss if q["fluid"] == LABEL[name]
             and q["wall_kg"] == 40 and q["subcool_K"] >= 5]
        x = [q["subcool_K"] for q in r]
        for crit, st in (("end", "o--"), ("path", "s-")):
            ax.plot(x, [q[f"{crit}_chv_pct"] for q in r], st, color=col,
                    label=f"{LABEL[name]}, {crit} criterion")
    ax.set(xlabel="Inlet subcooling [K]", ylabel="CHV loss [% of load]",
           title="Chilldown loss, both criteria", ylim=(-0.05, 3.0))
    ax.legend(fontsize=7)
    ax = axs[2]
    ok = [q for q in nasa if not q["failed"]]
    bad = [q for q in nasa if q["failed"]]
    ax.plot([q["wall_T_K"] for q in ok], [q["p_model_peak_kPa"] for q in ok],
            "^", color="#a33", label="model peak during fill")
    ax.plot([q["wall_T_K"] for q in ok], [q["p_test_final_kPa"] for q in ok],
            "o", mfc="none", color="#333", label="measured final")
    ax.plot([q["wall_T_K"] for q in bad],
            [q["p_model_peak_kPa"] for q in bad], "X", ms=9, color="#a33",
            label="model peak, test 330 (failed)")
    ax.set(xlabel="Initial wall temperature [K]", ylabel="Pressure [kPa]",
           title="NASA LH2 fills (Validation 1)")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "fig8_path_check.png")


if __name__ == "__main__":
    main()
