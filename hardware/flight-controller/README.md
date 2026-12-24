# Flight controller

A small flight computer for the landing model rocket. It reads the sensors, moves the four servos and lights the landing motor. Drawn in KiCad 10.

**Status (25 December 2026):** the whole schematic is drawn and passes KiCad's electrical check. See `schematic.pdf`. The board layout is still to do, and nothing has been built or tested yet.

## Board

- Flat round board, 72 mm across, 1.6 mm thick, 4 layers. It lies level above the body joint.
- GPS in the middle of the top face, looking at the nose. Its maker asks for at least 40 x 40 mm of board and nothing tall within 10 mm.
- Small parts on top, plugs underneath. Three M2 screws, 32.5 mm from the middle.
- Arming switch (Omron D2F-L3) upright at the edge of the top face, lever hinge outwards. Pin in = safe, pin out = armed.

## Sheets

| Sheet | What is on it |
|---|---|
| `flight-controller` | Block diagram. Every signal between blocks is a wire |
| `usb` | USB-C plug and static protection |
| `power` | Battery plug, voltage reading, 3.3 V supply |
| `igniter` | Arming switch, two transistors in series, readings for armed and igniter connected |
| `computer` | Processor, its capacitors, programming pads, BOOT button, light, buzzer |
| `sensors` | Motion, height, GPS and flight log memory |
| `servos` | Four servo plugs on battery power |

Every part, footprint and LCSC number is in `tools/parts.py`.

## Processor pins (STM32H562RGT6)

| Job | Pins |
|---|---|
| Motion sensor, SPI1 | PA5 clock, PA6 in, PA7 out, PA4 accel select, PC4 gyro select, PC5 accel ready, PB0 gyro ready |
| Height sensor, SPI2 | PB13 clock, PB14 in, PB15 out, PB12 select |
| Flight log, SPI3 | PC10 clock, PC11 in, PC12 out, PD2 select |
| GPS, USART2 | PA2 to GPS, PA3 from GPS |
| Servos 1 to 4, TIM3 | PC6, PC7, PC8, PC9 |
| Igniter | PC3 high side, PA1 low side (two ports, so one bad write cannot turn on both) |
| Readings | PC0 battery, PC1 armed, PC2 igniter, all through 22k and 10k |
| USB, light, buzzer | PA11 and PA12, PB5, PA8 |
| Programming | PA13, PA14, PB3 |

## Igniter path

Battery, SW1 pin 1 to 3, R17 (1 ohm, limits the current to about 4 A), Q2, J7, the igniter, J7, Q4, ground. The switch never breaks the current, the transistors do. R23 (100k from 3.3 V) sends about 25 uA through the igniter so the computer can tell it is connected before arming.

## Still to do

- Board layout, then 3D models for the GPS, height sensor, arming switch, screw terminal and buzzer.
- Have someone who knows electronics check the schematic before ordering.
- On the first board, check the battery plug's plus and minus with a meter before plugging in a battery.

## Draw it again

The sheets are drawn by scripts, so change the scripts, not the sheets.

- `cd tools && python3 gen.py REPORT_FOLDER` draws every sheet and runs the checks.
- `python3 check.py REPORT_FOLDER/netlist.net` compares each chip's pins with KiCad's own symbols and lists the wiring.
- `python3 footprints.py ../FC.pretty` makes the five footprints KiCad does not have.
