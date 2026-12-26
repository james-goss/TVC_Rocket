# Rev 1 review, 26 December 2026

Everything here is calculated or simulated. Nothing has been printed, fired or flown.

**The safety check is not done.** An automatic filter stopped it before it gave a result. Have someone qualified in rocketry go through the design, the igniter circuit and the launch steps before a motor goes near it.

## Verdict

| Question | Answer |
|---|---|
| Can it be made? | On paper, yes. The plastic all prints on the H2D without supports. The metal parts have not been quoted |
| Will it go high enough? | About 57 m. Two in three flights pass 55 m |
| Will it land? | About 99 in 100 in the simulator, if the claws block as much push as calculated. That only counts coming down softly and staying upright. It leaves out distance from the pad and bumping its own dropped fins |
| Is the motor rated for this? | **No.** Estes rates the F15-0 for rockets up to 539 g at lift-off, and this one is about 950 g. It is sold as a booster motor, not for landing. A qualified person has to settle this before any flight |
| Is there a backup? | No. If the landing motor, a claw, a leg or the electronics fails, it crashes |
| Is it strong enough? | On paper, yes. The legs have the least to spare |
| Will it take the heat? | Not known. Only a test firing can answer it |

## Fixed for rev 1

- **Claws:** one tip corner is trimmed. Shut, it used to dig about 0.3 mm into the fins.
- **Tail:** the leg hub is now part of it, so there is one less joint to work loose.
- **Fins:** the fingers that hold the legs shut are thicker, so they should not snap when the rocket is handled.
- **Leg test:** it now uses loads from 1,440 simulated landings, and Bambu's own figures for damp nylon.
- **Launch steps:** the first motor's igniter goes in last, the launch controller stays unplugged until everyone is clear, and a misfire has its own steps.

## Fixed after drawing every wire

- **Claw servo wire:** the heat shield would have pinched it. The motor holder now has a notch for it.
- **Wires and legs:** on their first route, the wires could have jammed a leg as it swung open. They now stay between the tail's beams, at least 5 mm from every leg.
- **Servo wires were too short** to reach the board, so four extension leads are on the parts list.
- **Leg clip:** the hook that holds each folded leg to the fins looked easy to snap. It is now twice as strong.
- **Fins** are carbon nylon instead of ASA Aero, which made their fingers twice as strong too.

## Changed after that

- **No coins.** The fins now have a solid printed floor, at least 4 mm thick, between the two motors. It cannot be left out by mistake. The tail's cone has a thicker tip instead of the other coin. Both are plastic and will char, so look at them after the first test firing.
- **Smoother shapes:** one rounded nose tip, curved leg hinges, tapered feet, rounded fins and black foil tape.
- **Calmer landings:** the landing burn now keeps 0.6 s of push in hand instead of 0.2 s.
- **Flying limits:** 5 m/s of wind or less, on level ground.
- **Easier to build:** no silicone, servo tester, calipers or meter, and the steering unit goes in over seven small steps.

## Strength

How many times the expected load each part should take.

| Part | Load | Margin | Wanted |
|---|---|---|---|
| Leg | Crooked landing, harder than 97 in 100 | 1.5, a rough estimate | 1.5 |
| Leg hinges on the tail | Hard landing | 2.5 | 2 |
| Leg hinges on the tail | Sideways landing | 2.09 | 2 |
| Tail | Motor and landing | 3.3 | 2 |
| Motor holder | Steering servo jammed | 2.4 | 2 |
| Leg clip | Rocket picked up by one foot | 5.2 | 2 |
| Fin finger | Rocket picked up by one foot | 4.3 | 2 |
| Aluminium ring | Motor push | 7.6 | 2 |

- **A leg should break about once in 350 landings** within the flying limits, and once in 110 in wind up to 7 m/s. Most of those had weak claws. A poor print would break in the crooked landing above, so pull-test every leg.
- Lift the rocket by its body, not by a foot. The clips are only meant to survive it once in a while.
- The tests leave out heat and repeated landings.

## Flights

1,440 flights each way. "Landed well" means it came down at under 4 m/s and stayed standing. It says nothing about height, distance or the dropped fins, so those have their own rows.

| | Flying limits: wind up to 5 m/s, nearly level ground | Tougher: wind up to 7 m/s, slopes up to 2 degrees |
|---|---|---|
| Landed well | 99.9% | 99.4% |
| Landed well, went over 50 m and came down within 5 m of the pad | 50% | 36% |
| The same, within 3 m | 28% | 22% |
| Typical touchdown, straight down | 0.74 m/s | 0.83 m/s |
| Typical touchdown, sideways | 0.83 m/s | 0.89 m/s |
| Both together | 1.20 m/s. 31% are under 1 m/s | 1.34 m/s. 23% are under 1 m/s |
| Typical distance from the pad | 4.7 m. One in ten is past 15 m | 7.5 m. One in ten is past 31 m |
| Typical height | 57 m. 94% pass 50 m | 57 m. 95% pass 50 m |
| Typical lean in the climb | 9 degrees | 11 degrees |
| Typical worst lean in the fall | 41 degrees | 43 degrees |
| Tipped past 90 degrees on the way down | 0.8% | 1.5% |

What happens when something is off, 240 flights each in wind up to 7 m/s:

| Change | Landed well |
|---|---|
| Claws 15% weaker | 98% |
| Claws 30% weaker | 93% |
| Claws half as strong | 65% |
| 40 g heavier | 99%, but half the flights then miss 50 m |
| Legs open late, 15 m up | 95% |
| Wind up to 10 m/s | 96% |

## Weak spots

- **The motor is overloaded.** The rocket is about 76% over the F15-0's rated lift-off weight. Its push is only about 1.5 times the rocket's weight, so it leaves the pad slowly.
- **The dropped fins stay too close.** Only the legs' rubber ring pushes them away. When their fall is modelled with tumbling and wind (`lab_sep_cda = 0.006`), they hang near the tail or come within 40 cm of the rocket in about 4 flights in 10. The simulator does not model a bump, so the landing figures leave this out. It needs fixing before any flight.
- **The simulator still has a small fifth servo** from the original leg latch, standing in for the fins letting go of the legs. It opens the legs about 0.04 s before the fins are clear. That is too short to change the landings, but a fin that jams is not modelled.

Better sensors would not help: with perfect ones, an earlier version landed no more often.

## Fit

- Every wire, plug and strip of tape is in the model, and so is the flight computer with all its parts.
- Checked in eleven positions: legs folded, half open and open, claws shut and fully open, motor straight and tilted, fins dropping away. Nothing touches that shouldn't.
- Smallest gaps at full tilt: motor holder to ring 0.3 mm, claw servo to heat shield 0.4 mm, open claws to ring 0.45 mm. Prints can be 0.2 mm out, so check these by hand.
- The body has to come off to reach the USB socket.

## Only a test can settle

1. How much push the shut claws block, and whether they survive the heat.
2. Whether the fins survive beside a burning motor.
3. Whether the printed floor in the fins stops the first motor lighting the landing motor early. The landing fails if it doesn't.
4. Whether the rubber ring opens all four legs in the air.
5. How hard a real leg can be pushed before it breaks.
6. The real play in the servos and ball links.
7. Whether the battery holds up with all four servos moving.
8. The real weights.
