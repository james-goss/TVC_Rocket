# TVC Rocket

A model rocket that flies up on one Estes F15 and lands itself on a second one. It steers with a
gimbaled motor mount, throttles the landing motor with ceramic thrust blockers, and touches down on
four carbon-fibre legs.

![Exploded view of the rocket](hardware/media/exploded_view.png)

| Folder | What's in it |
|---|---|
| [`firmware/`](firmware/README.md) | Flight software, a 6-DOF simulator that flies the real CAD model, and a 3D flight viewer |
| [`hardware/`](hardware/README.md) | Bill of materials, material choices, mass properties, design research, and renders of each mechanism |

![TVC gimbal moving through its range](hardware/media/tvc_gimbal.gif)

## Quick start

Needs g++, make and Python 3.

```
cd firmware
make
./tvc_sim                    # fly once
python tools/view.py         # watch flights in 3D
```

## How the two halves connect

The Fusion design (**TVC_Rocket_Gimbal_v3**) is the source of truth. `firmware/tools/export_cad.py`
dumps it, and `firmware/tools/build_vehicle.py` turns that into `firmware/vehicle/`, which the
simulator, the viewer and the servo maps all use.

## Status

The results so far are from simulation, where about 91% of 1000 randomized flights land. Open
hardware items are listed at the end of the [hardware README](hardware/README.md#still-to-do).
