#pragma once
#include <string>

// Every setting for the rocket and the flight. They all come from rocket.cfg, which explains
// each one. Units are SI (m, kg, s, N) unless the name ends in _deg. Positions along the rocket
// are measured up from the bottom (the aft end of the ascent motor).
struct Config {
    double lab_rail = 0, lab_smooth = 0, lab_dead = 0, lab_slew = 0, lab_ki = 0, lab_ki_max = 3, lab_land_kp = 0, lab_land_kd = 0, lab_soft_land = 0, lab_boost_filter = 0, lab_rel_up = 0, lab_dbg2 = 0, lab_gimbal_max = 0, lab_guide = 0, lab_felt = 0, lab_feel_wind = 0, lab_fw_k1 = 0.0285, lab_fw_k2 = 0.035, lab_fw_tau = 0.5, lab_fw_h = 50, lab_gd_up_wind = 1, lab_gd_ff = 1, lab_gd_kl = 0.045, lab_turn = 0, lab_gd_kb = 0.045, lab_gd_kf = 0.055, lab_gd_Tc = 4.9, lab_gd_TL = 2.6, lab_gd_climb = 8, lab_gd_land = 12, lab_gd_vel = 22, lab_gd_up = 0.5, lab_gd_end = 0.4, lab_gd_tau = 0.7, lab_gd_west = 1, lab_gd_h0 = 2.5, lab_fan_x = 0, lab_att_vz = 1, lab_att_tau = 0.03, lab_att_fade = 0;  // calm-steering options
    double lab_gd_far = 0;    // climb: leave a predicted miss smaller than this alone and fly straight up, m
    double lab_gd_share = 1;  // climb: how much of the rest it tries to correct
    double lab_turn_up = 0;   // climb: how fast the aim may swing, deg/s (0 = lab_turn)
    double lab_home_h = 0;    // landing burn: ease off steering to the pad between twice this height and this height, then only stop the drift, m
    double lab_lower = 0;     // the ground is lower than the pad here: once below pad height without touching, sink up to this much faster, m/s
    double lab_spare = 0;     // blown away from the pad: keep motor in hand for ground this much lower per metre from the pad (0.02 = about 1 deg of slope)
    double lab_home_far = 0;  // landing burn: leave a miss smaller than this alone and just stop the drift, m
    double lab_fin_fall = 0;  // 1 = keep steering with the fins while falling tail first, until they are dropped
    double lab_clear = 0;    // land at least this far from where the dropped fins should be, m. 0 = don't care
    double lab_gd_home = 1;  // landing burn: how hard it steers back to the pad centre. 0 = only stop the drift
    double lab_grip = 0; double lab_bump = 0, lab_push_lo = 0.3, lab_push_hi = 1.0, lab_can_r = 0.07; double lab_gd_cut = 0.25, lab_gd_cv = 0, lab_gd_cl = 0, lab_gd_ck = 1; double lab_tilt_max = 0, lab_P2_missing = 0, lab_aim_stop = 0, lab_aim_mix = 0, lab_aim_wmax = 0, lab_plan = 0, lab_plan_slack = 0, lab_flare = 0, lab_need_td = 0, lab_aim_c = 0, lab_aim_T = 0, lab_wind_err = 0, lab_wx = 0, lab_wy = 0, lab_gf_A = 0, lab_gf_x = 0, lab_gf_cds = 0, lab_leg_alt = 0, lab_td_gain = 0, lab_lean_low = 0, lab_lowfix = 0, lab_upspring = 0, lab_soft = 0, lab_soft_boost = 0, lab_boost_kp = 0, lab_boost_kd = 0, lab_fin_vlo = 0, lab_fin_vhi = 0, lab_link2 = 0, lab_gsv_speed = 500, lab_gsv_stall = 0.474, lab_gsv_acc = 25000, lab_gimbal_I = 1, lab_fc_rest = 0, lab_dbg = 0, lab_burn_margin = 0, lab_fc_touch = 0, lab_fc_baro = 0, lab_laser = 0, lab_laser_drop = 0.2, lab_laser_err = 0.03, lab_att_T = 0, lab_att_H = 0, lab_att_kp = 40, lab_att_kd = 12, lab_att_burn = 1, lab_share_plan = 0, lab_share_low = 0.5, lab_share_td = 0.8, lab_vcap = 0, lab_steer_thr = 0, lab_fire_vz = 0, lab_legs_down = 0, lab_leg_spring = 0.10, lab_leg_curve = 0, lab_min_wind = 0, lab_P2_spring = 0, lab_P2_hinge = 0.52, lab_drop = 0, lab_drop_speed = 1.5, lab_sep_cda = 0, lab_sep_hold = 0, lab_fin_ctrl = 0, lab_can_m = 0, lab_can_x = 0.05, lab_fin_cn_mc = 0, lab_coast_kp = 100, lab_coast_kd = 20, lab_foot_r = 0, lab_contact = 0, lab_steprule = 0, lab_imu_x = -1, lab_fc_imu_comp = 0, lab_aero_face = 0, lab_stowed_drag = 0, lab_mc_burn_time = 0, lab_burnthrough = 0, lab_legs_fixed = 0, lab_gimbal_scale = 1, lab_fc_sched = 0, lab_fc_ff = 0, lab_gps_tilt_loss = 0, lab_foot_scale = 1, lab_release_at_burnout = 0, lab_P1_n = 0, lab_P1_area = 0, lab_P1_x = 0, lab_P1_r = 0.06, lab_P1_tilt = 0, lab_P1_cn = 1.2, lab_P1_when = 0, lab_P2_n = 0, lab_P2_area = 0, lab_P2_x = 0, lab_P2_r = 0.06, lab_P2_tilt = 0, lab_P2_cn = 1.2, lab_P2_when = 0, lab_X1_m = 0, lab_X1_x = 0, lab_X2_m = 0, lab_X2_x = 0, lab_X3_m = 0, lab_X3_x = 0, lab_X4_m = 0, lab_X4_x = 0, lab_blk_range = 0, lab_blk_play = 0, lab_blk_bias = 0, lab_blk_bias_sd = 0, lab_trim = 0;

