# Rev 1 review, 27 December 2026

Everything here is calculated or simulated. Nothing has been printed, fired or flown.

**The safety check is not done.** An automatic filter stopped it before it gave a result. Have someone qualified in rocketry go through the design, the igniter circuit and the launch steps before a motor goes near it.

## Verdict

| Question | Answer |
|---|---|
| Can it be made? | On paper, yes. The plastic all prints on the H2D without supports. The metal parts have not been quoted |
| Will it go high enough? | About 52 m. Two in three flights pass 50 m |
| Will it land? | About 92 in 100 inside the flying limits, in a test where every part is a bit wrong. 99 in 100 if every part works as designed. That counts coming down softly, not sliding sideways and staying upright, with bumps from the dropped fins included. It leaves out distance from the pad. Most of the fault sizes are guesses, so test the parts before trusting it |
| Is the motor rated for this? | **No.** Estes rates the F15-0 for rockets up to 539 g at lift-off, and this one is about 975 g. It is sold as a booster motor, not for landing. A qualified person has to settle this before any flight |
| Is there a backup? | No. If the landing motor, a claw, a leg or the electronics fails, it crashes |
| Is it strong enough? | On paper, yes, except that the dropped fins have less to spare than wanted on firm grass |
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
- **Calmer landings:** the landing burn plans to be down about 0.3 s before the motor runs out, using how strong it feels this motor is.
- **Less sideways slide:** the landing burn stops the drift about twice as hard. Total touchdown speed fell from 1.18 to 0.88 m/s on the same 720 days.
- **Fins dropped just before the top**, not just after, so the air helps pull them away. Touches fell from 62% to 45% of flights.
- **Motor tilt kept inside 10 degrees.** Slack in the joints took it up to 0.8 degrees past, where it could touch the tail. The software now stops asking at 9.3 degrees.
- **Flatter ledge for the claws.** The claws hold the first motor and fins by a ledge on the fin sleeve. It sloped 30 degrees, so a gust tipping the fins sideways could pry the claws open. It now slopes 8 degrees. Worked out with slippery parts, it holds 1.07 N·m of tipping instead of 0.24, and the worst simulated gust is 0.40. The small slope takes up about 0.3 mm of printing error and helps the claws let go.
- **Fins that stay lined up.** Only friction stopped the round fin sleeve turning, and a claw stopped it after 11.5 degrees. The leg clips slip off their horns at about 16. Two slots in the sleeve's top edge now slide up over the heat shield's two screw heads and stop it at about 1 degree. The screw heads are only 1.2 mm tall, so the fins must be pushed fully up. The gas grooves over the floor have about 18% less opening, and the floor is as thick as before.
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
| Leg horn on the fins | Rocket picked up by one foot | 17 | 2 |
| Screw slots in the fins | Fins twisted with 0.4 N·m, about 6 times a rough guess at the real spin | 5.7 | 2 |
| Leg horn on the fins | Dropped fins landing on soft grass | 2.1 | 2 |
| Leg horn on the fins | Dropped fins landing on firm, dry grass | **1.6, short of the target** | 2 |
| Aluminium ring | Motor push | 7.6 | 2 |

- **A leg should break about once in 500 good landings at worst**, counted on the standard test below. Crashes break legs far more often. A poor print would break in the crooked landing above, so pull-test every leg.
- Lift the rocket by its body, not by a foot. The clips are only meant to survive it once in a while.
- **The dropped fins land on their four leg horns, at about 25 m/s.** The first horns would have snapped even on soft grass (0.19). They are now thick at the root and slim at the tip. That is estimated to last on grass, but a poor print could still break, and hard ground was not tested. The thin fins had only a hand check. How hard the grass pushes is an estimate, so drop a printed set on your own grass before flying. Bend each horn and look for cracks before every flight, because a broken one could let a leg open on the way up.
- The stronger horns add 24 g. That costs about 4 m of height, and between 1 and 2 landings in 100 (56 more lost and 31 more saved, in 1760 flights).
- The tests leave out heat and repeated landings.

## Flights

