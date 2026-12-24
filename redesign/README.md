# Rocket redesign

A simpler version of the rocket, worked out on 24 December 2026. The CAD is drawn (`cad/`) and reviewed on paper ([REVIEW.md](REVIEW.md)). Nothing has been printed, built or tested, and **the safety check is not done**.

The files in `cad/` are the source of the 3D Builds model called Landing rocket. `cad/ready-to-fly.png` and `cad/landed.png` show it. The older concept is in `page/index.html`.

## What changed

| | Original | Redesign |
|---|---|---|
| Length, nose tip to first motor | 639 mm | 639 mm |
| Weight at liftoff | 947 g | about 930 g |
| Pieces, without motors | about 150 | 84, counting every screw |
| Printed parts | 16 | 13 |
| Servos | 5 | 4 |
| Outside shells | 3 | 2 |
| Body joint | 2 joints, 12 screws, 12 inserts | 1 joint, 3 screws |
| Legs | fold up, held by a fifth servo and four locks | fold down, held by the drop-off fins, no locks |
| Claws | machined ceramic, moved by links | interlocking 3D printed steel, straight on the servos |

The parts and sizes are in [PARTS.md](PARTS.md).

## Original against redesign, in the simulator

700 flights each on the same days, wind 0 to 7 m/s, in the corrected simulator. The original flies its own software and settings (`config/original_to_7.cfg`). The redesign is Version 16, `config/v16.cfg`. Version 15 is `config/wind_to_7.cfg`.

| | Original | Redesign |
|---|---|---|
| Landed well | 71.0% | 99.3% |
| Landed well, wind 0 to 3 / 3 to 5 / 5 to 7 m/s | 81% / 76% / 49% | 99.7% / 99.5% / 98.4% |
| Tipped past 90 degrees in the air | 700 of 700 | 12 of 700 |
| Typical worst lean in a flight | 177 degrees | 43 degrees |
| Typical distance from the pad | 18 m | 5 m |
| Typical distance, wind 5 to 7 m/s | 40 m | 24 m |
| Worst tenth of flights land further than | 44 m | 28 m |
| Typical touchdown speed | 2.1 m/s | 0.7 m/s |
| Touchdowns under 1 m/s | 12% | 72% |
| Typical height | 53 m | 60 m |

"Landed well" means under 4 m/s and still standing. A second set of 420 flights gave the redesign 98.8%, so about 99% is the fair number. The comparison is kind to the original: it ignores that its claw servos sit beside the exhaust, about 26 mm below the nozzle. In the simulator the original was designed with, it lands 82% of 280 flights.

## With the CAD's real weights

`config/v16_cad.cfg` flies the CAD's weights and its slightly bigger fins. With the simple printed parts of 25 December it landed 98.7% of 2,100 flights, typically reaches 55 m, and tipped past 90 degrees in 77 flights. The tables are in [REVIEW.md](REVIEW.md).

## Version 16 against Version 15

420 fresh flights each on the same days, wind 0 to 7 m/s. Version 15 needed the wind typed in at the pad. Version 16 does not.

| | Version 15 | Version 16 | Version 16 with both add-ons |
|---|---|---|---|
| Landed well | 99.5% | 98.8% | 99.5% |
| Total servo movement in a flight | 1007 degrees | 510 degrees | 516 degrees |
| Typical worst lean | 43 degrees | 42 degrees | 21 degrees |
| Tipped past 90 degrees | 8 | 10 | 3 |
| Typical distance from the pad | 4.5 m | 4.2 m | 2.5 m |
| Typical distance, wind 5 to 7 m/s | 16 m | 22 m | 14 m |
| Typical height | 61 m | 60 m | 54 m |

**Decided: no add-ons.** Version 16 stays simple. What was tried: two side fans in cross tunnels (centres 288 and 330 mm up, 38 mm across, about 17 g of push each) and four fold-out grid fins (hinge 358 mm up). Settings are in `config/v16_with_addons.cfg`.

Harder cases, 140 flights each, without and with the add-ons: 50 g heavier 99.3% and 99.3% (52 m and 48 m high), claws 15% weaker 97.9% and 99.3%, twice the play in every joint 98.6% and 99.3%. Add-ons at half strength: 100%, 25 degrees of lean.

Why it leans on the way down: with the legs open and no motor burning, the air pushing on the leg tubes tips it to about 30 to 40 degrees, even with no wind. Software alone cannot fix that.

These numbers depend on guesses that only tests can settle, mainly how much thrust the claws really block, how loose their linkage is, and how fast the igniters are. With a loose claw linkage (0.5 degrees of play, 0.4 degrees of zero error) the interlocking claws landed 99.3% and the plain claws 95.5%, which is why the interlocking ones were chosen.

## What changed in the software

1. **Brake early, then settle.** The landing burn slows it to about 0.7 m/s by 0.6 m up and holds that to the grass (`lab_plan`, `lab_flare`).
2. **The claws correct themselves** by comparing the push they feel with the push they asked for (`lab_trim`).
3. **One gentle planned curve** (`lab_guide`) replaces chasing the pad: lean a little into the wind on the climb, a little the other way in the landing burn, and stop over the pad. The aim point is always the launch pad.
4. **It works out the wind itself** (`lab_feel_wind`) from the sideways push it feels in the climb. No wind meter and nothing to type in. If the air numbers behind this are 40% off, landings stay at 99% or better.
5. **Calmer steering**: lower gains, a slow correction for steady wind (`lab_ki`), a limit on how fast the aim may swing (`lab_turn`), and no steering until the landing motor is felt pushing (`lab_felt`).

## Decided on 24 December 2026

- **Interlocking claws: in.** They hold the first motor at 35.5 degrees and open to 40 to let it go. To make room, the grip collar and fins sit lower, the tail wall ends 9 mm higher and the gimbal ring has four notches. The claws may only open to 40 degrees with the gimbal centred (within about 5 degrees), or they touch the ring.
- **Side fans and fold-out grid fins: out.** They cut the lean, but add too much to the rocket. The simple Version 16 is the design.
- **Wind meter: out.** Too fiddly and unreliable. The rocket works out the wind itself.

## Run it

From the repo root, with `lab_sim` built from every `.cpp` in `redesign/sim` (C++17, include `common`, `flight_software` and `sim`):

```
lab_sim redesign/config/v16.cfg replay 74136
```

`motors/` must be reachable from the folder you run in (link it from `firmware/motors`). The scripts in `tools/` still contain paths from the temporary folder they were written in.

## Next steps

In this order, so the biggest unknowns are settled before money goes into the rest.

1. **A safety check by someone qualified in rocketry**, before anything is built around a motor.
2. **Claw test firing**, on a simple stand that still has to be designed. Measure how much thrust the closed claws really block, whether they move freely when hot, and how much steel is lost. Every landing number depends on this.
3. **Flight controller.** The schematic is drawn (`hardware/flight-controller`). Next is the layout: a 72 mm round board. This can run alongside steps 1 and 2.
4. **Prints**: one leg and hinge first, to break on purpose, then the rest.
5. **Ground tests:** leg opening, drop test, fin swing test, gimbal check with a dummy motor, and the hot gas from the top of the landing motor.
6. **Port the software** from `sim/flight_software` into `firmware/flight_software`, without the lab-only options, and run it on the real board against the simulator.
7. **First flights climb only, with a parachute.** This design has none and the one-piece nose cannot eject one, so it needs a separate test nose. Landing attempts come after that. Check the launch rules with a local rocketry club first.
