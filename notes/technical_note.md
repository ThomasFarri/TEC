# Propellant loss and time in in-orbit LOX and LCH4 transfer: an energy-budget and transient model with NASA hydrogen validation

Thomas Farrugia, MEng Aerospace Engineering, University of Bristol. Draft of 2 November 2026, corrected 22 December 2026 (mid-fill pressure, sections 2, 3.1, 4, 5 and 7), sensitivities redone 23 December 2026 (sections 4 to 7). Code and data: github.com/ThomasFarri/TEC (private).

Status: draft for the author's review. Every number below is reproduced by the scripts in the repository.

## 1. Problem

Transferring cryogenic propellant between two spacecraft in orbit puts liquid into a warm receiver and a warm transfer line. The liquid cools the metal by boiling, and the vapour must be vented or condensed. The propellant lost this way, and the time it takes, set the usable mass delivered and the design of the transfer sequence. Most published test data are for liquid hydrogen (LH2), a little for nitrogen (LN2), and almost none for liquid oxygen (LOX) and liquid methane (LCH4), which are the fluids relevant to methalox vehicles.

The question for this note: for a methalox transfer, how large is the chilldown loss, how sensitive is it to the main design inputs, and how far can a simple model be trusted when it has only been checked against hydrogen and nitrogen?

## 2. Method

Three layers, from simple to detailed. Properties come from CoolProp (Helmholtz equations of state); specific heats of 6061 aluminium and 304 stainless steel come from NIST cryogenic fits.

**Equilibrium receiver model (v1).** A rigid tank holds fluid plus wall. Energy balance for open flows: dU = h_in dm_in - h_out dm_out, where U is fluid internal energy plus wall enthalpy. Fluid and wall are assumed to share one temperature and the fluid is homogeneous. Given the total mass and the total energy, the model solves for the common temperature and the pressure. Two chilldown strategies are modelled, followed by a no-vent fill to 95 % liquid volume:

- Charge-hold-vent (CHV): charge liquid to the pressure limit, equilibrate, vent to a low pressure, repeat until a no-vent fill can reach the target.
- Flow-through: cool the wall by continuous vented flow to the warmest wall temperature from which the no-vent fill still works. Vented gas enthalpy is bounded between saturated vapour (worst) and gas at wall temperature (best).

A fill can be judged in two ways. The **end criterion** asks only that the pressure at 95 % fill is under the limit. The **path criterion** asks that the pressure stays under the limit at every point of the fill. They differ because pressure is not monotonic: the first liquid boils against the warm wall and pressure climbs, then falls as later liquid condenses the vapour. The end criterion is optimistic. The path criterion is probably pessimistic, because equilibrium releases all the wall heat at once. NASA reports appear to say the same of their own equilibrium models (still to be checked in the PDFs). Results are quoted for both.

For the final pressure, equilibrium is a best case. It cannot predict stratification, so real tanks reach higher pressure for the same mass.

**Line chilldown bounds (v1).** The propellant needed to cool a line wall lies between two limits: vapour leaves at the local wall temperature (minimum) or as saturated vapour (maximum). The minimum is a true lower bound.

**Transient line chilldown (v2).** The tube is split into axial nodes. Each node has a lumped wall temperature (radial Biot number about 0.01 for the thin stainless tube), no axial conduction, and quasi-steady fluid. Heat flux follows film, transition and nucleate boiling correlations in the form of Darr and Hartwig (2019, NTRS 20190029114). One multiplier on film boiling, C_fb = 2.41, is calibrated on one LN2 flight test.

**Baseline case.** 1 m3 aluminium receiver, 40 kg wall, wall starts at 290 K, supply liquid at 400 kPa and 5 K subcooled, receiver limit 345 kPa, vent pressure 50 kPa, 95 % fill target. Transfer line: 3 m of half-inch, 0.89 mm wall 304 stainless tube.

## 3. Validation against NASA data

### 3.1 No-vent fill (LH2)

Thirty-two NASA Lewis no-vent fills in two tanks (4.96 m3 and 2.01 m3; Taylor and Chato; Chato, NASA TM-106293). The model is given the measured volume, wall mass, initial wall temperature, inlet temperature and final fill, and predicts final pressure.