480 flights each way, all on days the software was never tuned on. "Landed well" means it came down at under 4 m/s, slid sideways at under 3 m/s and stayed standing, with bumps from the dropped fins counted. The sideways limit is new. Before it, a fast slide counted as a pass if the rocket stayed upright. "Landed well" says nothing about height or distance, so those have their own rows.

**The standard test** gives every flight its own mix of faults, and never tells the flight computer: uneven motors, late igniters, a 1% chance the landing motor never lights, a 2% chance the first motor lights it early, leaky claws, a tired battery, loose joints, a shaken motion sensor, puffs of pressure at the height sensor, warm air and rougher gusts. `config/rev1.cfg` lists every size and marks it as measured or a guess. Most are guesses.

| | Standard test: wind up to 5 m/s, nearly level ground | Standard test: wind up to 7 m/s, slopes up to 2 degrees | As designed: wind up to 5 m/s |
|---|---|---|---|
| **Landed well** | **92.3%** | **89.2%** | 99.4% |
| Landed well when both motors light properly | 94.5% | 91.3% | 99.4% |
| Landed well, went over 50 m and came down within 5 m of the pad | 18% | 14% | 37% |
| The same, within 3 m | 8% | 7% | 21% |
| Typical touchdown, straight down | 1.1 m/s | 1.2 m/s | 0.8 m/s |
| Typical touchdown, sideways | 0.6 m/s | 0.7 m/s | 0.3 m/s |
| Both together | 1.4 m/s. 27% are under 1 m/s | 1.6 m/s. 24% are under 1 m/s | 0.9 m/s. 68% are under 1 m/s |
| Typical distance from the pad | 8 m. One in ten is past 19 m | 11 m. One in ten is past 30 m | 5 m. One in ten is past 13 m |
| Typical height | 52 m. 66% pass 50 m | 52 m. 65% pass 50 m | 52 m. 71% pass 50 m |
| Typical lean in the climb | 10 degrees | 12 degrees | 10 degrees |
| Typical worst lean in the fall | 53 degrees | 56 degrees | 42 degrees |
| Tipped past 90 degrees on the way down | 3.5% | 7.1% | 1.5% |

