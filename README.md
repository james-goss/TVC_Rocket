# TVC Rocket

> **This is the plastic build branch.** The print files, steps and tests are in [`plastic-build`](plastic-build/README.md). The real rocket is on `main`.

A small model rocket that flies up on one motor and lands itself, standing up, on a second one. It aims only for its own launch pad.

**[Fly it in the simulator](https://james-goss.github.io/TVC_Rocket/)**: opens in any web browser, no account needed.

**[Open the 3D model](https://claude.ai/artifact/WtmLHYzaL3hYGhHaGsNyfL)**: this one is private until its owner shares it.

<p align="center">
<img src="rev1/pictures/ready-to-fly.png" height="420" alt="Ready to fly: legs folded, fins on">
<img src="rev1/pictures/landed.png" height="420" alt="Landed: four legs open, fins dropped">
</p>

**Rev 1 is ready to print as a ground test piece, with no motors in it. It is not ready to fly.** Nothing has been built yet, and every number here comes from a computer. Have someone qualified in rocketry check it first. See [before it flies](#before-it-flies).

## How it works

1. **Up.** The first motor lifts it about 52 m. The fins steady it and hold the legs folded.
2. **Drop.** Just before the top, two steel claws let go of the first motor and its fins. One rubber ring snaps all four legs open.
3. **Down.** The second motor lights. It tilts to steer, and the claws close into its flame to control the push.
4. **Land.** It should touch down at about 1 m/s, or about 1.4 m/s when things go a bit wrong, counting the sideways part.

| Steering and claws | Wiring | Cut in half |
|:---:|:---:|:---:|
| <img src="rev1/pictures/claws-and-steering.png" height="300" alt="Landing motor, four servos and two steel claws"> | <img src="rev1/pictures/wiring.png" height="300" alt="Every wire between the servos, battery, igniter and board"> | <img src="rev1/pictures/cutaway.png" height="300" alt="Cutaway showing both motors, the battery and the board"> |

<p align="center"><img src="rev1/pictures/flight-controller.png" width="520" alt="The 72 mm round flight computer"></p>

## Rev 1 against the original

Both flown in the same simulator on the same 480 days, with wind from 0 to 7 m/s and every part working as designed.

| | Original | Rev 1 |
|---|---|---|
| Landed well | 69% | **99%** |
| Landed well in 5 to 7 m/s wind | 41% | **98%** |
| Typical touchdown speed, straight down | 2.1 m/s | **0.8 m/s** |
| Typical distance from the pad | 17 m | **7 m** |
| Typical height | 53 m | 52 m |
| Pieces, counting every screw but not wires or tape | about 150 | **58** |
| Printed parts | 16 | **8** |

It is 639 mm tall, 79.5 mm across and about 975 g ready to fly.

### When things go a bit wrong

Real parts are never quite as designed. So the standard test gives every flight its own mix of faults: uneven motors, late or dud igniters, leaky claws, a tired battery, loose joints, a shaken motion sensor and rough air. The flight software is never told.

| Rev 1, at least 480 flights each | Wind up to 5 m/s, nearly level ground | Wind up to 7 m/s, slopes up to 2 degrees |
|---|---|---|
| As designed | 99% | 99% |
| **Standard test: everything a bit wrong** | **92%** | **89%** |
| Everything twice as wrong, 240 flights | 45% | not tested |

"Landed well" means it came down at under 4 m/s, slid sideways at under 3 m/s and stayed standing. **The 92% is a better guide than the 99%.** But most of the fault sizes are guesses until parts are tested, so the real rate could be higher or lower. [What was guessed](rev1/config/rev1.cfg) is marked line by line.

## Build it

- **Print at home:** eight parts, none needing supports. Carbon nylon for everything except the body, which is ASA Aero so the GPS can see out.
- **Order:** two steel claws, one aluminium ring, one steel heat shield and the circuit board.
- **Buy:** two Estes F15-0 motors per flight, four KST X08H Plus servos, four servo extension leads, a small battery and screws.

The full list is in [PARTS.md](rev1/PARTS.md). The 29 assembly steps are in the Build it tab of the [3D model](https://claude.ai/artifact/WtmLHYzaL3hYGhHaGsNyfL).

## Before it flies

1. **Settle the motor.** Estes rates the F15-0 for rockets up to 539 g, and this one is about 975 g. It is also not sold for landing. The design keeps it for both jobs, so someone qualified has to approve that before any flight.
2. **Drop-test the plastic build.** With no motors, push the fins fully up so their two slots go over the heat shield's screw heads. Twist and pull them: they should turn no more than about 1 degree, and the claws should hold them. Then check that all four legs open and the fins fall clear without catching. In the simulator they tap the rocket in about 1 flight in 3. Then drop the fins alone from as high as you can onto your grass, and check the horns for cracks.
3. **Someone qualified checks everything**: the design, the igniter circuit and the launch steps. The automatic safety check never finished.
4. **Test-fire the claws.** How much push they block has never been measured, and every landing number depends on it. Shut, they should let about 15% past. Above 28%, don't fly it.
5. **Test on the ground:** pull-test every leg, and check that the legs open, the fins drop and the steering moves freely.
6. **Check the circuit board.** Someone who knows electronics should look at it before it is ordered.
7. **Move the flight software onto the board.** So far it only runs in the simulator. It also has to hold all four servos at their middle when it switches on, and beep once the arming pin is out: the build guide counts on both.
8. **Fly in 5 m/s of wind or less, on level, open ground, with everyone well back.** Stronger wind and sloping ground cause most of the hard landings. There is no parachute, so a failed landing is a crash. Check the launch rules with a local rocketry club first.

The numbers and the weak spots are in [REVIEW.md](rev1/REVIEW.md).

## What's here

| Folder | What's in it |
|---|---|
| [`rev1/`](rev1/README.md) | The current rocket: 3D model, parts list, review, simulator and settings |
| [`docs/`](docs) | The simulator as one web page: 400 flights to watch in 3D |
| [`hardware/flight-controller/`](hardware/flight-controller/README.md) | The circuit board, in KiCad, with files ready to order |
| [`hardware/`](hardware/README.md), [`firmware/`](firmware/README.md) | The original rocket, kept for reference. Rev 1 still uses its motor data |
