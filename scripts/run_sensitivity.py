"""Sensitivity study (Figure 4) for the v1 equilibrium model.

Four one-at-a-time sweeps around the baseline of run_studies.py:
inlet subcooling, receiver pressure limit, initial wall temperature and
tank material. Metric: propellant lost in receiver chilldown as a percent of
the loaded mass, for charge-hold-vent (CHV) and for the flow-through
optimum (best/worst bounds). LOX and LCH4 only. Every case is run with the
end criterion (pressure under the limit at 95 % fill) and with the path
criterion (under the limit throughout the fill).

Run from repo root:  python scripts/run_sensitivity.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from cryotransfer import processes as P                      # noqa: E402
from cryotransfer.thermo import Fluid, Tank, initial_state    # noqa: E402

FIG = ROOT / "figures"
RES = ROOT / "results"

BASE = dict(p_supply=400e3, subcool=5.0, p_max=345e3, p_vent=50e3,
            target=0.95, T0=290.0, vol=1.0, wall=40.0, material="Al6061")
FLUIDS = {"Oxygen": "LOX", "Methane": "LCH4"}
COLORS = {"Oxygen": "#1f5aa6", "Methane": "#d9822b"}

plt.rcParams.update({"font.size": 9, "axes.grid": True, "grid.alpha": 0.3,
                     "figure.dpi": 150, "savefig.bbox": "tight"})


def run_case(name: str, check_path: bool = False, **over) -> dict:
    """Evaluate one parameter set. Losses are percentages of loaded mass.

    check_path=False is the end criterion, True the path criterion.
    peak_kPa and end_kPa describe a fill from the start temperature with no
    chilldown. Infeasible cases give NaN (target fill cannot be reached
    under the pressure limit, or the inlet is below the triple point).
    """
    c = {**BASE, **over}
    f = Fluid(name)
    out = dict(chv_pct=np.nan, chv_cycles=np.nan, ft_best_pct=np.nan,
               ft_worst_pct=np.nan, ft_T_end=np.nan, load=np.nan,
               end_kPa=np.nan, peak_kPa=np.nan)
    try:
        h_in = f.inlet_enthalpy(c["p_supply"], c["subcool"])
    except ValueError:              # inlet would be below the triple point
        return out
    t = Tank(c["vol"], c["wall"], c["material"])
    load = c["target"] * f.rho_sat_liq_T(f.T_sat(c["p_max"])) * c["vol"]
    out["load"] = load
    s0 = initial_state(f, t, c["T0"], c["p_vent"])
    if check_path:
        q = P.no_vent_fill(f, t, s0, h_in, 1e9, c["target"], True)
        out["end_kPa"] = q["p_at_target"] / 1e3
        out["peak_kPa"] = q["p_peak"] / 1e3
    r = P.charge_hold_vent(f, t, s0, h_in, c["p_max"], c["p_vent"],
                           c["p_max"], c["target"], 40, check_path)
    if r.reached_target:
        out["chv_pct"] = 100 * r.vented_mass / load
        out["chv_cycles"] = r.cycles
    ft = P.min_flow_through(f, t, c["T0"], h_in, c["p_vent"],
                            c["p_max"], c["target"], check_path)
    if ft["feasible"]:
        out["ft_best_pct"] = 100 * ft["m_best"] / load
        out["ft_worst_pct"] = 100 * ft["m_worst"] / load
        out["ft_T_end"] = ft["T_end"]
    return out


SWEEPS = {
    "subcool": dict(x=np.array([0, 2, 5, 10, 15, 20]), key="subcool",
                    xlabel="Inlet subcooling [K]"),
    "p_max": dict(x=np.array([200, 250, 300, 345, 400, 450, 600]) * 1e3,
                  key="p_max", xlabel="Receiver pressure limit [kPa]",
                  scale=1e-3),
    "T0": dict(x=np.array([150, 200, 250, 290, 320]), key="T0",
               xlabel="Initial wall temperature [K]"),
}


METRICS = ["chv_cycles", "chv_pct", "ft_best_pct", "ft_worst_pct",
           "ft_T_end"]


def both(name: str, **over) -> dict:
    """End and path results for one case, path_ prefix on the latter."""
    end = run_case(name, **over)
    path = run_case(name, True, **over)
    out = {k: end[k] for k in METRICS + ["load"]}
    out.update({f"path_{k}": path[k] for k in METRICS})
    out.update(no_chill_end_kPa=path["end_kPa"],
               no_chill_peak_kPa=path["peak_kPa"])
    return out


def main():
    rows = []
    fig, axs = plt.subplots(2, 2, figsize=(9.5, 7))
    ax_list = [axs[0, 0], axs[0, 1], axs[1, 0]]
    for ax, (sname, sw) in zip(ax_list, SWEEPS.items()):
        for name, label in FLUIDS.items():
            res = [both(name, **{sw["key"]: float(x)}) for x in sw["x"]]
            xs = sw["x"] * sw.get("scale", 1.0)
            col = COLORS[name]
            ax.fill_between(xs, [r["path_ft_best_pct"] for r in res],
                            [r["path_ft_worst_pct"] for r in res], color=col,
                            alpha=0.2, label=f"{label} flow-through, path")
            ax.plot(xs, [r["path_chv_pct"] for r in res], "s-", lw=2,
                    color=col, label=f"{label} CHV, path")
            ax.plot(xs, [r["chv_pct"] for r in res], "o--", lw=1, ms=4,
                    mfc="none", color=col, label=f"{label} CHV, end only")
            rows += [dict(sweep=sname, fluid=label, value=x, **r)
                     for x, r in zip(sw["x"], res)]
        ax.set_xlabel(sw["xlabel"])
        ax.set_ylabel("Chilldown loss [% of load]")
        ax.set_yscale("symlog", linthresh=1.0)
        ax.set_ylim(-0.05, 20)
        ax.set_yticks([0, 0.5, 1, 2, 5, 10, 20],
                      ["0", "0.5", "1", "2", "5", "10", "20"])
    axs[0, 1].axvspan(400, 600, color="k", alpha=0.07)
    axs[0, 1].text(500, 11, "above supply\n(needs a pump)", fontsize=7,
                   ha="center")
    axs[0, 0].legend(fontsize=6.5)
    # material panel: equal mass, equal wall thickness (SS 8000/2700 heavier)
    ax = axs[1, 1]
    cases = [("Al, 40 kg", "Al6061", 40.0), ("SS, 40 kg", "SS304", 40.0),
             ("SS, 118 kg\n(same thickness)", "SS304", 40.0 * 8000 / 2700)]
    w = 0.2
    for j, (name, label) in enumerate(FLUIDS.items()):
        res = [both(name, material=mat, wall=wm) for _, mat, wm in cases]
        rows += [dict(sweep="material", fluid=label,
                      value=c[0].replace("\n", " "), **r)
                 for c, r in zip(cases, res)]
        for i, (key, crit) in enumerate((("chv_pct", "end only"),
                                         ("path_chv_pct", "path"))):
            bars = ax.bar(np.arange(3) + (2 * j + i - 1.5) * w,
                          [r[key] for r in res], w, color=COLORS[name],
                          alpha=1.0 if i else 0.4,
                          label=f"{label} CHV, {crit}")
            ax.bar_label(bars, fmt="%.1f", fontsize=6)
    ax.set_xticks(range(3))
    ax.set_xticklabels([c[0] for c in cases], fontsize=7)
    ax.set_ylabel("CHV loss [% of load]")
    ax.legend(fontsize=6.5)
    fig.suptitle("Sensitivity of receiver chilldown loss (1 m$^3$ tank, "
                 "baseline: 5 K subcool, 345 kPa limit, 290 K start, 40 kg Al)")
    fig.tight_layout()
    fig.savefig(FIG / "fig4_sensitivity.png")
    with open(RES / "sensitivity.csv", "w", newline="") as fh:
        w_ = csv.DictWriter(fh, rows[0], lineterminator="\n")
        units = {"load": "load_kg", "ft_T_end": "ft_T_end_K",
                 "path_ft_T_end": "path_ft_T_end_K"}
        w_.writerow({k: units.get(k, k) for k in rows[0]})
        w_.writerows({k: round(v, 4) if isinstance(v, float) else v
                      for k, v in r.items()} for r in rows)


if __name__ == "__main__":
    main()
