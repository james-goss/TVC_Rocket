# Plastic test build

The whole rocket in cheap plastic, with no motors, servos or electronics. It is for checking that the parts fit, the legs open and the fins drop clear, before any metal is ordered.

**Never put a motor in this one.** The plastic is not strong enough and would melt.

| Ready | Dropped |
|---|---|
| ![Legs folded and fins on](pictures/ready.png) | ![Legs open and fins falling away](pictures/dropped.png) |

## Print

Ordinary PLA, about 740 g, so one 1 kg spool does it. The files are laid out for a Bambu Lab H2D with the settings already in them.

| File | What is in it | PLA |
|---|---|---|
| `print/1-small-parts.3mf` | Motor holder, ring, two claws, heat shield, two washers and the stand-ins | 95 g |
| `print/2-leg-print-4.3mf` | One leg. **Print it four times** | 63 g each |
| `print/3-fins.3mf` | Drop-off fins. Add a brim | 63 g |
| `print/4-tail.3mf` | Tail with the leg hinges | 222 g |
| `print/5-body.3mf` | Body and nose. Add a brim | 110 g |

Only the claws need supports, and their file turns them on. Start with the small parts: if the screws and claws fit there, the sizes are right for the rest.

Every rocket part has the same shape as in rev 1. The claws, ring, shield and washers are just plastic here instead of metal or fibreglass. Three plain parts exist only for this build:

- **Servo block**, two: fills the space where a claw servo goes.
- **Claw pin**, two: goes through the claw into the block, so the claw swings by hand.
- **Dummy tube**, one: a plain tube about as heavy as a burnt-out first motor (41 g).

## Buy

All of it is on the [rev 1 parts list](../rev1/PARTS.md) and gets used again in the real rocket.

| Part | Qty |
|---|---|
| Nitrile O-ring, 70 x 3 mm | 1 |
| Shoulder screw, 4 x 4 mm, M3 | 4 |
| M3 x 25 button head screw | 4 |
| M2 x 6 pan head screw | 7 |

You also need a 2 mm hex key, a small Phillips screwdriver, a 4 mm drill bit to turn by hand, masking tape and a strap to hold the legs shut.

## Put it together

![The motor holder with its claws, blocks and pins](pictures/claws.png)

1. Twist the 4 mm drill bit through the two pivot holes near the tail's bottom edge and the two plain holes in the ring, then 1 mm into the holes in the holder's two posts.
2. Slide a servo block into each side of the holder.
3. Hang a claw on each side. Push a pin through its big hole into the block, and put an M2 screw in the other side. Back the screw off a quarter turn so the claw swings freely. If a pin is loose in its block, wrap a little tape round it.
4. Open the claws, bring the heat shield up between them, turn it a quarter turn and screw it on with two M2 screws. A washer goes between it and each post.
5. Lower the ring over the holder, notches down, with its two plain holes at the holder's posts. Fit two shoulder screws through them. Stop when the shoulder seats.
6. Push the unit up into the tail and fit the other two shoulder screws from outside.
7. Slide each leg into its slot from outside and fit an M3 x 25 screw.
8. Roll the O-ring down over the tail and into the notch above each leg's screw.
9. Push the body on and fit three M2 screws.
10. Push the dummy tube into the fins, with a wrap of tape so it is snug.

## Load the fins

Fold the legs and strap them shut. Slide the fins up until the sleeve touches the heat shield, with each horn behind the hook on its leg. Close both claws round the collar and hold them there, then take the strap off. Keep your face and fingers clear of the legs: they snap open.

## Test

| # | Do this | Pass |
|---|---|---|
| 1 | Shut the claws and tilt the holder 10 degrees every way | Nothing touches. The smallest gap is only 0.3 mm, so look closely |
| 2 | Hold the rocket up, fold each leg and let go | It snaps fully open and stays there, every time |
| 3 | Load the fins and try to wobble them | They don't move at all |
| 4 | Hold it upright over something soft and let both claws go, 10 times | The fins drop clean every time and all four legs open |
| 5 | The same, leaning about 45 degrees, 10 times, turning the rocket a little each time | No fin or horn ever catches on a leg or claw |

**Film test 4 in slow motion**, 240 frames a second, with a ruler behind it. Count the frames from the claws opening until the fins have fallen 10 cm:

| Frames | Push from the legs |
|---|---|
| About 34 | None. They only fell |
| About 28 | 0.3 m/s, the weakest the simulator allows for |
| About 18 | 1 m/s, the strongest |

More than 28 means the push is weaker than the simulator assumes. Put the real figure in `lab_push_lo` and `lab_push_hi` in `rev1/config/rev1.cfg` and fly it again.

## What it can't tell you

- **Strength.** PLA breaks differently from the real carbon nylon, so pull-test the real legs.
- **Heat**, and how much push the claws block. Those need a test firing.
- **How the fins fall in flight.** Here gravity pulls them away and there is no wind. Near the top of a real flight, only the legs' push and the air do.
- **The servos.** Your fingers do their job here.

The model is in `cad/`. If a test fails, fix the part in `rev1/cad` too, so the real rocket gets the change.