| Tank set | Runs | Mean error | Mean absolute error | Max error |
|---|---|---|---|---|
| 4.96 m3 | 11 | +2.7 % | 7.7 % | 20 % |
| 2.01 m3 | 21 | -5.0 % | 6.6 % | 26 % |
| All | 32 | -2.3 % | 7.0 % | 26 % |

The biggest underpredictions (16 to 26 %) are spray-bar runs with warm inlet liquid, the signature of non-equilibrium. Most of the scatter is within the stated input uncertainty: final pressure follows the inlet saturation pressure at about 50 kPa per kelvin for LH2, and inlet temperature is known to about 0.5 K. One test (330, wall at 129 K) failed on a pressure spike in the first seconds of wall cooldown. The end criterion misses it (114 kPa predicted at the end of the fill), but following the path gives a peak of 647 kPa, against 366 kPa or less for all 32 successful fills. This is one failure, so it supports the path check but does not calibrate it.

![No-vent fill validation](../figures/fig5_validation_nvf.png)

### 3.2 Line chilldown (LN2)

Twenty-eight parabolic-flight tests (Hartwig et al., npj Microgravity 2022) on a 0.914 m, 12.7 mm OD, 0.51 mm wall stainless tube. No test beats the v1 thermodynamic minimum, as it must. The ratio of minimum to measured mass (chilldown efficiency) ranges from 3.3 to 69 %. A bare tube at high flow is about 4 %; the best cases combine a thin coating with moderate flow. So the v1 band is a limit, not a prediction, and real lines use 1.5 to 30 times the minimum.

![Line chilldown validation](../figures/fig6_validation_chilldown.png)

### 3.3 Transient model check

Calibrated on test F2 (14.6 s), the model gives 12.5 s (-17 %) and 19.1 s (-9 %) on the other two high-flow tests. At low flow (mass flux below about 40 kg/(m2 s)) it is 3 to 6 times too slow. It should not be used below about 300 kg/(m2 s) until checked against clean low-flow data. The calibration is for LN2; applying it to LOX and LCH4 is an extrapolation.

![Transient chilldown](../figures/fig7_transient_line_chilldown.png)

## 4. Results for LOX and LCH4

**Energy ratio.** The wall energy to remove, divided by the cooling capacity of the propellant load, is 2.9 % for LOX, 2.9 % for LCH4 and 24 % for LH2. This is why methalox is forgiving thermodynamically.

**Receiver chilldown loss (baseline, CHV).**

| Fluid | End criterion | Path criterion |
|---|---|---|
| LOX | 1 cycle, 0.44 % of load | 3 cycles, 1.8 % |
| LCH4 | 2 cycles, 1.4 % | 2 cycles, 1.4 % |
| LH2 | 5 cycles, 2.7 % | 7 cycles, 4.6 % |

With flow-through chilldown the path criterion gives 1.1 to 1.9 % for LOX and 1.2 to 1.9 % for LCH4, so methane is not clearly worse than oxygen per kilogram loaded. LCH4 CHV is the same under both criteria only because two whole cycles happen to satisfy both.

**A warm receiver does need chilldown.** Filling from a 290 K wall with 10 K subcooled liquid ends at 240 kPa (LOX), under the 345 kPa limit, but passes through about 840 kPa when only 2 % of the load is in. That is also above the 400 kPa supply pressure, so inflow would stop. For LCH4 the peak is about 730 kPa. Under the path criterion the wall must first be cooled to about 185 K (LOX) or 200 K (LCH4).

![Pressure during the fill](../figures/fig8_path_check.png)

**Line chilldown (3 m line).** Thermodynamic minimum 0.2 kg (LOX) and 0.08 kg (LCH4). The transient model gives 2.4 to 3.4 kg for LOX and 0.9 to 1.5 kg for LCH4 over 0.02 to 0.5 kg/s, taking 7 to 118 s (LOX), an efficiency of 5 to 9 %. Only the upper part of that flow range is inside the calibrated regime.

