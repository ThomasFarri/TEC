# Lesson 10: What sets the pressure peak, and when chilldown can be skipped

Lesson 9 showed that a warm tank fails in the first few percent of the fill, not at the end. This lesson asks what sets the height of that peak. The answer is one short formula, and it changes which design inputs matter.

## 1. An energy balance for the early fill

Look at the tank while everything that enters boils. There is no liquid, only gas of mass m at temperature T, in contact with a wall at the same T. The wall began at T0.

Energy entering with the liquid, plus heat given up by the wall, becomes internal energy of the gas:

m h_in + M_w dH_w(T) = m u_g(T), with dH_w(T) = H_w(T0) - H_w(T).

Two points explain the symbols. Enthalpy h_in appears for the inflow because the liquid brings its flow work with it. Internal energy u_g appears for the gas because the tank is rigid and does no work. The small amount of gas present at the start is ignored.

Solve for the mass that has boiled when the wall has reached T:

m(T) = M_w dH_w(T) / (u_g(T) - h_in).

Now use the ideal gas law, p = m R T / V:

**p(T) = (M_w / V) R T dH_w(T) / (u_g(T) - h_in).**

This has a maximum. At the start T is high but dH_w is zero, so there is no gas. Later dH_w is large but T is low. The peak lies between, at the largest value of T dH_w(T) / (u_g(T) - h_in).

## 2. What the formula does not contain

Look for the design inputs in it.

- **Wall mass per unit volume, M_w / V:** directly proportional. This is the main lever.
- **Wall material:** through dH_w, the heat given up per kilogram.
- **Start temperature:** through dH_w.
- **Subcooling:** only through h_in, a small part of (u_g - h_in). This is the weak effect found in lesson 9.
- **Fill target:** absent. The peak has passed long before.
- **Pressure limit:** absent. The limit decides whether the peak is acceptable, not how high it is.

## 3. Worked example: LOX baseline

Take 1 m3, 40 kg of aluminium, 290 K and 5 K of subcooling. The maximum is at T = 126 K. There:

- dH_w = 135 kJ/kg, so the wall has given up 40 x 135 = 5.40 MJ.
- u_g - h_in = 197 kJ/kg, so m = 5400 / 197 = 27.4 kg.
- R = 8.314 / 0.032 = 260 J/(kg K), so p = 27.4 x 260 x 126 / 1 = 898 kPa.

The code gives 900 kPa with unrounded inputs, and the full model gives 874 kPa. The simple formula is 3 % high.

For LCH4 the same steps give 826 kPa against 758 kPa, 9 % high. Methane near saturation has a compressibility further below one.

Figure 9 compares the formula with the model for both fluids and materials. It is good to 10 % when the peak is between about 350 and 900 kPa. At 120 kg/m3 of aluminium it is 16 % high for LOX and 32 % high for LCH4, because at those pressures the gas is far from ideal. Below about 14 kg/m3 of aluminium the formula falls under the model points. There the gas peak is lower than the final pressure, so the pressure simply rises to its end value and the peak no longer matters.

## 4. When can chilldown be skipped?

Set the model peak equal to the 345 kPa limit and solve for wall mass:

| From 290 K | LOX | LCH4 |
|---|---|---|
| Aluminium | 14 kg/m3 | 16 kg/m3 |
| 304 stainless | 28 kg/m3 | 32 kg/m3 |

Steel can be about twice as heavy because it holds about half the heat per kilogram.

Is 14 kg/m3 light for a tank? Use a thin spherical shell of radius r and thickness t. Membrane stress is s = p r / (2 t). The mass is 4 pi r^2 t rho_w and the volume is 4/3 pi r^3, so

M_w / V = 3 rho_w t / r = 1.5 rho_w p / s.

Put in 14.2 kg/m3, 2700 kg/m3 and 345 kPa: s = 1.5 x 2700 x 345000 / 14.2 = 98 MPa.

So the tank avoids chilldown only if its whole cold mass is shell working at about 98 MPa. The 40 kg baseline works at 35 MPa on this measure. The NASA test tanks weigh 30 and 55 kg/m3. Real tanks carry bosses, flanges, supports and minimum-thickness walls, and all of that metal counts if it cools during the fill.

## 5. A neat cancellation

It is tempting to raise the pressure limit. Lesson 5 warned that a higher limit needs a heavier wall. Now that can be made exact, for an ideal shell.

