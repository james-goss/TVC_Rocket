# Rev 1

The current rocket. Designed and simulated, not yet built. The front page has the [pictures and what to do before it flies](../README.md).

| | |
|---|---|
| [`PARTS.md`](PARTS.md) | What to print, order and buy |
| [`REVIEW.md`](REVIEW.md) | Strength, heat, fit and flight results, and what only a test can settle |
| `cad/` | The 3D model, as text files. `main.asm.txt` puts the parts together, `build_it.tab.txt` is the build guide, and `*.test.txt` are the strength tests |
| `sim/` | The flight simulator, with the flight software in `sim/flight_software` |
| `config/rev1.cfg` | Every setting for rev 1. `config/original.cfg` flies the original rocket |

The model opens in [3D Builds](https://claude.ai/artifact/WtmLHYzaL3hYGhHaGsNyfL), which also exports STEP, STL and 3MF files. It has every part, wire, plug and strip of tape in it.

## Fly the simulator

To just watch, open the [flight simulator page](https://james-goss.github.io/TVC_Rocket/). It plays 400 different days and needs no account. The page itself is [`docs/index.html`](../docs/index.html).

To run it yourself, you need g++ and make. Run from the top of the repo:

```
make -C rev1/sim
rev1/sim/tvc_sim rev1/config/rev1.cfg                  # one flight, writes flight.csv
rev1/sim/tvc_sim rev1/config/rev1.cfg montecarlo 200   # 200 random days, writes montecarlo.csv
rev1/sim/tvc_sim rev1/config/original.cfg montecarlo 200
```

## How it steers

1. **Climb nearly straight up.** It leans at most 8 degrees, a little into the wind. It works out the wind from the sideways push it feels, so nothing is typed in.
2. **Brake early, then settle.** The landing burn slows it to about 0.5 to 0.7 m/s by 0.6 m up and holds that to the grass.
3. **Stop the drift, don't chase the pad.** It cancels the sideways slide within about half a second, lands upright near the pad instead of leaning hard to hit the middle, and keeps 3 m clear of its own dropped fins.
4. **The claws correct themselves** by comparing the push they feel with the push they asked for.
5. **The motor never tilts more than 10 degrees**, or it would hit the tail.

## Decided

- **In:** interlocking claws, folding legs, drop-off fins.
- **Out:** a wind meter, side fans, fold-out grid fins, a distance sensor and a leg lock. Each added more than it helped.
