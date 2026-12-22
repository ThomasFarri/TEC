# Lesson 9: The path matters, not only the end state

This lesson corrects a mistake in the project. The model said that a warm oxygen tank could be filled with no chilldown if the supply was 10 K subcooled. The arithmetic was right and the conclusion was wrong. Finding out why teaches more than the original result did.

## 1. The question that was asked, and the one that should have been

The model asked: when the tank is 95 % full, is the pressure below 345 kPa? For LOX from a 290 K wall with 10 K of subcooling the answer is yes, 240 kPa.

A real tank has to pass through every state between empty and full. The right question is: is the pressure below the limit at every point? The answer is no. It reaches about 840 kPa.

Thermodynamics makes this easy to miss. The final equilibrium state depends only on the total mass and total energy, not on the order of events. That is why the end state is quick to compute. It is also why it tells you nothing about the route.

## 2. Why the pressure rises and then falls

At any moment the tank holds mass m and energy U, and

m u(rho, T) + m_w H_w(T) = U_0 + m_in h_in, with rho = m / V.

**Early.** Little liquid has entered and the wall is hot, so all of it boils and the gas is superheated. Then roughly p = m R T / V. Mass rises quickly in relative terms while T falls slowly, because the wall holds most of the energy. Pressure climbs.

**The peak.** Each kilogram also cools the wall, and the specific heat of aluminium falls as it gets colder, so T falls faster and faster. At some point the fall in T beats the rise in m.

**Late.** The gas reaches saturation. From here p = p_sat(T), and T falls towards the inlet temperature. More cold liquid condenses vapour and the pressure drops.

## 3. Worked example: LOX, 1 m3, 40 kg aluminium, 290 K, 10 K subcooled

The model finds the peak at about 23 kg added, with the tank at about 144 K.

Check it by hand. The gas constant of oxygen is 8.314 / 0.032 = 260 J/(kg K). With the 0.7 kg already in the tank, m is about 24 kg:

p = 24 x 260 x 144 / 1 = 899 kPa.

The model gives 842 kPa. The ideal gas value is 7 % high because dense oxygen near saturation has a compressibility below one. The hand estimate is enough to show that the limit is broken by more than a factor of two.

Now the timing: 23 kg out of about 1000 kg is 2 % of the load. The dangerous part of the fill is right at the start.

The supply is at 400 kPa. Once the tank reaches that, liquid stops flowing in, or flows back. The fill never gets to its comfortable final state.

## 4. Why subcooling does not help

Subcooling lowers h_in by about 1.7 kJ/kg for each kelvin of LOX. Over the whole 1000 kg load, 5 K extra is about 9 MJ, more than the 6 MJ in the wall. So it changes the final pressure a lot.

At the peak only 23 kg has entered. The same 5 K is then worth 23 x 8.7 = 0.2 MJ, against several MJ in the wall. So the peak only moves from 875 to 842 kPa. The load has plenty of cooling capacity, but it has not arrived yet.

What does help is removing wall energy first (chilldown), a lower starting temperature, or a lighter wall. On the path criterion, the wall must be below about 185 K for LOX and 200 K for LCH4.

## 5. The corrected results

| Charge-hold-vent loss, 5 K subcooling | End criterion | Path criterion |
|---|---|---|
| LOX | 0.44 % | 1.8 % |
| LCH4 | 1.4 % | 1.4 % |
| LH2 | 2.7 % | 4.6 % |

Methane does not change because CHV comes in whole cycles, and two cycles leave the wall at 188 K, cold enough for both tests. Its flow-through loss does rise, from 0.8 to 1.4 % up to 1.2 to 1.9 %.

## 6. A second trap: what is the loss for?

At 0 K subcooling the model reported a 5.5 % LOX "chilldown loss". Set the wall mass to almost zero and the loss is still 6.0 %. With no wall there is nothing to chill, so it cannot be chilldown.

The supply is saturated at 400 kPa, which is 105.7 K. The receiver limit of 345 kPa corresponds to 103.8 K. The liquid is simply too warm to sit in the receiver, even with a perfect tank. Venting boils some of it to cool the rest. The remedy is colder supply liquid, about 3 K of subcooling, not a colder tank.

The habit to keep: to test what causes a result, set the supposed cause to zero and see if the result goes away.

## 7. Does the evidence support the path criterion?

The NASA tests offer one check. Following the path for all 33 fills, the 32 that worked have model peaks of 366 kPa or less. Test 330, the only one that failed, has 647 kPa. The end criterion had predicted a comfortable 114 kPa for it.

This is encouraging, but be careful. One failure cannot set a threshold. The peak itself has not been compared with a measured peak.

There is also a known bias. Equilibrium assumes that the wall gives up its heat instantly to whatever fluid is present. In reality the heat takes time, and liquid may arrive faster than the wall can boil it. NASA reports appear to say that equilibrium models overshoot this early spike. So the end criterion is optimistic, the path criterion is probably pessimistic, and a range of 0.4 to 1.8 % for LOX is the honest answer.

## 8. How the mistake survived

All tests passed every night. They checked that the code did what it was designed to do, which is verification. None asked whether the success condition was the right one. The clue was in the validation data all along: test 330 failed on an early pressure spike, and the notes explained it away as something equilibrium could not see.

When a model disagrees with a test, check whether the model already contains the answer before blaming the missing physics.

## Self-test questions

1. Why does the final equilibrium state not depend on how the tank was filled?
2. Estimate the LCH4 peak from 290 K with 10 K subcooling, given 10.4 kg added, 0.3 kg initial gas and 150 K. The model says 734 kPa.
3. Why does 5 K more subcooling lower the final pressure a lot and the peak very little?
4. How do you show that the loss at 0 K subcooling is not caused by the wall?
5. Why is the path criterion probably pessimistic?

## Answers

1. Total mass and total energy fix the state of a closed volume at equilibrium. With constant inlet enthalpy and no heat leak or venting, both depend only on how much was added.
2. R = 8.314 / 0.016 = 520 J/(kg K). p = 10.7 x 520 x 150 = 835 kPa. The model is 12 % lower because methane near saturation is not an ideal gas.
3. Its cooling effect scales with the mass that has entered, which is the whole load at the end and about 2 % of it at the peak.
4. Set the wall mass to almost zero. The loss stays at about 6 %, so the wall is not the cause.
5. It releases all the wall heat instantly. Finite heat transfer spreads the boiling out, which gives incoming liquid time to condense vapour.

## Sources

Model results: results/path_check_loss.csv, results/path_check_nasa.csv, figures/fig8_path_check.png. Test data: NASA TM-106018 and TM-106293, see VALIDATION.md. The statement about overshoot comes from search summaries of these reports and still needs checking in the PDFs. Background: Moran and Shapiro, Fundamentals of Engineering Thermodynamics (transient analysis of control volumes).
