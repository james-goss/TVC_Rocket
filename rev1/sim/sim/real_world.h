#pragma once
#include "config.h"

// What real life does that the design numbers don't show: uneven motors, late igniters, a sagging battery, claws that
// leak more than planned, a sensor shaken by the motor, rough air. The flight computer is never told about any of it.
//
// real_world in the .cfg is the dial: 0 = everything as designed, 1 = everything a bit wrong (the standard test),
// 2 = everything twice as wrong. Each flight draws its own mix. The sizes are the rw_* lines in the .cfg.
void makeReal(Config& flight, unsigned run);

// KST X08H Plus, from the maker's sheet (3.8, 6.0, 7.4 and 8.4 V)
double servoSpeedAt(double volts);   // deg/s with no load
double servoTorqueAt(double volts);  // N m at stall
