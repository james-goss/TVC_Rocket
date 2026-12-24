# Flight controller

A small flight computer for the landing model rocket. It reads the sensors, moves the four servos and lights the landing motor. Drawn in KiCad 10.

**Status (25 December 2026):** parts chosen, project symbols made, power sheet drawn. Six sheets and the board layout are still to do.

## Board

- Flat round board, 72 mm across, 1.6 mm thick, 4 layers. It lies level above the body joint.
- GPS in the middle of the top face, looking at the nose. Its maker asks for at least 40 x 40 mm of board and nothing tall within 10 mm.
- Small parts on top, plugs underneath. Three M2 screws, 32.5 mm from the middle.
- Arming switch (Omron D2F-L3) upright at the edge of the top face, lever hinge outwards. Pin in = safe, pin out = armed.

## Sheets

| Sheet | State | What is on it |
|---|---|---|
| Block diagram | to do | Every sheet pin joined by a real wire. VBAT runs down the left side, under the computer block, to the servos |
| Power | drawn | Battery plug, voltage reading, 3.3 V supply |
| Computer | to do | U2, its capacitors, programming pads J2, BOOT button, red light, buzzer |
| Sensors and flight log | to do | U3 motion, U4 height, U5 GPS, U6 memory |
| Servos | to do | J3 to J6, 100 ohm in each signal, 10k pull-downs, 220 uF |
| Landing motor igniter | to do | Arming switch, R17, Q2 and Q4 in series, readings for armed and igniter connected |
| USB | to do | J8, U7, 5.1k resistors |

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

## Still to check

- Footprints to make: SAM-M10Q, BMP384, D2F-L3, KF350-3.5-2P, MLT-5030.
- Check each processor pin number against KiCad's own symbol (`tools/check.py`, not written yet).
- Leave GPS pins V_BCKP, SAFEBOOT and RESET open.

## Draw it again

`cd tools && python3 one.py power OUTPUT_FOLDER`
