# TVC Rocket Firmware

> This is the original rocket's software, kept for reference. The current simulator and flight software are in [`rev1/sim/`](../rev1/README.md).

![A simulated flight: up on one motor, down on the other, landing on its legs](docs/flight.gif)

Flight software and a 6-DOF simulator for a propulsive landing model rocket, in the style of
BPS.space Scout and Project Horizon's Eagle. One Estes F15 goes up, a second F15 stacked on top
lands it, steering with a gimbaled motor mount and thrust blocker claws that throttle the landing motor.

The rocket in the sim is the real CAD: mass, inertia, every joint and linkage come from the Fusion
model described in [`hardware/`](../hardware/README.md).

**91% good landings** over 1000 random flights, with realistic servos, sensors, wind and ground,
landing a median of 8 m from the pad (no RTK GPS).

## How it lands

The flight software is one short file (`flight_software/flight_computer.cpp`) and is kept apart
from the physics so it can run on the real flight computer.

1. **Pad:** average the sensors for two seconds to learn the gyro bias and which way is up.
2. **Boost:** PD control on the gimbal keeps the nose up, leaning at most 4° to head back over
   the pad.
3. **Coast:** fly the F15 thrust curve forward and light the landing motor when the planned burn
   would only just stop it at the ground. If it'll be tipped way
   over, wait a moment for the tumble to swing back. The legs let go once it is falling at 3 m/s.
4. **Landing burn:** the claws follow a braking curve (falling too fast, open them, too slow,
   close them), and the gimbal leans to fly back toward the pad, easing off near the ground so
   the legs don't touch down sliding.

Attitude comes from the gyro, altitude from the accelerometer and barometer, velocity from
the accelerometer corrected by GPS, and position from adding up the velocity. Everything that didn't measurably help got cut.

## Electronics the sim assumes

| | |
|---|---|
| Sensors | BMI088 or ICM-42688-P IMU, MS5611 or BMP390 barometer, u-blox M9/M10 GPS |
| Servos | 5x KST X08H Plus: two for the gimbal, two for the blocker claws, one for the leg keeper |

## Run it

Needs g++ and make (MSYS2 UCRT64 works on Windows).

```
make
./tvc_sim                    # one flight, writes flight.csv
./tvc_sim random             # one flight with random wind, motors, igniters...
./tvc_sim montecarlo 1000    # 1000 random flights, writes montecarlo.csv
./tvc_sim selftest           # checks the CAD model: tvc, blocker, legs, mass, hardware
python tools/view.py         # watch flights in 3D (flies the sim live)
python tools/plot.py         # plots of the last flight
```

Every number lives in `rocket.cfg`, which explains each one, so trying a new design needs no
recompiling. `python tools/view.py --web` saves flights and the rocket into `docs/`, for hosting the
viewer on GitHub Pages.

After a CAD change, run `tools/export_cad.py` inside Fusion, then `tools/build_vehicle.py` and
`tools/make_flight_maps.py`.

`validation/compare_rocketpy.py` checks the physics against RocketPy: same apogee to the
centimeter, and a finless rocket tips over at the same moment in both.

## What's in here

```
flight_software/   the firmware: states, estimating, steering, landing burn, servo maps
common/            shared maths, motor curves, config, CAD vehicle loader
sim/               physics, linkages, hardware and sensor models, the flight loop, Monte Carlo, self-test
vehicle/           the rocket from the CAD: vehicle.json and one mesh per moving part
motors/            Estes F15 thrust curve
tools/             viewer, plots, CAD export and build, aero and control-loop checks
validation/        comparison against RocketPy
docs/              the 3D viewer, the ascent tumble analysis
```

## Things the sim taught me

- **No fins means it tumbles between the two burns,** and wind makes it worse. Most failures left
  are flights the wind flipped nearly upside down before the landing motor lit.
- **Landing close to the pad costs landings.** Holding over the pad in wind means flying at an
  angle to the air, and without fins that makes the coast tumble worse. Steering back in the
  landing burn is free (13.7 m to 10.2 m at 96%); the 4° boost lean gets it to about 6 m for a few percent.
- **The thrust blockers are what make it work.** Without them the landing is at the mercy of the igniter
  timing (about ±180 ms), and the best I got was 42%.
- **Wide legs beat strong legs.** Touchdowns are gentle (about 2 m/s); tipping over is what kills
  landings.
- **Keep the CG low.** Raising it 5 cm drops landings from 95% to under 60%. The aero numbers for
  falling tail first are still guesses, so this needs a drop test.
- **Fly on calm days** (under about 4 m/s) from a flat, mown field.

Ideas came from BPS.space (Scout E and F), Project Horizon's Eagle, Landing-Rocket-Sim, and
Apollo's descent guidance.