**Sensitivity (one at a time around the baseline).** Every case is run with both criteria. The path criterion is the one to design with.

![Sensitivity](../figures/fig4_sensitivity.png)

- Inlet subcooling sets the end pressure but barely moves the mid-fill peak. Under the end criterion the CHV loss goes to zero by 7 K for both fluids. Under the path criterion it stays at 1.0 to 2.0 % (LOX) and 1.4 to 1.5 % (LCH4) all the way from 5 to 20 K.
- Below about 2 to 3 K subcooling the inlet liquid is close to or above the saturation temperature at the receiver limit, and even a tank with no wall cannot be filled without venting. The losses there (5.5 % LOX and 13 % LCH4 at 0 K, 9.8 % LOX at 2 K) are mostly boil-off that cools the propellant itself, not the wall: with almost no wall mass LOX still loses 6.0 % at 0 K. The same happens if the receiver limit is lowered to 250 kPa or less at 5 K subcooling.
- Receiver pressure limit: raising it from 345 to 400 kPa removes chilldown on the end criterion, but on the path criterion the flow-through loss only falls from 1.1 to 1.9 % to 1.0 to 1.7 % (LOX). At 600 kPa it is still 0.5 to 1.0 %. Limits above the 400 kPa supply pressure help only with a pump, because a pressure-fed inflow stops when the receiver reaches supply pressure.
- Initial wall temperature: the wall must be below about 185 K (LOX) or 200 K (LCH4) before the fill, whatever temperature it starts from. LOX CHV loss is 0.8 % from 200 K, 1.3 % from 250 K, 1.8 % from 290 K and 2.4 % from 320 K. From 150 K neither fluid needs chilldown.
- Material: at equal mass (40 kg) stainless steel needs less chilldown than aluminium, 0.5 % against 1.8 % for LOX and 0.8 % against 1.4 % for LCH4, because its specific heat is about half. At equal wall thickness it is 2.96 times heavier and the loss is 3.2 % (LOX) and 3.1 % (LCH4).
- CHV loss is a staircase in whole cycles and not monotonic. Trends are read from the flow-through band.

**Wall mass per unit volume controls the peak.** While all incoming liquid boils, the peak follows from an energy balance on the wall and the gas: p = (M_w / V) R T dH_w(T) / (u_g(T) - h_in), maximised over T. It is proportional to wall mass per unit volume and contains neither the pressure limit nor the fill target. It agrees with the model within 10 % when the peak is between about 350 and 900 kPa (900 against 874 kPa for the LOX baseline) and reads up to 32 % high at 120 kg/m3 of aluminium, where the gas is far from ideal.

![Peak scaling](../figures/fig9_peak_scaling.png)

| Starting at 290 K, 345 kPa limit | LOX, Al | LCH4, Al | LOX, 304 SS | LCH4, 304 SS |
|---|---|---|---|---|
| Heaviest wall that needs no chilldown [kg/m3] | 14 | 16 | 28 | 32 |
| Mean membrane stress of a sphere of that mass [MPa] | 98 | 87 | 147 | 131 |

The last row uses the thin-sphere relation M_w / V = 1.5 rho_w p / s. Since both the break-even mass and the membrane mass grow almost in proportion to the pressure limit, the stress hardly depends on the limit (97 against 98 MPa at 400 kPa for LOX and aluminium). A receiver could therefore avoid chilldown only if nearly all its cold mass were shell working at about 90 to 100 MPa (aluminium). The baseline wall works at 35 MPa on this measure and the two NASA test tanks weigh 30 and 55 kg/m3. Bosses, flanges, supports and minimum gauge all count as cold mass if they cool during the fill.

![Loss against wall mass](../figures/fig2_loss_vs_wall_mass.png)

The end state is easy to satisfy because the wall energy is only about 3 % of the load cooling capacity. The path is hard to satisfy because the wall energy is released into the first few percent of the load.

## 5. Limitations

