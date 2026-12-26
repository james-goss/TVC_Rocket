# TVC Rocket for the Bambu Lab A1

The self-landing rocket, redrawn so an A1 can print it: a 256 mm bed, an open frame and ordinary PETG. It flies the same way as [rev 1](../rev1/README.md), which needs a bigger, enclosed printer and carbon nylon.

| Ready to fly | Landed |
|---|---|
| ![Legs folded, fins on](pictures/ready-to-fly.png) | ![Four legs open, fins dropped](pictures/landed.png) |

**Nothing here has been built or flown.** Every number comes from a computer. It is ready to print as a ground test piece with no motors in it. Have someone qualified in rocketry check it before any motor goes in.

## What changed from rev 1

| | Rev 1 | A1 version |
|---|---|---|
| Printer | Bambu Lab H2D | Any printer with a 256 mm cube, open frame is fine |
| Plastic | Carbon nylon and ASA Aero | One 1 kg spool of white PETG, about 480 g used |
| Legs | One 390 mm print each | A short printed top, a 5 mm carbon rod and a printed foot, glued |
| Body | One 319 mm print | A tube and a nose, glued |
| Fins | Printed upside down, 207 mm tall | Printed the way they fly, 159 mm tall |
| Hinges on the tail | 5.6 mm plates | 7.6 mm plates with rounded corners, because PETG is weaker |
| Motor holder | Printed at home | Ordered in nylon, because it touches the hot steel claws |

The electronics, servos, claws, steering, motors, rubber ring and screws are the same. It has nine more pieces than rev 1: four rods, four feet and the nose.

## How it compares in the simulator

960 simulated days each, the same days for both.

| | Rev 1 | A1 version |
|---|---|---|
| Landed well, within the flying limits (5 m/s wind, level ground) | 99.8% | 99.8% |
| Landed well, wind up to 7 m/s and rougher ground | 99.5% | 99.3% |
| Typical height | 57 m | 54 m |
| Typical touchdown speed, straight down | 0.75 m/s | 0.71 m/s |
| Typical distance from the pad | 4.8 m | 4.5 m |
| Tipped past sideways near the top, within the limits | 0.5% | 1.5% |
| Weight ready to fly | about 945 g | about 960 g |

**Grip on grass.** The feet can slide or stick. The numbers above assume a grip of 0.5, where grip is the sideways push it takes to slide, divided by the weight. Within the flying limits the A1 version lands 99.6% of the time at a grip of 0.3, 0.5 or 0.7, 99.4% at 1.0 and 98.3% at 2.0 (480 days each). For scale, a golf ball slides on artificial turf at about 0.3 and football boots grip real grass at about 0.7. Nobody has measured printed PETG feet on grass.

## Print

White PETG, 0.4 mm nozzle, 0.2 mm layers. No part needs supports.

| File | What is in it | Settings | PETG |
|---|---|---|---|
| `print/1-legs-and-feet.3mf` | Four leg tops and four feet | 5 walls, 40%. Feet 2 walls, 10% | 144 g |
| `print/2-tail.3mf` | Tail with the leg hinges | 4 walls, 40% | 215 g |
| `print/3-fins.3mf` | Drop-off fins | 3 walls, 100%, 5 mm brim | 61 g |
| `print/4-body.3mf` | Body tube | One 0.6 mm wall, 5 mm brim | 47 g |
| `print/5-nose.3mf` | Nose | One 0.6 mm wall, 5 mm brim | 18 g |

- **Check the body and nose in the slicer preview.** The wall must be one solid 0.6 mm line. The files ask for this (Wall generator: Arachne, outer wall line width 0.6 mm), but they have not been opened in Bambu Studio yet.
- **Print the fins slowly for the first 30 mm.** Until they join the sleeve they are four thin plates.
- Twist a 4 mm drill bit by hand through the tail's two steering pivots. Every other hole is drawn at its finished size.

## Order

| Part | Qty | From |
|---|---|---|
| Claw, 316L steel: `order/claw.step` | 2 | JLC3DP |
| Motor holder, PA12 nylon (MJF): `order/motor-holder.step` | 1 | JLC3DP, same order |
| Steering ring, 6061 aluminium: `order/steering-ring.step` | 1 | JLCCNC |
| Heat shield, laser cut 0.8 mm 304 steel: `order/heat-shield.step` | 1 | JLCCNC |
| Flight computer | 1 | JLCPCB, files in [`hardware/flight-controller/fab`](../hardware/flight-controller/) |

Print one claw in PETG first, with supports, and try it on a real servo arm. Two of its sizes come from that arm.

## Buy

Everything under "Buy" on the [rev 1 parts list](../rev1/PARTS.md), plus:

| Part | Qty | Notes |
|---|---|---|
| Solid carbon rod, 5 mm x 1 m, pultruded | 2 | Buy from a seller who gives its bending strength: **at least 1,200 MPa**. A hard landing puts about 520 MPa in it, and some cheap rods are only rated for 250 to 400 |
| Slow epoxy, 30 minutes or more | 1 | Rods, feet and nose |
| Dust mask, FFP2 or better | 1 | Cutting carbon makes dust that is bad for your lungs |

## Put it together

The steps are the same as rev 1, with two gluing jobs added. All of them are written out in `cad/build_it.tab.txt`.

**Legs, a day ahead**
1. Wear the mask and gloves. Cut four rods 358 mm long with a fine saw, keep the cut wet, and wipe the dust up with a damp cloth.
2. Try each rod dry. It goes 156 mm into the leg top by hand. If it is tight, twist a 5.3 mm drill bit through.
3. Roughen both ends, coat them with epoxy and twist them in. Push the foot on.
4. Lay the leg and foot flat on baking paper so they line up. Leave them a full day.
5. **Pull-test every leg**, wearing glasses. Clamp the top end, tie a cord through the foot, and hang 3.5 kg the way the leg opens, then 2 kg sideways. If anything cracks or slips, don't use it.

**Nose:** smear a little epoxy on the step at the top of the body tube, slide the nose on and stand it upright until it sets.

## How strong it is

Computer estimates, with the plastic at 35 °C. 2 or more is the aim.

| Part and load | Holds this many times the load |
|---|---|
| Leg hinge, hard landing | 2.1 |
| Leg hinge, sideways landing, with its screw counted | 2.3 |
| Leg top, crooked landing | 2.25 |
| Carbon rod, crooked landing, if rated 1,200 MPa | 2.3 |
| Hook that holds the leg shut | 3.7 |
| Horn on the fins | 2.8 |
| Tail, motor pushing | 2.7 |
| Motor holder, steering jammed | 2.35 |

These are for a typical print. **A poorly stuck-together print would break in a hard landing**, which is why every leg gets pulled first. No clashes were found with the legs folded and open, the motor tilted, or the fins dropping.

## Before it flies

Everything on the [front page list](../README.md#before-it-flies) applies here too. On top of that:

1. **Heat is the big unknown.** PETG goes soft at about 70 °C and nobody has tested these parts near a burning motor. Test-fire the fins, then the tail with the claws and one leg, on a stand. If anything goes soft or changes shape, don't fly it.
2. **Keep it out of a hot car.** Warm PETG sags.
3. **The strength of the glue joints was not simulated.** The pull test is the only check on them.

## What's in this folder

| Folder | What's in it |
|---|---|
| `print/` | Print files for the A1 |
| `order/` | Files for the parts to order |
| `cad/` | The 3D model's source, its strength tests and the build steps |
| `config/` | Weights and settings for the simulator |

To fly it in the simulator, from the repo root:

```bash
make -C rev1/sim
rev1/sim/tvc_sim a1/config/a1.cfg
```
