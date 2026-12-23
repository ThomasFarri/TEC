"""Tests for the mid-fill pressure (path) criterion."""
import pytest

from cryotransfer import processes as P
from cryotransfer.thermo import Fluid, Tank, initial_state


def setup(name="Oxygen", sub=10.0, T0=290.0, wall=40.0):
    f, t = Fluid(name), Tank(1.0, wall)
    return f, t, initial_state(f, t, T0, 50e3), f.inlet_enthalpy(400e3, sub)


@pytest.mark.parametrize("name", ["Oxygen", "Methane"])
def test_warm_wall_passes_end_but_fails_path(name):
    f, t, s, h = setup(name)
    end = P.no_vent_fill(f, t, s, h, 345e3)
    path = P.no_vent_fill(f, t, s, h, 345e3, check_path=True)
    assert end["success"] and not path["success"]
    assert path["p_peak"] > 400e3            # above supply: inflow stops
    assert path["state"].p == pytest.approx(345e3, rel=1e-4)
    assert path["fill"] < 0.05


def test_cold_wall_passes_both():
    f, t, s, h = setup(T0=120.0)
    r = P.no_vent_fill(f, t, s, h, 345e3, check_path=True)
    assert r["success"] and r["p_peak"] <= 345e3


def test_peak_is_grid_converged():
    f, t, s, h = setup()
    m = P.no_vent_fill(f, t, s, h, 345e3)["m_added"]
    pk = [max(q.p for _, q in P.fill_path(f, t, s, h, m, n))
          for n in (60, 400)]
    assert pk[0] == pytest.approx(pk[1], rel=0.01)


def test_path_criterion_never_cheaper():
    f, t, s, h = setup(sub=5.0)
    a, b = (P.charge_hold_vent(f, t, s, h, 345e3, 50e3, 345e3, 0.95, 40, c)
            for c in (False, True))
    assert b.reached_target and b.vented_mass > a.vented_mass


def test_zero_subcooling_loss_is_not_wall_chilldown():
    """With almost no wall, saturated inlet still loses several percent."""
    f, t, s, h = setup(sub=0.0, wall=1e-3)
    r = P.charge_hold_vent(f, t, s, h, 345e3, 50e3, 345e3, 0.95)
    assert r.reached_target and r.vented_mass > 40.0


def test_flow_through_found_near_threshold():
    """Used to raise 'tank liquid-full' and be reported as infeasible."""
    f, t, s, h = setup(sub=3.0)
    assert P.min_flow_through(f, t, 290.0, h, 50e3, 345e3)["feasible"]


@pytest.mark.parametrize("name,mat,wall", [
    ("Oxygen", "Al6061", 20.0), ("Oxygen", "Al6061", 40.0),
    ("Oxygen", "SS304", 40.0), ("Methane", "Al6061", 40.0)])
def test_closed_form_peak_matches_model(name, mat, wall):
    f, t = Fluid(name), Tank(1.0, wall, mat)
    h = f.inlet_enthalpy(400e3, 5.0)
    s = initial_state(f, t, 290.0, 50e3)
    model = P.no_vent_fill(f, t, s, h, 1e9, check_path=True)["p_peak"]
    est = P.peak_pressure_estimate(f, t, 290.0, h)["p_peak"]
    assert est == pytest.approx(model, rel=0.10)


def test_closed_form_peak_scales_with_wall_mass_per_volume():
    f = Fluid("Oxygen")
    h = f.inlet_enthalpy(400e3, 5.0)
    a = P.peak_pressure_estimate(f, Tank(1.0, 40.0), 290.0, h)["p_peak"]
    b = P.peak_pressure_estimate(f, Tank(2.0, 160.0), 290.0, h)["p_peak"]
    assert b == pytest.approx(2 * a)


def test_no_free_pass_just_above_threshold():
    """LCH4 from 200 K peaks at 346 kPa: just fails, so loss must be > 0."""
    f, t, s, h = setup("Methane", 5.0, T0=200.0)
    assert not P.no_vent_fill(f, t, s, h, 345e3, check_path=True)["success"]
    r = P.min_flow_through(f, t, 200.0, h, 50e3, 345e3, check_path=True)
    assert r["feasible"] and r["T_end"] < 200.0 and r["m_best"] > 0
