# Rev 1 review, 26 December 2026

Everything here is calculated or simulated. Nothing has been printed, fired or flown.

**The safety check is not done.** An automatic filter stopped it before it gave a result. Have someone qualified in rocketry go through the design, the igniter circuit and the launch steps before a motor goes near it.

## Verdict

| Question | Answer |
|---|---|
| Can it be made? | On paper, yes. The plastic all prints on the H2D without supports. The metal parts have not been quoted |
| Will it go high enough? | About 55 m. Just over half the flights pass 55 m |
| Will it land? | About 99 in 100 in the simulator, if the claws block as much push as calculated |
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

## Strength

How many times the expected load each part should take.

| Part | Load | Margin | Wanted |
|---|---|---|---|
| Leg | Crooked landing, harder than 97 in 100 | 1.5, a rough estimate | 1.5 |
| Leg hinges on the tail | Hard landing | 2.4 | 2 |
| Leg hinges on the tail | Sideways landing | 2.08 | 2 |
| Tail | Motor and landing | 3.1 | 2 |
| Motor holder | Steering servo jammed | 2.4 | 2 |
| Leg clip | Rocket picked up by one foot | 4.7 (was 2.3) | 2 |
| Fin finger | Rocket picked up by one foot | 4.3 (was 2.2) | 2 |
| Aluminium ring | Motor push | 7.6 | 2 |

- **A leg should break about once in 140 landings.** A poor print would break in the crooked landing above, so pull-test every leg.
- Lift the rocket by its body, not by a foot. The clips are only meant to survive it once in a while.
- The tests leave out heat and repeated landings.

## Flights

1,440 flights in wind from 0 to 7 m/s:

| | |
|---|---|
| Landed well (under 4 m/s and still standing) | 99.0%. Below 4 m/s of wind 99.6%, above it 98.2% |
| Typical touchdown | 0.78 m/s. Two in three are under 1 m/s |
| Typical distance from the pad | 7.3 m. Below 4 m/s of wind 3.7 m, above it 21 m |
| Typical lean in the climb | 11 degrees |
| Tipped past 90 degrees on the way down | 1.5% |

What happens when something is off, 240 flights each:

| Change | Landed well |
|---|---|
| Claws 15% weaker | 98.3% |
| Claws 30% weaker | 93% |
| Claws half as strong | 65% |
| 40 g heavier | 98.3%, but only 49 m high |
| Legs open late, 15 m up | 95% |
| Wind up to 10 m/s | 96.7% |

Better sensors would not help: with perfect ones, an earlier version landed no more often.

## Fit

- Every wire, plug and strip of tape is in the model, and so is the flight computer with all its parts.
- Checked in eleven positions: legs folded, half open and open, claws shut and fully open, motor straight and tilted, fins dropping away. Nothing touches that shouldn't.
- Smallest gaps at full tilt: motor holder to ring 0.3 mm, claw servo to heat shield 0.4 mm, open claws to ring 0.45 mm. Prints can be 0.2 mm out, so check these by hand.
- The body has to come off to reach the USB socket.

## Only a test can settle

1. How much push the shut claws block, and whether they survive the heat.
2. Whether the fins survive beside a burning motor.
3. Whether the coin stops the first motor lighting the landing motor early. The landing fails if it doesn't.
4. Whether the rubber ring opens all four legs in the air.
5. How hard a real leg can be pushed before it breaks.
6. The real play in the servos and ball links.
7. Whether the battery holds up with all four servos moving.
8. The real weights.
