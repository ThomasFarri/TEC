# cryotransfer

Energy-budget model for in-orbit cryogenic propellant transfer: transfer-line chilldown, receiver tank chilldown (charge-hold-vent or flow-through), and no-vent fill. Built to compare liquid oxygen and liquid methane against liquid hydrogen, where most published test data exists.

Author: Thomas Farrugia, MEng Aerospace Engineering, University of Bristol.

## What it answers

1. How much propellant does it cost to chill a warm transfer line?
2. How cold must a receiver tank be before a no-vent fill can reach 95 % without exceeding its pressure limit?
3. How much propellant is lost getting it there, and how does that scale with tank wall mass?

## Key v1 result

The wall energy that must be removed, as a share of the cooling capacity of the propellant load, is about 3 % for LOX and LCH4 but about 24 % for LH2 (1 m³ aluminium receiver, 40 kg wall, cooled from 290 K). That ratio drives everything below it.

For this baseline case, the equilibrium model gives:

| Charge-hold-vent loss | Final pressure under limit | Pressure under limit throughout the fill |
|---|---|---|
| LOX | 0.4 % of load | 1.8 % |
| LCH4 | 1.4 % | 1.4 % |
| LH2 | 2.7 % | 4.6 % |

Judging a fill only by its final pressure is optimistic. From a 290 K wall the first few percent of the liquid boils and the equilibrium pressure passes about 840 kPa (LOX, 10 K subcooled) against a 345 kPa limit, whatever the subcooling. Figure 8, `scripts/run_path_check.py`, lesson 9. Figures 1, 2 and 4 show both criteria.

The peak is proportional to wall mass per unit volume. From 290 K with a 345 kPa limit, the model needs no chilldown only below about 14 kg/m³ (LOX) or 16 kg/m³ (LCH4) of aluminium, 28 or 32 kg/m³ of stainless steel. Figure 9, `scripts/run_peak_scaling.py`, lesson 10.

Thermodynamically, methalox transfer is forgiving. So the hard engineering problem is not the total energy budget. It is the pressure peak early in the fill, and the non-equilibrium behaviour the energy budget ignores: stratification, heat-transfer rate during fill, and venting liquid in microgravity.

## Validation and v2 (1 Nov)

- **No-vent fill vs NASA LH2 tests** (32 fills, two tanks): mean absolute error 7 % in final pressure, worst 26 %. Figure 5. Details in VALIDATION.md.
- **Line chilldown vs NASA LN2 flight tests** (28 tests): every test uses more than the v1 thermodynamic minimum, as it must. Real efficiency is 3 to 69 %; a bare tube at high flow is about 4 %. Figure 6.
- **v2 transient line chilldown** (`cryotransfer/transient.py`): 1D wall nodes with a film, transition and nucleate boiling curve. One film-boiling factor calibrated on one test; the other high-flow tests agree within 17 %. Not valid below a mass flux of about 300 kg/m2 s. A 3 m half-inch LOX line from 290 K needs about 2.4 to 3.4 kg. Figure 7.

## Assumptions (v1)

- Fluid and wall are in thermal equilibrium and the fluid is homogeneous. This is a best case: real tanks stratify and reach higher pressure.
- Rigid tank, no environmental heat leak during transfer, no line pressure drop.
- Venting releases vapour only. In microgravity, liquid can be vented, which raises losses.
- Line chilldown is bounded between vapour leaving saturated (worst case) and vapour leaving at local wall temperature (best case).
- Properties: CoolProp (HEOS) for fluids, NIST cryogenic fits for Al 6061 and 304 SS.

## Baseline case

| Parameter | Value |
|---|---|
| Supply | 400 kPa, inlet 5 K subcooled |
| Receiver pressure limit | 345 kPa |
| Vent pressure | 50 kPa |
| Target fill | 95 % |
| Receiver | 1 m³, 6061 Al, 40 kg wall, initially 290 K |
| Transfer line | 1/2 in. 304 SS tube, 0.89 mm wall |

## Use

```
python -m pip install CoolProp==8.0.0 scipy matplotlib pytest
python -m pytest -q
python scripts/run_studies.py      # writes figures/ and results/
```

The committed results were made with CoolProp 8.0.0. CoolProp 8.1.0 changed the nitrogen and methane transport properties (saturated N2 vapour viscosity about 4 % lower, CH4 vapour viscosity at 200 K about 2 % lower; O2 unchanged). With 8.1.0 the equilibrium and validation results are identical, but the transient chilldown results move by up to about 1.5 %: the film-boiling multiplier calibrated on LN2 test F2 becomes 2.389 instead of 2.414, and the 3 m LOX line at 0.5 kg/s needs 3.50 kg instead of 3.44 kg. CoolProp 8.2.0 (checked 28 Dec 2026) gives the same shift as 8.1.0. Pin 8.0.0 to reproduce the numbers in the technical note exactly.

## Status

- v1 equilibrium model: done.
- Validation against NASA LH2 no-vent fill data and LN2 line chilldown data: done (see VALIDATION.md for limits).
- v2 transient line chilldown with flow-boiling correlations: done, high flow only.
- Path criterion in all studies: done 23 Dec 2026.

Update 2 Nov: sensitivity study (figure 4), technical note draft (notes/technical_note.md), defend-this sheet, outreach drafts (not sent) and lessons 5 to 8 added.