A second set of 400 days inside the flying limits, the ones on the [simulator page](https://james-goss.github.io/TVC_Rocket/), landed 93%, and another 800 landed 92%. Together that is 92% of 1680 flights. With every part twice as wrong, 45% landed well.

**These flights left from a 1.1 m launch rail. The rocket no longer uses one, and it makes no real difference.** Flown both ways on the same days, 480 for each wind limit, on the standard test:

| | With a rail | No rail |
|---|---|---|
| Landed well, wind up to 5 m/s | 90.2% | 91.5% |
| Landed well, wind up to 7 m/s | 88.5% | 88.5% |
| Typical height | 52 to 53 m | 52 to 53 m |

Why 89 of the 960 standard test flights failed:

| Reason | Flights |
|---|---|
| Slid in too fast sideways | 20 |
| The first motor lit the landing motor early | 16 |
| Came down too fast | 23 |
| The igniter smouldered and lit the landing motor more than 0.3 s late | 13 |
| The landing motor never lit | 6 |
| Tipped past 90 degrees in the fall | 6 |
| Came down softly but fell over or bounced hard | 5 |

Two in five are motors not lighting properly, which software can do little about. So the printed floor that shields the landing motor, and good igniters, matter a lot.

**The flight software was changed to cope.** On the same 480 days inside the flying limits, landings went from 82% to 95%. In stronger wind they went from 77% to 91%. That was with the 53 g fins. The changes:

- Each GPS reading corrects which way is up. The motor's shaking slowly spoils that, and it was the main cause of sideways slides.
- It keeps enough push to steer with while it is leaning.
- It learns how strong the motor is and how well the claws block, and times the burn from when it feels the motor light.
- It waits until the first motor's push has been gone for 0.1 s before it believes the motor has burnt out. One shaky reading used to fool it, and it stopped steering halfway up in about 1 flight in 50.
- It corrects its height for warm air.
- **It steers more gently, so the servos stop jittering.** The old steering was too strong for a printed mount that bends a little: it overcorrected, back and forth, all the way up. Now the servos move two thirds less in the climb and 40% less in the landing burn, and it lands just as often. On the 1360 days inside the flying limits, it landed 1275 times, against 1260 before, which is within luck. That was with the 53 g fins too.
- It updates the servos 200 times a second. At 50 they heard up to 0.02 s late, which made the overcorrecting worse. A shop's copy of the maker's data sheet lists 333. Whatever drives the real servos must be set to 200.

The changes rely on the simulator's idea of how a motor shakes the sensor, which has not been measured. A motor held down on a test stand with the board attached would show it.

These next ones are older, from before the standard test and the software change, with only one thing wrong at a time.

What happens when something is off, 240 flights each in wind up to 7 m/s:

| Change | Landed well |
|---|---|
| Claws 15% weaker | 99% |
| Claws 30% weaker | 95% |
| Claws half as strong | 74% |
| 40 g heavier | 99%, but half the flights then miss 50 m |
| Legs open late, 15 m up | 97% |
| Wind up to 10 m/s | 96% |
| Fins pushed off very weakly, wind up to 5 m/s | 99.6%, though 92% touch the rocket |

## Weak spots

- **The first motor is overloaded.** The rocket is about 81% over the F15-0's rated lift-off weight. It lifts off slowly, and is doing only about 5.3 m/s after 1.1 m. The F15-0 also bursts out of its top when it burns out, and only the printed floor keeps that off the landing motor.
- **Both motors stay F15-0.** The AeroTech E30 was looked at for the first motor. It would be doing 9.6 m/s after 1.1 m and has no published weight limit, but it needs a second kind of motor and new fins, and reached 50 m when this one reached 57 m. It landed no more often in the simulator, so it was turned down for simplicity.
- **Only tape holds the first motor in the fins.** When it bursts out of its top, the pressure pushes the hot case back out of the sleeve, and roughly half a bar would beat the tape. It needs a proper lock before any flight.
- **There is no launch rail, and no stand yet.** The rocket steers from the moment it lifts off. On its own feet it blows over in a steady wind of about 6 m/s (worked out), so it needs a stand that holds all four. The [US hobby safety code](https://nar.org/ModelRocketSafetyCode) asks for a launch rod, tower or rail, so a rocketry club has to agree to this first.
- **Estes doesn't sell the F15-0 for landing**, only for lifting off.
- **The dropped fins still tap the rocket in about 1 flight in 3.** The bump is usually under 1.5 m/s. About 1 flight in 700 fails because of it. By the time the landing motor lights they are at least 1.7 m away in 95% of flights. The model treats them as a ball, so it can't show a fin catching on a leg.
- **The simulator still has a small fifth servo** from the original leg latch, standing in for the fins letting go of the legs. It opens the legs about 0.04 s before the fins are clear. That is too short to change the landings, but a fin that jams is not modelled.
- **The simulator's `selftest` still checks the original rocket's numbers**, so nine of its checks fail on rev 1. They are weights, leg sizes, a leg lock and the old steering stop, none of which rev 1 shares.

Better sensors would not help: with perfect ones, an earlier version landed no more often.

## Fit

- Every wire, plug and strip of tape is in the model, and so is the flight computer with all its parts.
- Checked in eleven positions: legs folded, half open and open, claws shut and fully open, motor straight and tilted, fins dropping away. Nothing touches that shouldn't.
- Smallest gaps at full tilt: motor holder to ring 0.3 mm, claw servo to heat shield 0.4 mm, open claws to ring 0.45 mm. Prints can be 0.2 mm out, so check these by hand.
- The body has to come off to reach the USB socket.

## Only a test can settle

1. How much push the shut claws block, and whether they survive the heat.
2. Whether the fins survive beside a burning motor, and whether the horns survive landing on your grass.
3. Whether the printed floor in the fins stops the first motor lighting the landing motor early. The landing fails if it doesn't, and it is the biggest single cause of failure in the standard test.
4. Whether the rubber ring opens all four legs in the air, how hard it pushes the fins away, and whether a fin can catch on a leg. The plastic build can show this with no motors.
5. How hard a real leg can be pushed before it breaks.
6. How hard the claws really grip, and whether the printed slots fit the screw heads. Twist and pull the fins by hand on the plastic build, then check that they drop cleanly.
7. The real play in the servos and ball links.
8. Whether the battery holds up with all four servos moving.
9. The real weights.
