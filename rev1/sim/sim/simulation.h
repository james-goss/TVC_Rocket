#pragma once
#include <string>
#include "config.h"
#include "thrust_curve.h"
#include "vehicle_data.h"

struct FlightResult {
    int bumps = 0; double bump_v = 0, bump_turn = 0, lit_gap = -1; bool touched_down = false; double ve_x = 0, ve_y = 0, vt_x = 0, vt_y = 0, ve_z = 0;
    double apogee = 0, volts_low = 99;  // lowest battery voltage at the servos

    double landing_fire_time = -1;  // when the flight computer sent the fire command
    double landing_fire_altitude = 0;
    double landing_fire_speed = 0;
    double landing_fire_tilt_deg = 0;

    double touchdown_time = 0;
    double touchdown_vertical_speed = 0;
    double touchdown_horizontal_speed = 0;
    double touchdown_tilt_deg = 0;
    double landing_burn_left = 0;  // seconds of landing burn still left at touchdown

    // After the first touchdown the sim keeps going until the rocket settles
    double hardest_impact = 0;  // fastest it hit the ground, counting bounces
    double hop_height = 0;      // highest it bounced or hopped back up
    double foot_crush_used = 0; // deepest any foot ball was crushed, m
    double final_tilt_deg = 0;
    bool tipped_over = false;
    double drift = 0;              // distance from the pad
    double landing_x = 0;
    double landing_y = 0;

    // The legs
    double peak_time = -1, light_time = -1, leg_slam = 0;  // when it stopped climbing, when the landing motor lit, fastest a leg hit its stop (rad/s)
    double leg_release_time = -1;  // when the release command reached the keeper servo's goal
    double legs_out_time = -1;     // when the last leg latched
    int legs_latched_at_touchdown = 0;  // how many were locked out when the rocket first touched down
    bool plunger_failed = false;   // a plunger hole or pin gave way (the leg folds)
    double peak_plunger_load = 0;  // N, worst of the four
    double leg_open = 0, leg_side = 0, leg_both = 0, leg_axial = 0;
    double gimbal_stop_time = 0;   // seconds the gimbal sat on its hard stop

    // Ascent attitude (tilt = angle of the nose from vertical, true state)
    double burnout_time = -1;         // when the flight computer saw the push along the nose drop (Boost -> Coast)
    double burnout_tilt_deg = 0;
    double burnout_rate_dps = 0;      // pitch/yaw rate then, deg/s
    double boost_peak_tilt_deg = 0;   // worst tilt while the flight computer was in Boost
    double boost_mean_tilt_deg = 0;
    double boost_sat_time = 0;        // seconds the steering asked for 8 deg or more during Boost
    double coast_peak_tilt_deg = 0;   // worst tilt between burnout and apogee
    double climb_max_tilt = 0, descent_max_tilt = 0;  // worst tilt off the pad to the top, and from the top to touchdown
    double case_gap = -1;  // how far from the dropped fins it touched down, m
    double sway_up = 0, sway_fall = 0, lean_up = 0, lean_fall = 0;  // how far the nose travels in all and the worst lean: off the rail to the top, and from the top to the landing motor lighting, degrees
    double swing = 0, spiral = 0;  // landing burn: how far the nose swings in all, and how far the lean's direction turns while over 3 deg, degrees
    double sv_trav[3] = {0,0,0}, sv_peak = 0, bl_trav = 0, mean_lean = 0, burn_lean = 0, late_lean = 0, far = 0, sep_min = 99, sep_gone = 0, sep_at = -1, sep_v = 0; int sep_hit = 0; int sv_rev = 0, bl_rev = 0;  // servo travel (deg, both gimbal servos) in climb burn / coast+fall / landing burn, reversals over 3 deg, fastest 20 ms speed, claw servo travel
    double apogee_tilt_deg = 0;       // tilt when the rocket starts to fall
};

// Fly the rocket once.
// truth   = the real rocket and conditions
// nominal = what the flight computer thinks the rocket is
// vehicle = the CAD rocket (vehicle/vehicle.json)
// Writes a CSV log if log_path isn't empty.
FlightResult runFlight(const Config& truth, const Config& nominal, const VehicleData& vehicle, const ThrustCurve& curve,
                       unsigned seed, const std::string& log_path);