    // Flight software that copes with real life
    double fc_sync = 0;        // 1 = time the landing burn from when the motor is felt pushing, not from when it should have lit
    double fc_learn = 0, fc_claw_tau = 0.08;  // 1 = learn how strong the motor is and how well the claws block (replaces lab_trim). How far the claws lag, s
    double fc_motor_sure = 0.08, fc_claws_sure = 0.2, fc_learn_noise = 0.02, fc_motor_drift = 0.03, fc_claws_drift = 0.1;  // how sure it is at the start, how noisy the push feels, how fast both change
    double fc_brake_hard = 0;  // share of this motor's push it may use to stop when time is short (0 = never brake harder than landing_brake)
    double fc_level = 0, fc_level_max = 5;  // how hard each GPS fix corrects which way is up, and the biggest GPS disagreement it believes (m/s)
    double fc_leg_wait = -1;     // s after the peak that a leg servo lets the legs go. Below 0 = no leg servo, the dropping fins free them
    double fc_burnout_wait = 0;  // s the push has to stay gone before it believes the first motor has burnt out
    double fc_warm_air = 0;    // 1 = correct the height for the air temperature

    // Real life (sim/real_world.cpp). The rw_* lines in the .cfg say how wrong each thing may be
    double real_world = 0;
    double rw_motor_thrust = 0;
    double rw_motor_time = 0;
    double rw_motor_peak = 0;
    double rw_motor_fade = 0;
    double rw_igniter_spread = 0;
    double rw_igniter_slow = 0;
    double rw_igniter_slow_by = 0;
    double rw_no_light = 0;
    double rw_early_light = 0;
    double rw_claw_leak = 0;
    double rw_claw_wear = 0;
    double rw_claw_curve = 0;
    double rw_claw_side = 0;
    double rw_claw_lag = 0;
    double rw_claw_arm = 0;
    double rw_battery_full = 8.3;
    double rw_battery_low = 7.5;
    double rw_battery_ohms = 0;
    double rw_servo_amps = 0;
    double rw_igniter_amps = 0;
    double rw_slop = 0;
    double rw_soft_mount = 0;
    double rw_delay = 0;
    double rw_crooked_motor = 0;
    double rw_crooked_sensor = 0;
    double rw_sensor_drift = 0;
    double rw_shake = 0;
    double rw_puff = 0;
    double rw_hot_day = 15;
    double rw_drag = 0;
    double rw_tail_grip = 0;
    double rw_plume_drag = 0;
    double rw_gusts = 0;
    double rw_thermals = 0;
    double rw_veer = 0;
    double rw_gust_twist = 0;
    double rw_ground = 0;
    // ...and what this one flight got. makeReal fills these in, they are not settings
    double rw_ascent_time = 1, rw_landing_time = 1, rw_ascent_peak = 0, rw_landing_peak = 0, rw_ascent_fade = 0, rw_landing_fade = 0;
    int rw_fault = 0;  // 1 = the landing motor never lights, 2 = the first motor lights it early
    double rw_claw_shape = 1, rw_claw_y = 0, rw_claw_z = 0, rw_claw_tau = 0, rw_volts = 0, rw_ohms = 0;
    double rw_shake_now = 0, rw_buzz_hz = 0, rw_puff_now = 0, rw_temp = 15, rw_plume = 1, rw_warm = 0, rw_veer_deg = 0, rw_twist = 0;

    // The rocket from the CAD
    std::string vehicle_file;
    bool vehicle_model;      // 1 = mass properties assembled from the CAD links every step, 0 = the fixed dry_* numbers
    double mechanism_dt;     // sub-step for the gimbal and leg joints (their stops are stiff)