The shell mass per volume is proportional to p_max. The peak is proportional to shell mass per volume. So the peak is proportional to p_max as well, and the ratio peak / p_max does not change. For a tank sized by pressure, raising the limit gains nothing on the peak.

The model confirms it. The break-even stress for LOX and aluminium is 98 MPa at 345 kPa and 97 MPa at 400 kPa.

There is a second reason not to rely on the limit. The supply is at 400 kPa. If the transfer is driven by supply pressure alone, inflow stops when the receiver reaches 400 kPa, whatever its walls can hold. Results above 400 kPa in figure 4 need a pump.

## 6. Reading the new figures 1, 2 and 4

**Figure 1.** The solid peak curve leaves the dashed end curve at about 175 K for LOX and 195 K for LCH4. Below that the two criteria agree. The solid curves cross 345 kPa at about 185 K and 200 K. Those are the chilldown targets.

**Figure 2.** On the end criterion LOX looks free up to 30 kg/m3. On the path criterion it already costs 1.1 % there. LOX and LCH4 flow-through bands now nearly coincide. The threefold methane penalty of the earlier drafts came from judging the end state.

**Figure 4, start temperature.** The required wall temperature is the same from 200, 250, 290 or 320 K. The start temperature sets how much heat must be removed to get there, not where "there" is. From 290 K, cooling the LOX wall to 185 K removes 3.7 MJ.

**Figure 4, material.** LOX loses 1.8 % with 40 kg of aluminium, 0.5 % with 40 kg of steel and 3.2 % with 118 kg of steel.

**The staircase again.** From 200 K, LCH4 CHV loses 1.3 %, more than the 0.8 % from 250 K. The 200 K tank misses the limit by about 1 kPa (346 against 345), but CHV can only respond with a whole cycle, and one cycle from a cold wall charges and vents a lot of propellant. A controller that stops flow early would lose almost nothing.

## 7. What goes wrong if the assumptions fail

**Instant heat transfer.** The formula lets the wall release its heat as fast as the liquid arrives. If boiling is slower, liquid collects, and later condenses vapour. The real peak is then lower and the break-even wall heavier. Search summaries of NASA reports point this way, but the size is not known and the PDFs could not be read. Treat 14 to 16 kg/m3 as a cautious figure, not a measured one.

**Whole wall at one temperature.** If the spray hits only part of the wall, only that part gives up its heat early. That also lowers the first peak, but leaves warm metal for later.

**Membrane shell.** The stress check ignores buckling, welds and minimum gauge. It shows how demanding the mass is. It is not a tank design.

**Verification only.** The formula was compared with our own model. Both share the equilibrium assumption, so their agreement is no evidence about a real tank.

## Self-test questions

1. Why does h_in appear for the inflow but u_g for the gas in the tank?
2. Use the formula to estimate the LOX peak for 20 kg/m3 of aluminium. The model says 468 kPa.
3. A colleague raises the limit from 345 to 400 kPa and thickens the shell to match. Why does the peak problem not improve?
4. Why must steel be compared at both equal mass and equal thickness?
5. The formula agrees with the model within 3 % for the LOX baseline. Does this validate the peak?

## Answers

1. Fluid crossing the boundary carries internal energy plus the flow work p v that pushes it in, which together are enthalpy. The gas inside a rigid tank does no work, so only internal energy is stored.
2. It is proportional to wall mass, so 900 x 20 / 40 = 450 kPa, 4 % low. The small initial gas mass, ignored in the formula, adds a little pressure.
3. Shell mass per volume rises in proportion to the limit, and the peak rises in proportion to shell mass. The ratio of peak to limit stays the same.
4. Steel holds half the heat per kilogram but is 2.96 times denser. The first effect wins at equal mass, the second at equal thickness. A real design is fixed by strength and lies between or beyond the two.
5. No. The formula and the model share the same equilibrium assumption. Validation needs a measured pressure history.

## Sources

Model results: results/peak_scaling.csv, results/peak_break_even.csv, results/sensitivity.csv, results/fig1_nvf_pressure_vs_wall_T.csv, results/fig2_loss_vs_wall_mass.csv, figures 1, 2, 4 and 9. NASA tank masses and volumes: TM-106018 and TM-106293, see VALIDATION.md. Background: Moran and Shapiro, Fundamentals of Engineering Thermodynamics (control volume energy balance); any mechanics of materials text for thin spherical shells.
