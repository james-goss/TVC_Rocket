# Landing leg and keeper measurements

Measured in the Fusion design TVC_Rocket_Gimbal_v3 before v15, while checking the leg lock and the leg release. Anything changed since then is listed first. Strengths are hand estimates, not tests.

## Changed since these were measured

| Item | When measured | Now | CAD version |
|---|---|---|---|
| Keeper ring angle where the pegs let go | 9.40 deg | 8.0 deg (peg tip shortened from 15.3 to 14.0 deg) | v15 |
| Ring angle where a stowed leg's tab is hit | 11.1 deg | 11.2 deg | v15 sweep |
| Leg lock hole | bare printed hole, about 620 N | A2 sleeve and thread pad, about 1.0 kN | v16 |
| Hinge to plunger distance (lock arm) | 22 mm | 33 mm | v17 |
| Cheek lobe around the plunger | r 5.5 mm | r 7 mm | v17 |

The current values the sim uses are in `firmware/vehicle/vehicle.json` and `firmware/rocket.cfg`.

## Leg lock

At 119 deg an upward force on the foot folds the leg back toward stowed. The M6 spring plunger is the only thing holding it: the stop bar only stops over-travel.

### Geometry (leg-local, leg at azimuth 0, mm)

- **Hinge:** axis along y through (49, -8). Pin 3.0 x 44 A2, knuckle eye bore 3.2, eye y -11.5 to 16 (27.5 wide), cheek holes 3.1.
- **Cheeks:** 3.5 thick (|y| 16.25 to 19.75).
- **Plunger body:** 5 mm envelope (the tap-drill size) in the +y cheek, from y 16.25 outward. A generic envelope, not a chosen part: 3.0 g, VERIFY, pin material unknown.
- **Plunger pin:** 3.0 diameter, reaching from the cheek face (y 16.25) to y 13.25. Gap to the knuckle face 0.25.
- **Engagement (before v16):** 2.75 in a 3.2 hole, y 12.75 to 16.0, in a 9 mm boss (y 8 to 16) at stowed (49, 14).
- **Cheek lobe (before v17):** r 5.5 around the 5 mm hole, leaving 3.0 of material.
- **Stop bar:** r 3 at (56.50, -25.42).

### Loads at 119 deg

- Hinge to foot-ball centre 287.5 mm, horizontal arm 249.3 mm, ball bottom at Z -163.8.
- Hinge pin load was about 10.5 x the foot load with the 22 mm arm.

| Plunger load / vertical foot load | 22 mm arm (measured) | 33 mm arm (scaled from it) |
|---|---|---|
| Straight down | 11.33 | 7.6 |
| Sliding outward, friction 0.5: (249.3 + 0.5 x 155.8) / arm | 14.9 | 9.9 |

### Strength estimates (plunger load, before the v16 and v17 changes)

PAHT-CF values are assumptions until checked against the full datasheet.

| What fails | Low | Nominal | High | Basis |
|---|---|---|---|---|
| Knuckle hole bearing | 410 N | 620 N | 825 N | 3.0 x 2.75 = 8.25 mm2 at 50 / 75 / 100 MPa. The weak link, fixed by the v16 sleeve |
| Cheek lobe tear-out | 630 N | | 950 N | 2 x 3.0 x 3.5 = 21 mm2 at 30 to 45 MPa shear, load mostly along +Z through the 3 mm of material |
| Boss root bending (across layers) | 1.05 kN | | 1.35 kN | Section at y 8.6 to 12: 88 mm2, I 1144 mm4, c 6.3 mm, load arm 6.0 mm, Z tensile 35 to 45 MPa (assumed) |
| Pin bending (plastic, 1.6 mm cantilever) | 0.66 kN | | 1.4 kN | 303 stainless. About 2.5 kN if hardened |
| Pin shear | 2.1 kN | | 3.2 kN | 303 stainless |
| Hinge pin, double shear | 4.2 kN | | 5.9 kN | |
| CF tube bending | 4 kN | | 6.6 kN | Stress at the socket exit is 1.73 MPa per N of foot load, so it breaks at 350 to 580 N on the foot for a 600 to 1000 MPa tube |

- **Material data found:** Bambu PAHT-CF tensile 92 +/- 7 MPa, bending strength 125 MPa, bending modulus 4230 MPa (product page, orientation and moisture not stated). No tensile strength across layers found. Nylon loses about 30 % when it absorbs moisture.
- **Print direction:** the knuckle prints on its side, so the plunger hole is vertical (bearing in-plane, good) but the boss bends across layers.

## Foot balls (EPS, 25 mm)

EN 13163 compressive stress at 10 % strain (Stylite factsheet):

| Grade | Density | Stress |
|---|---|---|
| EPS70 | 15 kg/m3 | 70 kPa |
| EPS100 | 20 kg/m3 | 100 kPa |
| EPS150 | 25 kg/m3 | 150 kPa |
| EPS200 | 30 kg/m3 | 200 kPa |

- EPS hardens to roughly 1.3 to 1.5 x the 10 % value by 25 to 50 % strain.
- The sim uses 100 kPa with a 30 % spread. The craft balls' grade is unknown.
- **To find out:** weigh a ball (8.18 cm3, so 0.12 / 0.16 / 0.20 g means 15 / 20 / 25 kg/m3), then crush one and record force against stroke.
- The 54 N design load is 1.5 x 36 N, a target carried over from the old crush-pad design. It is not an EPS strength.

## Leg keeper

### Geometry (angles from the leg's azimuth)

- **Ring:** r 30 to 37.6, Z 248 to 251. One notch per leg at +4.0 to +24.5 deg for r 33.5 and up.
- **Peg (before v15):** printed arc at r 36, 2.4 mm diameter, +1.6 to +15.3 deg with a rounded tip, at Z 249.5.
- **Tip-cap tab:** x 34 to 46, y 4.9 to 8.1, Z 247.75 to 251.25, with a 3.0 mm hole along the tangent at 10.4 deg, centred (35.41, 6.50, 249.5).
- **Lower-shell slot for the tab:** 5.75 to 13.25 deg at r 39.2, Z about 247 to 252.
- All four legs are an identical 90 deg pattern, so any spread in release comes from print tolerance.

### Drive

- The horn arm is 6.0 mm: shaft at (0, 28), stud hole at (0, 34).
- The stud is a 2.0 mm set screw in a 2.3 mm radial slot. That 0.3 mm of lost motion is up to 0.27 deg of ring lag.
- Ring angle = atan(6 sin h / (28 + 6 cos h)) for horn angle h. The "9 deg ring : 56 deg horn" link in Fusion is only a linear approximation.

| Horn | Ring |
|---|---|
| 56 deg | 9.01 deg |
| 62 deg (the release command) | 9.75 deg |
| 70 deg | 10.63 deg |
| 72 deg | 10.82 deg |
| 102.4 deg | 12.37 deg (the most it can reach) |

### Release margin at the 62 deg command

- **Before v15:** 9.75 - 0.27 - 9.40, about 0.1 deg. This is why the peg was shortened.
- **Now:** 9.75 - 0.27 - 8.0, about 1.5 deg, and still about 1.4 deg short of hitting a stowed leg's tab at 11.2 deg.
- There is no physical ring stop at 9.5 deg. That is only the joint limit in Fusion.