1. Equilibrium receiver model is a best case. Validation shows underprediction of final pressure by up to 26 % for warm inlet and spray injection. The end criterion ignores the mid-fill peak and is optimistic. The path criterion assumes the wall gives up its heat instantly and is probably pessimistic. Which is closer depends on heat transfer rate, which this model does not have. The one failed NASA fill is the only check on the peak.
2. All fill validation is LH2 at 30 to 55 kg/m3 wall mass. There is no LOX or LCH4 test comparison. The argument that equilibrium is better for methalox (smaller wall-to-load energy ratio) is an argument, not a validation.
3. Line chilldown validation is LN2 only, one tube geometry, with assumed initial wall temperature and outlet pressure. Chilldown efficiency depends on where the mass integration starts, which the source does not state.
4. The transient model is calibrated on one test and is wrong at low flow. Its film-boiling Reynolds number definition and the omission of the inverted-annular term are our choices, not the source's.
5. No heat leak, no line pressure drop, no tank and line interaction, no liquid venting. Liquid carry-over in microgravity would increase losses. No stratification, no sloshing.
6. The sensitivity study holds wall mass fixed when the pressure limit or material changes, and varies one input at a time, so interactions are not explored. The break-even stress in section 4 is a thin-sphere membrane estimate, not a structural design: no buckling, welds, minimum gauge or fittings.
7. Properties at the high wall temperatures use the NIST cp fit held at its 300 K value above 300 K.

## 6. Questions for TEC

These are the questions where public data run out and real knowledge would change the model.

1. What receiver pressure limit and wall mass per unit volume are realistic for a methalox transfer receiver, and is the wall closer to aluminium, stainless steel or composite? This is the most important input: above about 14 to 16 kg/m3 of aluminium, or 28 to 32 kg/m3 of stainless steel, a 290 K receiver needs chilldown in this model.
2. How much inlet subcooling can the donor supply? The model needs at least about 3 K for a no-vent fill to be possible, and gains little chilldown loss beyond 5 K on the path criterion.
3. What is the expected receiver temperature at the start of transfer, after a passive thermal soak? On the path criterion a receiver already below about 185 to 200 K needs no chilldown.
4. Is liquid venting in microgravity avoided by design (settling, capillary device, vent geometry), or is it a loss term to model?
5. Is there any LOX or LCH4 line chilldown data, from ground or flight tests, that could replace the LN2 calibration?
6. How are the line and the receiver chilled in the baseline concept: sequentially, or together with a single flow?

## 7. Conclusion

For a 1 m3 aluminium methalox receiver the equilibrium model puts CHV chilldown loss at 0.4 to 1.8 % (LOX) and about 1.4 % (LCH4) of the load, and the line chilldown at a few kilograms. Both are small. The limiting event is the pressure peak in the first few percent of the fill, not the final pressure. Subcooling does not remove it, and a higher pressure limit reduces the loss only slowly. The peak is set by wall mass per unit volume, so a 290 K receiver should be planned with chilldown unless its cold mass is below about 14 to 16 kg/m3 (aluminium). The model is validated on hydrogen to within 7 % mean absolute error in final pressure, with a worst case of 26 %, and these predictions should carry a margin of that order. The transient line model is only usable at high flow and has not been checked on LOX or LCH4.

## Sources

- Taylor, W.J., Chato, D.J., "Comparing the Results of an Analytical Model of the No-Vent Fill Process With No-Vent Fill Test Results for a 4.96 m3 (175 ft3) Tank", NASA TM-106018, 1993, NTRS 19930017966.
- Chato, D.J., "Ground Testing for the No-Vent Fill of Cryogenic Tanks: Results of Tests for a 71 Cubic Foot Tank", NASA TM-106293, AIAA-93-1967, 1993, NTRS 19940013013.
- Hartwig, J. et al., npj Microgravity 8:33 (2022), doi:10.1038/s41526-022-00220-9.
- Darr, S.R., Hartwig, J.W., Space Cryogenics Workshop 2019, NTRS 20190029114.
- NIST Cryogenic Material Properties, trc.nist.gov/cryogenics/materials. CoolProp, coolprop.org.

Full source list with NTRS IDs and every assumption: VALIDATION.md.
