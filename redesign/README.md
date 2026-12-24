# Rocket redesign

A simpler version of the rocket, worked out on 24 December 2026. It is a **concept design**: shapes, sizes, weights and simulated flights. There are no print or order files yet, and nothing has been built or tested.

To see it in 3D, open `page/index.html` in a browser.

## What changed

| | Old design | Redesign |
|---|---|---|
| Length, nose tip to first motor | 639 mm | 639 mm |
| Weight at liftoff | about 970 g | about 920 g |
| Pieces, without electronics and motors | 153 | about 66 |
| Outside shells | 3 | 2 |
| Body joint | 2 joints, 12 screws, 12 inserts | 1 joint, 3 screws |
| Legs | fold up, held by a fifth servo and four locks | fold down, held by the drop-off fins, no locks |

The parts and sizes are in [PARTS.md](PARTS.md).

## Simulated landings (settings in `config/wind_to_7.cfg`)

All in wind of 0 to 7 m/s, on flights that were not used for tuning.

| | Final design | Short version before it |
|---|---|---|
| Landed well | 99.8% of 420 | 97.9% of 420 |
| Typical touchdown speed | 0.7 m/s | 1.7 m/s |
| Touchdowns under 1 m/s | 73% | 22% |
| Typical worst lean in a flight | 43 degrees | 61 degrees |
| Typical distance from the pad | 4 m | 12 m |
| Worst tenth of flights land further than | 20 m | 33 m |
| Height | 60 m | 62 m |

"Landed well" means under 4 m/s and still standing. 3 of the 420 flights leaned past 90 degrees near the top and recovered. In wind of 5 to 7 m/s it typically lands about 15 m from the pad.

With an airframe 12% heavier it landed 99.6% of 280 flights and reached 52 m.

These numbers depend on guesses that only tests can settle, mainly how much thrust the claws really block, how loose their linkage is, and how fast the igniters are. With a loose claw linkage (0.5 degrees of play, 0.4 degrees of zero error) it landed 95.5%.

## What changed in the software

1. **Brake early, then settle.** The landing burn slows it to about 0.7 m/s by 0.6 m up and holds that to the grass (`lab_plan`, `lab_flare`).
2. **The claws correct themselves** by comparing the push they feel with the push they asked for (`lab_trim`).
3. **Climb slightly into the wind**, so the wind carries it back over the pad (`lab_aim_*`). This needs the wind speed and direction typed in at the pad. The tests assume that reading is about 30% off in speed and 20 degrees off in direction.

## Ideas shown for approval, not in the design

| Idea | Effect in 420 flights | Cost |
|---|---|---|
| Interlocking claws | 99.8%, the same, with a careful build. 99.3% against 95.5% with a loose linkage | Same number of parts, a new claw shape, opens further (36 degrees, not 25) |
| Fold-out grid fins near the nose | Lean when the landing motor lights 11 degrees, not 38. No more landings | 4 fins, 4 pins, about 18 g, 3 m less height |

## Run it

From the repo root, with `lab_sim` built from every `.cpp` in `redesign/sim` (C++17, include `common`, `flight_software` and `sim`):

```
lab_sim redesign/config/wind_to_7.cfg replay 12007
```

`motors/` must be reachable from the folder you run in (link it from `firmware/motors`). The scripts in `tools/` still contain paths from the temporary folder they were written in.

## Still open

1. **Choose the flight computer.** The tray holds space for a board up to about 36 x 76 mm. It needs an IMU, barometer, GPS, four servo outputs, an igniter output for the landing motor and 7.4 V for the servos.
2. **Real CAD.** Printable and orderable files for every custom part.
3. **Port the software fixes** from `sim/flight_software` into `firmware/flight_software`, without the lab-only options. It also needs a way to type in the wind.
4. **Parachute for the first climb tests.** This design has none, and the one-piece nose cannot eject one. The first flights need a separate test nose.
5. **Ground tests:** claw static fire, fin swing test, leg opening and drop test, gimbal check with a dummy motor, and the hot gas from the top of the landing motor.
