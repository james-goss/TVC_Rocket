# Manufacturing and feasibility review, 25 December 2026

Everything here is calculated, simulated or measured in the CAD. Nothing has been printed, built, fired or flown.

**The safety check is not done.** It was started and an automated filter stopped it before it gave any result. Do not treat this design as checked. Have someone qualified in rocketry go through the design, the arming and igniter circuit and the build steps before a motor goes anywhere near it.

## Verdict

| Question | Answer |
|---|---|
| Can it be made? | On paper, yes. All plastic prints on the H2D. The metal parts have not been quoted |
| Will it go high enough? | About 55.7 m in the simulator at 940 g |
| Will it land? | About 99% in the simulator, if the claws block as much thrust as calculated. That has never been measured |
| Is it strong enough? | On paper, for about 99 in 100 landings. The legs have the least to spare |
| Will the heat be all right? | Not known. This is the biggest risk, and only a test firing can answer it |

## Strength

Factors are how many times the load each part should take. Loads come from 1,050 simulated landings, foot friction included.

| Part | Load | Factor |
|---|---|---|
| Leg, crooked landing (97 in 100 are softer) | 38 N, in all directions at once | 1.56 (1.5 wanted, rough estimate) |
| Leg, the way it opens | gives at about 68 N | |
| Leg, sideways | gives at about 48 N | |
| Leg hub, hard landing | 42 N on a foot | 2.71 (2 wanted) |
| Leg hub, sideways landing | 23 N on a foot | 2.07 |
| Tail | motor and landing | 4.3 |
| Motor holder, steering servo jammed | 47 N | 2.23 |
| Aluminium ring | motor push | 7.6, bends 0.09 mm |

- About 1 landing in 100 fails or pushes a leg past its estimated strength.
- The first one-piece legs gave at only 14 N sideways. Their loads had left out foot friction.
- Heavier, stiffer legs (57 g) do not help: they get hit harder, use the same share of their strength, and cost 3 m of height.
- A poor print of the leg would break in the crooked landing above, so print slowly with dry filament and pull-test every leg.
- These tests leave out heat and repeated landings. Break one real leg to check them.

## Fit

- Every pair of moving parts was measured with the motor tilted 10.5 degrees in eight directions, claws open and shut, legs folded to open, and the fins falling.
- The one-piece legs were checked from folded to open, and with the motor tilted: they touch only the rubber ring that opens them.
- Tightest gaps: claw to ring 0.29 mm (claws fully open), rod to ball stud 0.40 mm, tail to landing motor 0.47 mm. Printed parts can be 0.2 mm out, so check these by hand.
- The flight software limits the motor to 10 degrees of total tilt, because at 14 degrees it would hit the tail.
- If a leg stays fully shut, the falling fins could hit it. The rubber ring should have it open by then.
- Designed play: 0.2 to 0.35 mm at the claw tips and 0.07 mm at the nozzle.

## Printing

- No printed part needs supports, and nothing plastic is drilled.
- In the print files every part is closed, and each leg carries its two hollows.
- No servo or servo screw is cut. Two ball studs are still cut to 2.5 mm and the four rod ends to 12.5 mm.
- To fit the claw servos whole, the heat shield and landing motor sit 2 mm lower. The servo ear is 0.4 mm above the shield. By hand calculation that adds 1 to 3 C, leaving out radiation and leaking gas, so check it in the test firing.
- The body is 319 mm tall in a 325 mm printer, so there is no room for a raft.
- The aluminium ring stays metal because nylon bent about three times as far cold, and nine times as far hot.

## Weight and flights

The latest design, with one-piece legs (942 g), landed 99.4% of 1,050 flights in wind up to 7 m/s: 55.7 m typical height, 3.5 m from the pad, 0.73 m/s touchdown, 41 flights tipped past 90 degrees. The rest of this section is how the earlier designs compared.

The first full CAD weighed 989 g and reached only 45 m. The trim took off about 72 g: a smaller battery, thinner tail walls, slimmer legs and flat steel lids.

1,400 flights each on the same days, wind 0 to 7 m/s:

| | Version 16, old weights | CAD weights |
|---|---|---|
| Landed well | 99.1% | 98.9% |
| Tipped past 90 degrees in the air | 24 (1.7%) | 35 (2.5%) |
| Typical worst lean | 43 degrees | 43 degrees |
| Typical distance from the pad | 5.5 m | 5.7 m |
| Typical touchdown | 0.74 m/s | 0.71 m/s |
| Touchdowns under 1 m/s | 72% | 74% |
| Typical height | 60 m | 57 m |

The landing rates are the same within luck. The CAD tips over a little more often because it balances about 9 mm lower.

Tried against the tipping, 1,400 flights each: 6 or 12 g in the nose tip (36 and 35 tipped), 8% bigger fins (38), both (49), and five calmer climb settings (24 to 40). The best of those, stronger damping, tipped 60 against 79 times in 2,800 flights but landed 98.5% against 98.9%, so it was left out.

### After the printed parts were made simpler

The simple shapes first came out 26 g heavier: 53 m high and 95 of 2,100 flights tipped over. A shorter leg socket, a shorter thick band in the tail, thinner tray posts and a thinner motor tube took 13 g back off. 2,100 flights each on the same days, wind 0 to 7 m/s:

| | Before (917 g) | Simple shapes (943 g) | Simple and slimmed (930 g) |
|---|---|---|---|
| Landed well | 98.9% | 98.7% | 98.7% |
| Tipped past 90 degrees in the air | 66 | 95 | 77 |
| Typical height | 57 m | 53 m | 55 m |
| Typical distance from the pad | 4.3 m | 3.2 m | 3.8 m |
| Touchdowns under 1 m/s | 74% | 71% | 74% |

The landing rates are the same within luck. About half of the flights top 55 m.

Tried and left out: printing the same shapes less solid (the leg knuckle fell to a factor of 1.35 at 25% infill). The tail's thick band must not start higher than about 92 mm: at 94 mm the factor drops to about 1.4.

### Would better sensors help?

No. With every sensor perfect it landed 98.5% of 2,100 flights, against 98.9% with the chips chosen. Losing GPS costs the most: 97.4%, 7 m from the pad and a harder touchdown.

## What could be simpler

- **M2 screws:** two lengths, 4 and 6 mm.
- **Coins:** plain metal discs would do the same job.

## Only a test can settle

1. How much thrust the shut claws block, and whether they survive the heat.
2. Whether the white plastic sleeve survives beside a burning motor. It softens near 85 C.
3. Whether the coin stops the first motor lighting the landing motor early. The landing fails if it does.
4. Whether the rubber ring opens all four legs in the air.
5. How hard a leg can be pushed before it breaks, both ways.
6. Real play in the servos and ball links.
7. Whether a 300 mAh battery holds up with all four servos moving.
8. Real part weights. The hub's 123 g depends on how the slicer fills it.
