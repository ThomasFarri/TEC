# Validation

This file records every piece of test data used to check the model, where it came from, how it was used, and how well the model did. No test numbers are invented. Where a value was not in a source, the assumption made is stated.

## Validation 1: no-vent fill against NASA Lewis LH2 tests

Script: `scripts/validate_nvf.py`. Data: `data/nvf_lh2_tests.csv`. Results: `results/validation_nvf*.csv`, `figures/fig5_validation_nvf.png`. Tests: `tests/test_validation_nvf.py`.

### Sources used

| ID | Report | NTRS | What was taken |
|---|---|---|---|
| A | Taylor, W.J. and Chato, D.J., "Comparing the Results of an Analytical Model of the No-Vent Fill Process With No-Vent Fill Test Results for a 4.96 m3 (175 ft3) Tank", NASA TM-106018, 1993 (28th Joint Propulsion Conference, 1992) | [19930017966](https://ntrs.nasa.gov/citations/19930017966) | Table I, 11 fills: initial wall T, inlet T, flow, final pressure, final fill (94 %). Tank 4.96 m3, 2219 Al, 149.63 kg. Heat leak 4.66 W. |
| B | Chato, D.J., "Ground Testing for the No-Vent Fill of Cryogenic Tanks: Results of Tests for a 71 Cubic Foot Tank", NASA TM-106293, AIAA-93-1967, 1993 | [19940013013](https://ntrs.nasa.gov/citations/19940013013) | Table 1, 22 fills (12 spray bar, 10 bottom orifice), printed in R, lbm/hr, psia. Tank 71 ft3, 2219 Al, 243 lb, stated 3.41 lb/ft3. |

Both PDFs were read in full on NTRS (OCR text). Table values were transcribed as printed.

Other reports found and read but not used for the quantitative comparison:

- Chato, Moran, Nyland, "Initial experimentation on the nonvented fill of a 0.14 m3 (5 ft3) dewar with nitrogen and hydrogen", NASA TM-103155, AIAA-90-1681, 1990, NTRS [19900016962](https://ntrs.nasa.gov/citations/19900016962). Five LH2 runs (Table II), but the receiver wall mass is not given, so the equilibrium model cannot be run without guessing it.
- Moran, Nyland, Driscoll, "Hydrogen no-vent fill testing in a 1.2 cubic foot (34 liter) tank", NASA TM-105273, 1991, NTRS [19920004183](https://ntrs.nasa.gov/citations/19920004183). 42 runs, but the run table in Appendix C and the wall mass (7.89 lbm, possibly) could not be read reliably from the OCR. Not used until checked by hand (see below).
- Chato, "Ground Testing on the Nonvented Fill Method of Orbital Propellant Transfer: Results of Initial Test Series", NASA TM-104444, AIAA-91-2326, 1991, NTRS [19910015234](https://ntrs.nasa.gov/citations/19910015234). Same 4.96 m3 tank as source A. Its Appendix A runs were affected by a burst-disk leak and the authors say the absolute pressures are "not to be trusted", so they are excluded.
- Moran, Nyland, Papell, NASA TM-102572, 1990, NTRS [19900011979](https://ntrs.nasa.gov/citations/19900011979). Abstract only.

### Method

For each test, the model takes the tank volume and whole wall mass at the measured initial wall temperature, with hydrogen vapour in the ullage, and adds inlet liquid at the measured average inlet temperature until the measured final fill level. The output is the equilibrium pressure at that fill, compared with the measured final pressure.

Assumptions:

1. Fluid is para-hydrogen (CoolProp `ParaHydrogen`). Normal hydrogen gives pressures about 3 % lower; both are in the results CSV.
2. Inlet enthalpy is saturated liquid at the measured inlet temperature. The reports give only time-averaged inlet temperature.
3. Wall cp uses the NIST Al 6061 fit as a stand-in for Al 2219. Both are aluminium alloys and their cp curves are close, but this has not been checked against a 2219 dataset.
4. Initial ullage pressure is not tabulated. 7 kPa is assumed, capped below saturation at the wall temperature. Changing it to 1 kPa moves the prediction by -0.4 % to -2.4 %; changing it to 50 kPa moves it by +3 % to +15 %, the largest effect being on the low-pressure tank B runs (`results/validation_nvf_sensitivity.csv`).
5. Heat leak: 4.66 W for tank A (from source A), over the fill time (load mass / flow, 40 to 50 minutes). It adds about 12 kJ, against roughly 3 MJ of wall energy for a 100 K wall. None for tank B (not reported).
6. Test 330 (tank B, 129 K wall) failed in the test. The pressure spike during the initial wall cooldown exceeded the supply pressure, so the fill never started properly. It is kept in the table but left out of the error statistics.

### Results

| Set | Runs | Mean error | Mean absolute error | Max absolute error | Mean absolute error |
|---|---|---|---|---|---|
| A, 4.96 m3 | 11 | +2.7 % | 7.7 % | 20.0 % | 16.0 kPa |
| B, 2.01 m3 | 21 | -5.0 % | 6.6 % | 26.3 % | 9.9 kPa |
| All | 32 | -2.3 % | 7.0 % | 26.3 % | 12.0 kPa |

Error is (model minus test) / test, for final pressure at the measured final fill.

For comparison, source A reports that its own equilibrium model ran "within 0.0345 MPa (5 psia) for most cases" and that predicted final pressures for bottom spray were "within 0.0172 MPa (2.5 psia)". Our mean absolute error of 16 kPa on the same tank is consistent with that.

### What the errors say

- **Inlet temperature dominates.** The model's final pressure always sits just above the saturation pressure of the inlet liquid. The sensitivity is about 50 kPa per kelvin of inlet temperature for LH2 near 23 K. A ±0.5 K inlet uncertainty, which source A quotes in its error budget, moves the prediction by +12 % to +21 % (warmer) or -11 % to -18 % (colder). So most of the scatter is within the input uncertainty.
- **Wall temperature matters less than expected for LH2 at these wall masses.** Even a 126 K wall (Fill 20) adds only about 80 kPa above inlet saturation, and the model gets that run to 2 %.
- **The biggest misses are underpredictions with the spray bar and warm inlet liquid** (tank B tests 286, 324, 337 and 339, inlet 20.6 to 21.8 K, errors -16 % to -26 %). The bottom-orifice runs at the same inlet temperatures agree within 10 %. This is the signature of non-equilibrium: with warm inlet liquid there is little subcooling to condense ullage vapour, and the spray bar mixed the ullage less well than the orifice jet in these runs. The equilibrium model cannot see injection hardware, so it underpredicts. This matches the physics in lesson 1: equilibrium is a best case.
- **The two largest overpredictions** (Fill 19, +18 %; K2091, +20 %) are both top spray in tank A, with the warmest inlet liquid in that set (23.0 and 23.4 K). The likeliest explanation is that the time-averaged inlet temperature overstates the liquid temperature for most of the fill. This is a guess and is not checked.
- **Failed test 330.** The model says a 95 % fill would end at 114 kPa, well inside the limit. The test failed anyway, because the pressure spike during the first seconds of wall cooldown exceeded the supply pressure and stopped inflow. The final-pressure criterion cannot catch this. Following the equilibrium path does (see "Mid-fill pressure check" below). Source B says the same about its own equilibrium code: good agreement "with the exception of the initial wall cooldown". The size and timing of the real spike still need a rate-based model.

### Honest limits

- The comparison is only for final pressure at final fill. The pressure history during the fill (including the initial spike) is not compared, because it is only in figures.
- All validation is LH2 at wall masses of 30 to 55 kg/m3. LOX and LCH4 have much smaller wall-to-load energy ratios (lesson 1), so the equilibrium model should be at least as good for them on final pressure. That is an argument, not a validation.
- Tank B results for warm inlet with the spray bar show that the model can underpredict final pressure by about a quarter. A design margin of that order on pressure is advisable before relying on equilibrium predictions.

## Validation 2: line chilldown against NASA LN2 flight tests

Script: `scripts/validate_chilldown.py`. Data: `data/chilldown_ln2_flight_tests.csv`. Results: `results/validation_chilldown.csv`, `figures/fig6_validation_chilldown.png`. Tests: `tests/test_validation_chilldown.py`.

### Source used

Hartwig, J., Chung, J.N., Dong, J., Han, B., Wang, H., Darr, S., Taliaferro, M., Jain, S., Doherty, M., "Nitrogen flow boiling and chilldown experiments in microgravity using pulse flow and low-thermally conductive coatings", npj Microgravity 8:33 (2022), doi:10.1038/s41526-022-00220-9, open access at https://pmc.ncbi.nlm.nih.gov/articles/PMC9363417/. Full text read.

Taken: Table 1, 28 parabolic-flight tests (0.05 g and 0.38 g) giving inlet pressure, continuous or pulse flow, coating, chilldown time, total chilldown mass and steady Reynolds number. Test section from the Methods: "0.914 m (36 in) long, 0.051 cm wall thickness, 1.27 cm outer diameter SS304". The bare tube and tubes with 4 and 7 layers of FEP (Teflon) coating, about 15 um per layer, were flown. The paper states 2.5 % uncertainty on mass consumed.

### Method

The v1 function `wall_chilldown_mass` gives two thermodynamic bounds on the LN2 needed to cool the tube: the best case, where vapour leaves at the local wall temperature, and the saturated-vapour case. The best case is a true lower limit: no test can use less. So this comparison does not ask "does the model match?" but "how close do real chilldowns get to the limit?". The ratio m_best / m_measured is called the chilldown efficiency here.

Assumptions:

1. Initial wall temperature 290 K. The paper does not give it, only that tubes were reheated with warm gas between tests. Using 250 K or 300 K changes m_best by -19 % or +4 %.
2. Inlet is saturated liquid at the measured inlet pressure (inlet temperature is not given numerically).
3. Vapour leaves at 101 kPa (outlet pressure not given numerically).
4. Chilldown ends with the wall at T_sat(inlet) + 2 K.
5. Only the 0.141 kg test-section tube is counted (304 SS density 7900 kg/m3). The paper does not say how much plumbing downstream of the test section, before the gas meter, was also cooled by the metered flow. Any extra metal makes the measured mass larger, so the efficiencies below are lower bounds.

### Results

The thermodynamic band for this tube is 0.039 to 0.067 kg (best case to saturated vapour). The measured masses run from 0.056 kg to 1.17 kg. Every test uses more than the best-case limit, as it must; this is checked in the test suite.

| Group | Tests | Efficiency range | Mean |
|---|---|---|---|
| All | 28 | 3.3 to 69 % | 15.5 % |
| Bare tube, Re above 20,000, continuous | 3 | 3.3 to 4.4 % | 3.8 % |
| Bare tube, Re above 20,000, pulse | 4 | 6.0 to 6.5 % | 6.2 % |
| Bare tube, all | 12 | 3.3 to 24 % | 9.5 % |
| Coated tubes, all | 16 | 6.6 to 69 % | 20 % |

### What this says

- **The v1 line chilldown band is a limit, not a prediction.** Real chilldowns used 1.5 to 30 times the best-case mass. A bare tube chilled fast with continuous flow is the worst, at about 4 % efficiency: most of the liquid runs straight through, because a vapour film insulates the wall (film boiling) and the liquid has no time to pick up heat.
- **Pulse flow roughly doubles efficiency for a bare tube at high Re** (3.8 % to 6.2 %), and **coatings help more**. The best tests (69 % for a 4-layer tube at Re about 8,000, and 43 to 45 % for 7-layer tubes at Re about 9,000 to 11,000) combine a coating with moderate flow. A thin insulating layer makes the surface cool quickly, which collapses the vapour film early and moves the tube into nucleate boiling, where heat transfer is far better.
- **Consequence for the v1 results.** Lesson 1 and figure 3 give 0.2 to 0.3 kg to chill a 3 m half-inch line. Using the 4 to 15 % efficiencies measured here, a real line could need roughly 1.5 to 6 kg. That is still small against a 1000 kg LOX load, but it is no longer negligible if the line is chilled many times. The v2 transient model is needed to predict this efficiency rather than borrow it.

### Honest limits

- LN2 only. The LH2 line chilldown reports found (below) give geometry and flow, but no per-test chilldown mass in the readable text.
- Initial wall temperature, inlet temperature and outlet pressure are assumed, not taken from the paper.
- The efficiency depends on where the meter integration starts and how much downstream metal it includes, neither of which is stated.

### Other chilldown sources found

- Darr, S.R., Hartwig, J.W., "Two-Phase Convection Heat Transfer Correlations for Liquid Hydrogen Pipe Chilldown", Space Cryogenics Workshop 2019, NTRS [20190029114](https://ntrs.nasa.gov/citations/20190029114). Read. Gives the LH2 correlation set (film, transition, nucleate boiling, rewet temperature) to be used in v2. Mean absolute wall-temperature error 19.5 K.
- Hartwig, J., Vera, J., "Numerical Modeling of the Transient Chilldown Process of a Cryogenic Propellant Transfer Line", NTRS [20150011065](https://ntrs.nasa.gov/citations/20150011065). LH2, 1.27 cm OD line, 3.42 kg and 1.61 m warm section, flows 0.0023 to 0.036 kg/s. No per-test chilldown mass.
- Rame, E., Hartwig, J.W., McQuillen, J.B., "Flow visualization of liquid hydrogen line chilldown tests", AIAA 2014, NTRS [20140008545](https://ntrs.nasa.gov/citations/20140008545). Reports cumulative pulse-flow mass about 30 % of trickle flow.
- Darr, S.R., Dong, J., Glikin, N., Hartwig, J.W., Chung, J.N., "Rewet Temperature Correlations for Liquid-Nitrogen Boiling Pipe Flows Across Varying Flow Conditions and Orientations", J. Thermal Sci. Eng. Appl. 11(5), doi:10.1115/1.4042857, NTRS [20200000632](https://ntrs.nasa.gov/citations/20200000632).
- Hartwig, J., Hu, H., Styborski, J., Chung, J.N., "Comparison of cryogenic flow boiling in liquid nitrogen and liquid hydrogen chilldown experiments", Int. J. Heat Mass Transfer 88 (2015), doi:10.1016/j.ijheatmasstransfer.2015.04.102, NTRS [20190007959](https://ntrs.nasa.gov/citations/20190007959). Abstract only.

## v2 transient line chilldown: calibration and check

Module: `cryotransfer/transient.py`. Script: `scripts/run_transient.py`. Results: `results/transient_check.csv`, `results/transient_application.csv`, `figures/fig7_transient_line_chilldown.png`. Tests: `tests/test_transient.py`.

The model uses the correlation forms of Darr and Hartwig (2019, NTRS 20190029114) for film, transition and nucleate boiling and rewet temperature. Two choices are ours, not the paper's: the two-phase Reynolds number in the film-boiling term (Dougall and Rohsenow form, because the paper's definition was not readable) and dropping the inverted-annular film term. To absorb these, one multiplier on film-boiling heat transfer, C_fb, is calibrated against one test and checked on the others.

Input flow for each test is its average flow over chilldown (measured mass / measured time), so predicting time is the same as predicting mass. Initial wall 290 K as in Validation 2.

| Test | Conditions | G [kg/m2 s] | Measured time [s] | Model, C_fb = 1 | Model, C_fb = 2.41 | Error |
|---|---|---|---|---|---|---|
| F2 | 0.05 g, continuous | 557 | 14.6 | 32.1 | 14.6 | calibration point |
| F1 | 0.38 g | 668 | 15.1 | 27.3 | 12.5 | -17 % |
| F12 | ends in 1 g | 519 | 21.1 | 42.0 | 19.1 | -9 % |
| F5 | low flow, includes high g | 35 | 70.6 | 638 | 272 | +286 % |
| F8 | low flow, includes high g | 32 | 80.3 | 682 | 291 | +262 % |
| F10 | low flow, includes high g | 8.7 | 172 | 2247 | 948 | +451 % |

What this says:

- With the uncalibrated correlations (C_fb = 1) the model is about twice too slow at high flow. One calibration factor of 2.41 brings the other two high-flow tests within 17 %.
- At low flow (G below about 40 kg/m2 s) the model is 3 to 6 times too slow even after calibration. The film-boiling heat transfer it uses scales with Re to the power 0.88, which falls too fast at low flow. Two likely reasons: the omitted inverted-annular term, which contains gravity, matters at low flow, and these three tests include high-g parts of the parabola (footnote a in the paper). **v2 should not be used below G of about 300 kg/m2 s until it is checked against clean low-flow data.**
- The model is calibrated on LN2. LOX and LCH4 use the same correlation forms, an extrapolation. Rewet temperatures from the Weber-number correlation become large at high flow (up to 264 K for LCH4 at 0.5 kg/s), which is outside the range it was fitted on.

Application (3 m, 1/2 in. 304 SS line, 400 kPa, 5 K subcooled, from 290 K, C_fb = 2.41): LOX needs 2.4 to 3.4 kg and 7 to 118 s over 0.02 to 0.5 kg/s; LCH4 needs 0.9 to 1.5 kg and 3 to 45 s. Efficiency (thermodynamic minimum / used) is 5 to 9 %, in line with the 4 to 6 % measured for the bare tube at high flow in Validation 2. Only the upper part of this flow range (G above about 300 kg/m2 s, which is above about 0.03 kg/s here) lies inside the calibrated regime.

## Mid-fill pressure check (added 22 December 2026)

Script: `scripts/run_path_check.py`. Results: `results/path_check_nasa.csv`, `results/path_check_loss.csv`, `figures/fig8_path_check.png`. Tests: `tests/test_path_check.py`.

**What was wrong.** `no_vent_fill` judged a fill only by the pressure at the target fill level. The equilibrium pressure on the way there can be much higher. The earlier claim that 10 K of subcooling removes the need for chilldown came from this and is withdrawn.

**Check against the NASA fills.** Same inputs as Validation 1, without the small heat leak. The model's peak pressure along the path is 366 kPa or less for all 32 successful fills and 647 kPa for test 330, the only failure. So the path peak separates them, but with a single failure this is a consistency check, not a calibration. The model peak also exceeds the measured final pressure by up to about 240 kPa in fills that succeeded (test 332: peak 310 kPa, final 72 kPa). Measured peak pressures and supply pressures have not been extracted, so the size of the peak is not validated.

**Bias.** Web search summaries of source B and of the 4.96 m3 tank report say that the equilibrium model overshoots during the initial wall cooldown of warm fills, and that the NASA model overpredicts the initial spike. NTRS could not be reached on 22 December, so this wording was not checked against the PDFs. On 23 December NTRS was blocked again. A second search gave the wording for TM-106018 as conservative in the early wall-cooldown transient, where the model "overpredicts the initial pressure spike", but the same summary called the fluid nitrogen, which is wrong, so it is not reliable. It also pointed to CRYOTE-2 slides (LN2) that report the same bias for a different, mass-controlled model. If right, the path criterion is pessimistic and the end criterion optimistic.

**Second correction.** Losses at 0 to 2 K subcooling are mostly self-cooling of the propellant. With a wall of only 1 g, LOX still loses 6.0 % and LCH4 6.4 % at 0 K. Also, a solver error near the feasibility threshold was being reported as "infeasible" for flow-through; it is fixed, and two rows of `results/sensitivity.csv` (300 kPa limit) now have values.

## Thomas to download

0. From sources A and B above (TM-106018 and TM-106293): the supply pressure of the runs, and the pressure against time figures for the warm-wall fills (tests 326, 328, 332, 334 and 330, and Fill 20). Needed to check the model's mid-fill peak.
00. CRYOTE-2 vented chill, no-vent fill of LN2, Tesny and Hartwig: paper NTRS 20230010153 and slides NTRS 20230010017 (exact titles to confirm on NTRS). Also Ahlman, R., MS thesis, NTRS 20210018136. Found by search on 23 December, not read. Needed: wall mass, volume, start temperature, and pressure against time. These could test the peak with a fluid much closer to LOX than hydrogen is.

000. Found by search on 24 December, not read (NTRS blocked again). All statements here come from search summaries and must be checked in the PDFs:
   - Hartwig, J., Rhys, N., Stephens, J., Clark, J., LeClair, A., Majumdar, A., "Test Data Analysis of the Thermodynamic Vent System-Augmented Top Spray Injector Liquid Nitrogen Transfer Experiments", Int. J. Heat Mass Transfer 194, NTRS [20210024691](https://ntrs.nasa.gov/citations/20210024691). Eight LN2 transfers into the CRYOTE-2 tank. Needed: wall mass, volume, start temperature, supply pressure, pressure against time. Best candidate for testing the peak.
   - "Liquid Hydrogen Tank Chill and No-Vent Fill Prediction using Computational Fluid Dynamics", CEC/ICMC 2023, NTRS [20230009593](https://ntrs.nasa.gov/citations/20230009593) (authors to confirm). Compares three CFD codes with one LH2 test, 9093G of Moran et al. Needed: the pressure history and the wall mass of the 34 litre tank.
   - "Modeling of Liquid Hydrogen No-Vent-Fill Tests Using Thermal Desktop", NTRS [20230008864](https://ntrs.nasa.gov/citations/20230008864) (authors to confirm). Needed: same as above.
   - TM-103155 (item 2 below) is reported to reach above 90 % fill with nitrogen from an average wall temperature of nearly 300 R (about 167 K). With the wall mass, this is a second check of the path criterion.
   - TM-105273 (item 1 below) is reported to say that receiver pressure rises with inlet and initial wall temperature and falls with inlet flow rate. The first two trends agree with this model. The third cannot appear in it: an equilibrium model has no flow rate. This is a limit to state, not a validation.

   - Added 25 December, from search summaries only, not read: the Tesny and Hartwig paper (item 00, NTRS 20230010153) is reported to model 8 CRYOTE-2 tests with tank pressure within 28 %, fill level within 10 % and wall temperature within 20 %. If confirmed, that is a useful benchmark for how well a more detailed model does. One of the NASA no-vent fill reports, not identified by the summary, is said to stop a fill at a tank pressure of 60 psia (about 414 kPa). Check TM-105273, TM-106018, TM-106293 and TM-103155 for this limit: it would show which measured peaks were cut off.

   - Added 26 December, from search summaries only, not read. **Download these first.** The Tesny and Hartwig slides (NTRS [20230010017](https://ntrs.nasa.gov/citations/20230010017)) are reported to give the CRYOTE-2 receiver as a 0.221 m3 sphere with a Ti 6-4 wall and a 304 stainless steel lid, and to list 4 successful LN2 fills (above 90 %) and 4 failed ones in which the maximum expected operating pressure was exceeded. Four failures would be a much stronger check of the path criterion than the single NASA failure used now (test 330). One summary says a fill from a 227 K wall succeeded and one from 193 K failed. If right, wall temperature alone does not decide the outcome, and the injector, supply pressure and start conditions must be compared too. Needed: wall and lid mass, the maximum pressure value, supply pressure, inlet temperature, start mass and start wall temperature per test. The model would also need a Ti 6-4 heat capacity curve.
   - "Test Data Analysis of the Vented Chill, No-Vent Fill Liquid Nitrogen CRYOTE-2 Experiments", Int. J. Heat Mass Transfer, 2021, [publisher page](https://www.sciencedirect.com/science/article/abs/pii/S0017931020337194) (authors, volume and any NTRS ID to confirm). Reported to cover all 53 tests. Needed: the test matrix.
   - "Numerical modeling of no vent filling of a cryogenic tank with thermodynamic vent system augmented injector", 2023, [NASA PDF](https://www.nasa.gov/wp-content/uploads/2024/04/gfssp-nvfwithtvstankloading-cryo2023.pdf) (authors to confirm). Reported to match tank pressure within about 20 %. Needed: tank mass inputs and pressure histories.
   - "Experimental investigation on no-vent fill process using tetrafluoromethane (CF4)", [publisher page](https://www.sciencedirect.com/science/article/abs/pii/S001122751500168X) (authors and journal details to confirm). Lower priority: a different fluid.

   - Added 27 December, from search summaries only, not read:
      - TM-106293 (source B, NTRS [19940013013](https://ntrs.nasa.gov/citations/19940013013)) is reported to say that all its successful warm-wall fills showed an initial pressure peak that then collapsed, and that only the warmest-wall run (238 R in the summary; our table has 129 K, or 232 R, for test 330) failed. If confirmed, the shape of this model's path (early peak, then fall) is right, and only its size is unchecked. Also check which wall temperature is correct for test 330.
      - The GFSSP paper on the injector with thermodynamic vent (2023, [NASA PDF](https://www.nasa.gov/wp-content/uploads/2024/04/gfssp-nvfwithtvstankloading-cryo2023.pdf)) is reported to give measured peak ullage pressures of about 56 and 58 psia (386 and 400 kPa) for two LN2 fills, with flow stalling at the 56 psia peak. Needed to use them: tank and lid mass, start wall temperature, inlet temperature, supply pressure.
      - TM-105273 (item 1 below) is reported to have limited the receiver to 30 psia (207 kPa) and to have reached 90 % fill in 40 % of its 40 or more runs. The failed runs would be a large test of the path criterion.
      - Thermodynamic behaviour of pressure-driven non-vented filling, Physics of Fluids 38, 043343, [publisher page](https://pubs.aip.org/aip/pof/article-abstract/38/4/043343/3388418/) (exact title and authors to confirm). Reported to cover different gravity levels.

   **A hint from data already here (inference, not validation).** Test 330 stalled with 229.6 kPa in the tank. Source B says the pressure had exceeded the supply pressure, so the supply was probably near or below that value. If tests 332 and 334 used a similar supply pressure, their real peaks stayed below about 230 kPa, while this model gives 310 and 286 kPa. That would mean the model overstates the peak by at least about 25 to 35 % there. It rests on an unconfirmed supply pressure, so no result has been changed. Item 0 settles it.

   - Added 28 December, from search summaries only, not read. **These are the first inputs that allow a rough check of the peak with nitrogen.**
      - CRYOTE-2 receiver masses: titanium sphere 22.7 lbm (10.28 kg), stainless steel lid 6.35 lbm (2.88 kg), volume 0.221 m3. The search did not say which of the NASA papers gives the masses. Likely the GFSSP papers: [2020](https://www.nasa.gov/wp-content/uploads/2024/04/gfssp-vcnvftankloading-aiaa2020.pdf) or [2023](https://www.nasa.gov/wp-content/uploads/2024/04/gfssp-nvfwithtvstankloading-cryo2023.pdf).
      - Runs 20180403 and 20180404 (injector with thermodynamic vent, main vent closed): supply tank at 379 kPa (55 psia), peak receiver pressure 56 and 58 psia (386 and 400 kPa). The tank was "typically" at ambient temperature at the start; the value for these two runs was not found.
      - Still needed: start wall temperature and inlet temperature for these two runs, and how much heat the thermodynamic vent removed. NTRS 20210024691, Table 4, is reported to be the test matrix.
      - The four transfers with this injector and Tests 2, 3 and 8 (vented chill or charge-hold-vent) are reported in the same paper, with a target wall temperature of 141 K for one of them.

   **Rough estimate with those inputs (28 December, provisional, not validation).** Equilibrium model, LN2 at 379 kPa, start gas at 101 kPa, start wall 290 K (assumed), 90 % fill, inlet 77.4 to 90 K (assumed, not found):

   | Wall used in the model | Model peak [kPa] | Reported peak [kPa] |
   |---|---|---|
   | Lid only, 2.88 kg SS304 (titanium ignored) | 224 to 394 | 386 and 400 |
   | Sphere and lid, 13.16 kg, all treated as SS304 | 743 to 837 | 386 and 400 |

   Treating titanium as stainless steel is a stand-in, because no Ti 6-4 heat capacity curve with a source is in this project. If the start temperature is right, the model peak is about twice the reported one. This points the same way as the test 330 hint above: the equilibrium peak is probably too high. It is not a clean test, for three reasons. The thermodynamic vent removes heat that the model keeps in the tank. The reported peaks sit within about 6 % of the supply pressure, and the flow is reported to stall there, so they may show the supply limit and not the natural peak. And every input is from a search summary. The main conclusion is not weakened by it: even the reported peaks are above the 345 kPa limit used in this project. No result has been changed.

   - Added 29 December, from search summaries only, not read:
      - TM-106293 (source B) is reported to have used transfer pressures of 20, 30 and 45 psia (138, 207 and 310 kPa) and inlet saturation pressures of about 5, 15 and 25 psia. Which test used which pressure was not found. It is also reported that only the warmest-wall run failed (238 R in one summary, 132 K in another, which agree with each other; our table has 232.3 R, or 129 K, so check the table by eye).
      - TM-106018 (source A) is reported to say that its equilibrium model matches the tests within measurement uncertainty, except in the initial wall cooldown, where it is conservative and overpredicts the pressure spike. This repeats the wording found on 23 December, this time without the wrong fluid.

   **What the transfer pressures do to the test 330 hint above (inference, not validation).** Test 330 stopped at 229.6 kPa, above its supply pressure, so its supply was 138 or 207 kPa, not 310 kPa. The hint assumed that tests 332 and 334 had a similar supply. That is not established:

   | Test | Model peak [kPa] | Model peak / supply, if 207 kPa | Model peak / supply, if 310 kPa |
   |---|---|---|---|
   | 332 | 310 | 1.50 | 1.00 |
   | 334 | 286 | 1.38 | 0.92 |

   Both fills succeeded. If they ran at 207 kPa, the model overstates their peaks by roughly 40 to 50 % or more. If they ran at 310 kPa, they show no overstatement at all. So the hint of 27 December is weaker than it was written, and it rests entirely on the supply pressure of these two tests. That is one number per test in TM-106293. The reported statement in TM-106018 is separate support for the same direction of bias, but gives no size. No result has been changed.

   - Added 30 December, from search results only, not read:
      - Direct PDF links for the two CRYOTE-2 downloads: [manuscript, NTRS 20210024691](https://ntrs.nasa.gov/api/citations/20210024691/downloads/TVS%20Augmented%20Injector%20Manuscript.pdf) and [slides, NTRS 20230010017](https://ntrs.nasa.gov/api/citations/20230010017/downloads/SCW%20CRYOTE2%20Presentation_Tesny_Final.pdf). The test matrix and the initial and boundary conditions are reported to be in Tables 3 and 4 of the manuscript.
      - The supply pressures of tests 330, 332 and 334 were searched for again and not found. They have to be read from the [TM-106293 PDF](https://ntrs.nasa.gov/api/citations/19940013013/downloads/19940013013.pdf).

   - Added 31 December, from a search summary of the 2023 GFSSP paper ([NASA PDF](https://www.nasa.gov/wp-content/uploads/2024/04/gfssp-nvfwithtvstankloading-cryo2023.pdf)), not read:
      - Run 20180403: fill valve opened at 803 s, pressure peak of 56 psia (386 kPa) at 890 s, transfer flow stalled.
      - Run 20180404: fill valve opened at 1237 s, peak of 58 psia (400 kPa) at 1351 s, transfer flow stalled. Flow through the thermodynamic vent started only at 1872 s. About 0.64 kg of nitrogen was vented through it, reported as about 0.4 % of the nitrogen loaded.
      - Start wall temperature and inlet temperature were not found again.

   **What this does to the 28 December estimate (inference, not validation).** If the vent times are right, the vent had not started when run 20180404 peaked, so heat removed by the vent cannot explain the gap between model and test in that run. The supply limit still can. The supply was reported at 379 kPa, and flow stops when the tank reaches the supply pressure, so a pressure-fed test cannot show a natural peak far above that value. The model has no such stop. The measured 386 and 400 kPa therefore do not show that the model peak of 743 to 837 kPa is too high: they are what a stalled fill would give in either case. Read the "about twice" of 28 December as undecided, not as evidence of overstatement. What the runs do support, if confirmed, is that these warm-wall fills reached the supply pressure and stalled, as the path criterion warns. The flow later restarted, which an equilibrium model with a fixed supply does not describe. No result has been changed.

   - Added 1 January 2027, from search summaries only, not read. No new test numbers were found:
      - The abstract of TM-106293 (source B, also listed as NTRS [19930065818](https://ntrs.nasa.gov/citations/19930065818)) is again reported to say that the equilibrium model agrees well overall but tends to overshoot during the initial wall cooldown of the warmer fills. This is the same direction of bias as before, still without a size.
      - New lead: a paper for the JANNAF 14th Liquid Propulsion Meeting, 2024, NTRS [20240003493](https://ntrs.nasa.gov/api/citations/20240003493/downloads/JANNAF_2024_akm_acl_final.pdf) (title, authors and content to confirm). It came up in a search for the CRYOTE-2 injector runs, so it may hold run data.
      - The start wall temperature and inlet temperature of runs 20180403 and 20180404, and the supply pressures of tests 330, 332 and 334, were searched for again and not found.

These would strengthen Validation 1. Please download the PDFs from NTRS and drop them in a `refs/` folder (not committed if large).

1. Moran, M.E., Nyland, T.W., Driscoll, S.L., "Hydrogen No-Vent Fill Testing in a 1.2 Cubic Foot (34 Liter) Tank", NASA TM-105273, 1991, NTRS 19920004183. Needed: the Appendix B wall mass of the small receiver and the Appendix C run table (pages 39 to 40), checked by eye, because the OCR is garbled. This would add 42 small-tank runs with a very different wall-to-volume ratio.
2. Chato, D.J., Moran, M.E., Nyland, T.W., NASA TM-103155, 1990, NTRS 19900016962. Needed: the receiver wall mass (not stated in the text, perhaps in a drawing or a companion report).
3. Taylor, W.J., Chato, D.J., NASA TM-104492, 1991, on improved thermodynamic modelling of the no-vent fill process (cited by source A; exact title not yet confirmed). Describes the equilibrium model used at Lewis.
4. Chato, D.J., NASA TM-102039, 1989, analysis of the 4.96 m3 tank no-vent fill. Cited by source A.
5. Hartwig, J., Hu, H., Styborski, J., Chung, J.N., "Comparison of cryogenic flow boiling in liquid nitrogen and liquid hydrogen chilldown experiments", Int. J. Heat Mass Transfer 88 (2015), doi:10.1016/j.ijheatmasstransfer.2015.04.102 (NTRS 20190007959 has no download). Needed: per-test LH2 and LN2 chilldown time and mass, for an LH2 version of Validation 2.
6. Hartwig, J., Darr, S., Asencio, A., "Assessment of existing two phase heat transfer coefficient and critical heat flux correlations for cryogenic flow boiling in pipe quenching experiments", Int. J. Heat Mass Transfer 93 (2016) 441 to 463. Cited as the basis of the correlation choice for v2. Title as cited in secondary sources; check it.
7. The npj Microgravity 2022 paper above: Figure 2 time histories, to check where the metered mass integration starts.

## Sensitivity study (model only, no test data)

Script: `scripts/run_sensitivity.py`. Results: `results/sensitivity.csv`, `figures/fig4_sensitivity.png`. Tests: `tests/test_sensitivity.py`.

This study uses no external data and is not validated. It shows how the equilibrium model responds to its inputs. It inherits the best-case bias of the model (Validation 1: real fills ran up to 26 % above the predicted pressure). Since 23 December every case is run with both criteria; columns starting `path_` in the CSV are the path criterion, and the end-criterion columns are unchanged. A "no chilldown needed" result is only meaningful in the `path_` columns. Pressure limits above the 400 kPa supply need a pump. CHV losses are a staircase in the number of cycles and are not monotonic; the flow-through band is the smooth trend. No structural feedback: wall mass is held fixed when the pressure limit changes.

## Peak scaling with wall mass (model only, no test data)

Script: `scripts/run_peak_scaling.py`. Results: `results/peak_scaling.csv`, `results/peak_break_even.csv`, `figures/fig9_peak_scaling.png`. Tests: `tests/test_path_check.py`.

The closed-form peak estimate is checked only against this project's own equilibrium model, which is verification, not validation: within 10 % when the peak is between about 350 and 900 kPa, up to 32 % high at 120 kg/m3 of aluminium. It says nothing when the peak is not in the gas phase (light or cold walls, where pressure simply rises to its end value). The measured size of the peak is still unchecked, so the break-even wall masses (14 to 32 kg/m3) are model results. If equilibrium overpredicts the peak, real break-even walls are heavier.

A small error was fixed at the same time: `min_flow_through` reported zero loss when the start temperature was within 0.5 K above the allowed wall temperature. No committed end-criterion number changed.
