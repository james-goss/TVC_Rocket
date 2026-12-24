# Manufacturing and feasibility review, 25 December 2026

Everything here is calculated, simulated or measured in the CAD. Nothing has been printed, built, fired or flown.

**The safety check is not done.** It was started and an automated filter stopped it before it gave any result. Do not treat this design as checked. Have someone qualified in rocketry go through the design, the arming and igniter circuit and the build steps before a motor goes anywhere near it.

## Verdict

| Question | Answer |
|---|---|
| Can it be made? | On paper, yes. All plastic prints on the H2D. The metal parts have not been quoted |
| Will it go high enough? | About 57 m in the simulator at 917 g |
| Will it land? | About 99% in the simulator, if the claws block as much thrust as calculated. That has never been measured |
| Is it strong enough? | The legs and holder meet a factor of 2 at 100 N on one foot. At 176 N, about the hardest 1% of simulated landings, only 1.14 to 1.18 is left |
| Will the heat be all right? | Not known. This is the biggest risk, and only a test firing can answer it |

## Strength

| Part | Load | Factor (2 wanted) |
|---|---|---|
| Tail leg hinge | 100 N / 176 N on one foot | 2.09 / 1.18 |
| Leg knuckle | same | 2.04 / 1.15 |
| Electronics tray | same | 2.01 / 1.14 |
| Leg tube, 12 x 10 mm | same, by hand | about 2.6 / 1.5 |
| Motor holder, steering servo jammed | 47 N | 2.03 |
| Aluminium ring | motor push | 7.6, bends 0.09 mm |

- The leg tube figure uses a lengthways strength from a similar tube. Hang 10 kg on a spare piece before trusting it.
- These tests leave out heat, repeated landings and weak print layers. Break one real leg to check them.
- **Glue:** no leg joint relies on it. An M2 screw locks each tube, and the epoxy only takes up the slack.

## Fit

- Every pair of moving parts was measured with the motor tilted 10.5 degrees in eight directions, claws open and shut, legs folded to open, and the fins falling.
- The fins and legs no longer clip: 4.7 mm to the leg tubes, 6.8 mm to the tail, 9.1 mm to the feet.
- Tightest gaps: claw to ring 0.29 mm (claws fully open), rod to ball stud 0.40 mm, tail to landing motor 0.47 mm. Printed parts can be 0.2 mm out, so check these by hand.
- The flight software limits the motor to 10 degrees of total tilt, because at 14 degrees it would hit the tail.
- If a leg stays fully shut, the falling fins hit its foot. The springs should have it open by then.
- Designed play: about 0.3 mm at the foot, 0.2 to 0.35 mm at the claw tips and 0.07 mm at the nozzle.

## Printing

- Knuckles, tray and feet need no supports. The tail, holder and fins need a few small ones.
- The body is 321 mm tall in a 325 mm printer, so there is no room for a raft.
- The aluminium ring stays metal because nylon bent about three times as far cold, and nine times as far hot.

## Weight and flights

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

## What could be simpler

- **M2 screws:** three lengths. Buying only 8 mm and cutting them down leaves one kind to order.
- **Leg stops:** they stick out in flight. Making them shorter puts more force on the tail, and the shorter version failed its strength test.

## Only a test can settle

1. How much thrust the shut claws block, and whether they survive the heat.
2. Whether the white plastic sleeve survives beside a burning motor. It softens near 85 C.
3. Whether the steel lid stops the first motor lighting the landing motor early. The landing fails if it does.
4. Whether the leg springs open all four legs in the air.
5. How the feet squash: 7 to 8 kg on a kitchen scale.
6. Real play in the servos and ball links.
7. Whether a 300 mAh battery holds up with all four servos moving.
8. Real part weights. The tail's 123 g depends on how the slicer fills it.