    // Rocket body (the dry_* numbers are what the flight computer assumes; with vehicle_model = 1 they are
    // filled in from the CAD at start-up)
    double body_diameter, body_length, dry_mass, dry_cg, dry_inertia_pitch, dry_inertia_roll;
    double dry_cg_legs_out, dry_inertia_pitch_legs_out, dry_inertia_roll_legs_out;

    // Aerodynamics
    double cd_nose_first, cd_tail_first, cn_alpha, cd_crossflow, cp_nose_first, cp_tail_first;
    double cd_leg, cd_foot;
    // Strip aerodynamics (aero_model = 1): slender-body nose lift + Allen-Perkins crossflow on the body, see tools/aero_strip.py
    double aero_model, aero_eta, aero_body_start, aero_low_radius, aero_nose_base, aero_tail_potential, aero_strips;
    double aero_finA_area, aero_finA_x, aero_finA_cross, aero_finB_area, aero_finB_x, aero_finB_cross;

    // Motors: the landing motor sits above the ascent motor and kicks it out when it lights
    std::string motor_file, lab_ascent_motor;
    double motor_position, motor_length, motor_gap, eject_speed;
    double ascent_ignition_delay, landing_ignition_delay, ascent_thrust_scale, landing_thrust_scale;
    bool landing_motor;
    double thrust_roughness, roll_torque;

    // Thrust blocker claws on the landing motor
    double throttle_min;

    // TVC mount
    double gimbal_position, gimbal_misalignment_y_deg, gimbal_misalignment_z_deg;

    // Servos (KST X08H Plus, all five)
    double servo_supply_volts, servo_stall_torque, servo_speed_deg, servo_update_rate, servo_deadband_deg, servo_lag;

    // Hardware imperfections
    double gimbal_wobble_hz, gimbal_wobble_damping, control_delay, cg_offset, eject_kick_deg;
    double blocker_effectiveness, blocker_erosion, blocker_side_force, blocker_servo_offset_r_deg, blocker_servo_offset_l_deg;

    // Backlash in every joint (lost motion from the CAD clearances). backlash_scale multiplies all of them.
    double backlash_scale;
    double backlash_servo_deg, backlash_tvc_horn_end_mm, backlash_tvc_ujoint_mm, backlash_tvc_drive_end_mm;
    double backlash_tvc_yaw_axle_deg, backlash_tvc_pitch_axle_deg;
    double backlash_blocker_horn_pin_mm, backlash_blocker_claw_pin_mm, backlash_claw_pivot_mm;
    double backlash_keeper_slot_mm, backlash_leg_latch_mm;

    // Leg keeper, deploy spring, latch and feet
    double keeper_release_spread_deg;
    double leg_spring_k, leg_spring_torque_deployed, leg_hinge_friction, leg_stop_restitution;
    double plunger_force_start, plunger_force_end, plunger_ramp_friction, plunger_ramp_rise, plunger_shear_limit;
    double foot_crush_stress, tube_modulus;

    // Sensors
    double gyro_noise_deg, gyro_bias_deg, gyro_scale_error, vibration_gyro_deg;
    double accel_noise, accel_bias, vibration_accel, imu_misalignment_deg;
    double baro_noise, baro_lag, baro_airspeed_error;
    double gps_rate, gps_latency, gps_latency_jitter, gps_velocity_noise;
    double gps_dropout, gps_outage_rate, gps_multipath_height, gps_glitch;

    // Flight computer
    bool tvc_enabled;
    double control_rate, launch_time, kp, kd, rate_filter_hz, estimator_gain, gps_velocity_gain;
    double predict_ignition, predict_share, predict_speed;
    double landing_brake, touchdown_speed, max_fire_tilt_deg, drift_kill_time, max_lean_deg;
    double pad_return, pad_return_height, boost_max_lean_deg;
    double leg_release_speed;

    // Launch day
    double launch_tilt_deg, wind_speed, wind_direction_deg, gust_strength, wind_height, wind_shear;

    // The ground
    double ground_stiffness, max_touchdown_speed, max_slide_speed = 0;
    double bounciness, ground_friction, ground_slope_deg, ground_slope_direction_deg;
    double ground_bumps, ground_bump_size, ground_softness;

    // Simulation
    double physics_dt, max_time;

    // Monte Carlo spreads
    double mc_dry_mass_percent, mc_dry_cg, mc_thrust_percent, mc_ignition_delay, mc_misalignment_deg;
    double mc_launch_tilt_deg, mc_max_wind, mc_blocker_effect, mc_baro_airspeed, mc_max_slope_deg;
    double mc_backlash_spread, mc_servo_offset_deg, mc_leg_spring_percent, mc_foot_crush_percent, mc_plunger_limit_percent;
};

Config loadConfig(const std::string& path);
