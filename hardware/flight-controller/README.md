# Flight controller

A small flight computer for the landing model rocket. It reads the sensors, moves the four servos and lights the landing motor. Drawn in KiCad 10.

**Status (26 December 2026):** the schematic is drawn (`schematic.pdf`) and the board is laid out and routed (`flight-controller.kicad_pcb`). KiCad finds no electrical, spacing or unconnected faults, and the board matches the schematic. Nothing has been built or tested yet. Have someone who knows electronics check both before ordering.

![The board with every part on it](../../rev1/pictures/flight-controller.png)

## Board

- Flat round board, 72 mm across, 1.6 mm thick, 4 layers. One small flat edge for the USB socket. It lies level above the body joint.
- Layers from the top: parts and signals, solid ground, power (3.3 V, with a battery area), signals and ground.
- GPS in the middle of the top face, looking at the nose. Its maker asks for at least 40 x 40 mm of board and nothing tall within 10 mm.
- All surface-mount parts are on top. The battery, servo and igniter plugs are underneath.
- Three M2 screws, 32.5 mm from the middle, at 0 and 108 degrees each way. They match the posts in the rocket, so they are not evenly spaced.
- Arming switch (Omron D2F-L3) upright at the edge of the top face, lever hinge outwards. Pin in = safe, pin out = armed.

Seen from the nose, USB is at the top, the arming switch at the bottom, the servo plugs on the right and the battery plug on the left. `tools/placement.py` holds every position.

| | |
|---|---|
| Thinnest track and gap | 0.15 mm |
| Vias | 0.5 mm, 0.3 mm hole |
| Battery to servo plugs | Copper on the power layer and underneath. Loses about 60 mV at 8 A (worked out, not measured) |
| Battery to arming switch | Loses about 12 mV at the 4 A igniter pulse (worked out, not measured) |
| Motion sensor (U3) | Turned 180 degrees. Check its directions on the bench before flying |

## Sheets

| Sheet | What is on it |
|---|---|
| `flight-controller` | Block diagram. Every signal between blocks is a wire |
| `usb` | USB-C socket (works both ways up), static protection, cable-plugged-in reading |
| `power` | Battery plug, backwards-battery block, voltage reading, battery to 5 V, power chooser, 5 V to 3.3 V |
| `igniter` | Arming switch, two transistors in series, readings for armed and igniter connected |
| `computer` | Processor, its capacitors, programming pads, BOOT button, light, buzzer |
| `sensors` | Motion, height, GPS and flight log memory |
| `servos` | 5 V signal buffer and four servo plugs on battery power |

Every part, footprint and LCSC number is in `tools/parts.py`.

## Processor pins (STM32H562RGT6)

| Job | Pins |
|---|---|
| Motion sensor, SPI1 | PA5 clock, PA6 in, PA7 out, PA4 accel select, PC4 gyro select, PC5 accel ready, PB0 gyro ready |
| Height sensor, SPI2 | PB13 clock, PB14 in, PB15 out, PB12 select |
| Flight log, SPI3 | PC10 clock, PC11 in, PC12 out, PD2 select |
| GPS, UART4 | PA0 to GPS, PB8 from GPS |
| Servos 1 to 4, TIM3 | PC6, PC7, PC8, PC9 |
| Igniter | PC3 high side, PA1 low side (two ports, so one bad write cannot turn on both) |
| Readings | PC0 battery, PC1 armed, PC2 igniter, all through 22k and 10k |
| USB, light, buzzer | PA11 and PA12, PA9 cable plugged in, PB1, PA8 |
| Programming | PA13, PA14, PB3 |

The GPS and the light stay off PA2, PA3 and PB5 on purpose. The chip's built-in USB loader also listens on those pins ([ST AN2606](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf)), and GPS messages there could stop software loading.

## Power path

- Battery, Q5, then VBAT. VBAT feeds the servos and the igniter. Q5 stays off if the battery is wired backwards.
- VBAT, U1, then 5V_BATTERY (4.88 V).
- 5V_BATTERY and USB_5V go into U8 (TPS2121). It picks one, never joins them, and lets no current flow back into either.
- U8 makes the +5V rail. That feeds U9 (3.3 V for the computer and sensors) and U10 (servo signals).
- U10 is there because KST asks for a servo signal of at least 3.3 V, which is all the computer gives.
- USB alone runs the computer and sensors. It cannot reach the servos or the igniter.

## Igniter path

VBAT, SW1 pin 1 to 3, R17 (1 ohm, limits the current to about 4 A), Q2, J7, the igniter, J7, Q4, ground. The switch never breaks the current, the transistors do. R23 (100k from 3.3 V) sends about 25 uA through the igniter so the computer can tell it is connected before arming.

## Still to do

- Software: refuse to arm or launch while PA9 reads high (USB cable plugged in), and send no servo pulses while there is no battery.
- Feel U9 on the first board. It turns about 0.2 to 0.5 W into heat.
- Have someone who knows electronics check the schematic before ordering.
- On the first board, check the battery plug's plus and minus with a meter before plugging in a battery.

## Ordering

`fab/` holds what JLCPCB needs: `gerbers.zip`, `parts.csv` and `positions.csv` for the 88 parts they fit on top. `solder-at-home.csv` lists the 7 plugs and switches to solder yourself.

Solder the igniter terminal (J7) with its wire holes facing the middle of the board. The other side is about 5 mm from the body wall. Either way round works electrically.

Check every part's direction in JLCPCB's preview before paying, because their part angles often differ from KiCad's.

## Draw it again

The sheets are drawn by scripts, so change the scripts, not the sheets.

- `cd tools && python3 gen.py REPORT_FOLDER` draws every sheet and runs the checks.
- `python3 check.py REPORT_FOLDER/netlist.net` compares each chip's pins with KiCad's own symbols and lists the wiring.
- `python3 footprints.py ../FC.pretty` makes the five footprints KiCad does not have.
- Every part has a 3D shape. KiCad supplies most of them, and `FC.3dshapes/` holds the nine it lacks, drawn simply to the makers' outside sizes by `models.py`.

Board (`KPY` is the python inside KiCad.app):

1. `kicad-cli sch export netlist --format kicadsexpr -o fc.net flight-controller.kicad_sch`
2. `KPY tools/board.py fc.net flight-controller.kicad_pcb tools/tracks.json` places the parts and draws the copper. `tools/rules.py` writes the design rules into the project file.
3. To route again after moving parts, run `board.py` without the tracks, list the pads with `list_pads.py`, then run `route.py` with the compiled `router.cpp`. It takes about a minute.
4. `python3 tools/fab.py` makes the ordering files.
