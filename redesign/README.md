# Rocket redesign

A simpler version of the rocket, worked out on 24 December 2026. It is a **concept design**: shapes, sizes, weights and simulated flights. There are no print or order files yet, and nothing has been built or tested.

To see it in 3D, open `page/index.html` in a browser.

## What changed

| | Old design | Redesign |
|---|---|---|
| Length, nose tip to first motor | 639 mm | 584 mm |
| Weight at liftoff | about 970 g | about 910 g |
| Pieces, without electronics and motors | 153 | about 66 |
| Outside shells | 3 | 2 |
| Body joint | 2 joints, 12 screws, 12 inserts | 1 joint, 3 screws |
| Legs | fold up, held by a fifth servo and four locks | fold down, held by the drop-off fins, no locks |

The parts and sizes are in [PARTS.md](PARTS.md).

## Simulated landings (settings in `config/`)

| Case | Landed well |
|---|---|
| Wind 0 to 6 m/s | 98.8% of 420 flights |
| Wind 0 to 10 m/s | 93.2% of 280 flights |
| Airframe 12% heavier than planned, wind 0 to 6 m/s | 98.1% of 210 flights |

The longer design landed the same 98.8% in the same 420 winds. A separate, earlier set of 420 flights gave it 97.1%, so expect a point or two of luck either way. "Landed well" means under 4 m/s and still standing.

These numbers depend on guesses that only tests can settle, mainly how much thrust the claws really block and how fast the igniters are.

## Run it

From the repo root, with `lab_sim` built from every `.cpp` in `redesign/sim` (C++17, include `common`, `flight_software` and `sim`):

```
lab_sim redesign/config/calm_day.cfg replay 6293
```

`motors/` must be reachable from the folder you run in (link it from `firmware/motors`). The scripts in `tools/` still contain paths from the temporary folder they were written in.

## Still open

1. **Choose the flight computer.** The tray holds space for a board up to about 36 x 76 mm. It needs an IMU, barometer, GPS, four servo outputs, an igniter output for the landing motor and 7.4 V for the servos.
2. **Real CAD.** Printable and orderable files for every custom part.
3. **Port the software fixes** from `sim/flight_software` into `firmware/flight_software`, without the lab-only options.
4. **Parachute for the first climb tests.** This design has none, and the one-piece nose cannot eject one. The first flights need a separate test nose.
5. **Ground tests:** claw static fire, fin swing test, leg opening and drop test, gimbal check with a dummy motor, and the hot gas from the top of the landing motor.
