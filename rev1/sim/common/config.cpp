#include "config.h"
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>

Config loadConfig(const std::string& path) {
    std::ifstream file(path);
    if (!file) {
        std::cerr << "Could not open " << path << "\n";
        std::exit(1);
    }

    // Read "name = value" lines. Anything after a # is a comment. If a name shows up twice,
    // the last one wins, so a test can add overrides to the end of the file.
    std::map<std::string, std::string> values;
    std::string line;
    while (std::getline(file, line)) {
        line = line.substr(0, line.find('#'));
        size_t equals = line.find('=');
        if (equals == std::string::npos) continue;

        std::string name, value;
        std::stringstream(line.substr(0, equals)) >> name;
        std::stringstream(line.substr(equals + 1)) >> value;
        values[name] = value;
    }

    // Take each setting out of the file. Every one has to be there.
    bool missing = false;
    auto take = [&](const std::string& name) {
        if (!values.count(name)) {
            std::cerr << "Missing setting '" << name << "' in " << path << "\n";
            missing = true;
            return std::string("0");
        }
        std::string value = values[name];
        values.erase(name);
        return value;
    };

    Config c;
    #define READ(name) c.name = std::stod(take(#name))
    c.vehicle_file = take("vehicle_file");
    READ(vehicle_model); READ(mechanism_dt);

    READ(body_diameter); READ(body_length); READ(dry_mass); READ(dry_cg); READ(dry_inertia_pitch); READ(dry_inertia_roll);
    READ(dry_cg_legs_out); READ(dry_inertia_pitch_legs_out); READ(dry_inertia_roll_legs_out);
    READ(cd_nose_first); READ(cd_tail_first); READ(cn_alpha); READ(cd_crossflow); READ(cp_nose_first); READ(cp_tail_first);
    READ(cd_leg); READ(cd_foot);
    READ(aero_model); READ(aero_eta); READ(aero_body_start); READ(aero_low_radius); READ(aero_nose_base); READ(aero_tail_potential); READ(aero_strips);
    READ(aero_finA_area); READ(aero_finA_x); READ(aero_finA_cross); READ(aero_finB_area); READ(aero_finB_x); READ(aero_finB_cross);

    c.motor_file = take("motor_file");
    READ(motor_position); READ(motor_length); READ(motor_gap); READ(eject_speed);
    READ(ascent_ignition_delay); READ(landing_ignition_delay); READ(ascent_thrust_scale); READ(landing_thrust_scale);
    READ(landing_motor); READ(thrust_roughness); READ(roll_torque);
    READ(throttle_min);

    READ(gimbal_position); READ(gimbal_misalignment_y_deg); READ(gimbal_misalignment_z_deg);

    READ(servo_supply_volts); READ(servo_stall_torque); READ(servo_speed_deg); READ(servo_update_rate);
    READ(servo_deadband_deg); READ(servo_lag);

    READ(gimbal_wobble_hz); READ(gimbal_wobble_damping); READ(control_delay); READ(cg_offset); READ(eject_kick_deg);
    READ(blocker_effectiveness); READ(blocker_erosion); READ(blocker_side_force);
    READ(blocker_servo_offset_r_deg); READ(blocker_servo_offset_l_deg);

    READ(backlash_scale);
    READ(backlash_servo_deg); READ(backlash_tvc_horn_end_mm); READ(backlash_tvc_ujoint_mm); READ(backlash_tvc_drive_end_mm);
    READ(backlash_tvc_yaw_axle_deg); READ(backlash_tvc_pitch_axle_deg);
    READ(backlash_blocker_horn_pin_mm); READ(backlash_blocker_claw_pin_mm); READ(backlash_claw_pivot_mm);
    READ(backlash_keeper_slot_mm); READ(backlash_leg_latch_mm);

    READ(keeper_release_spread_deg);
    READ(leg_spring_k); READ(leg_spring_torque_deployed); READ(leg_hinge_friction); READ(leg_stop_restitution);
    READ(plunger_force_start); READ(plunger_force_end); READ(plunger_ramp_friction); READ(plunger_ramp_rise);
    READ(plunger_shear_limit);
    READ(foot_crush_stress); READ(tube_modulus);

    READ(gyro_noise_deg); READ(gyro_bias_deg); READ(gyro_scale_error); READ(vibration_gyro_deg);
    READ(accel_noise); READ(accel_bias); READ(vibration_accel); READ(imu_misalignment_deg);
    READ(baro_noise); READ(baro_lag); READ(baro_airspeed_error);
    READ(gps_rate); READ(gps_latency); READ(gps_latency_jitter); READ(gps_velocity_noise);
    READ(gps_dropout); READ(gps_outage_rate); READ(gps_multipath_height); READ(gps_glitch);

    READ(tvc_enabled); READ(control_rate); READ(launch_time); READ(kp); READ(kd); READ(rate_filter_hz); READ(estimator_gain);
    READ(gps_velocity_gain); READ(landing_brake); READ(predict_ignition); READ(predict_share); READ(predict_speed); READ(touchdown_speed); READ(max_fire_tilt_deg);
    READ(drift_kill_time); READ(max_lean_deg); READ(pad_return);
    READ(pad_return_height); READ(boost_max_lean_deg); READ(leg_release_speed);

    READ(launch_tilt_deg); READ(wind_speed); READ(wind_direction_deg); READ(gust_strength); READ(wind_height); READ(wind_shear);

    READ(ground_stiffness); READ(max_touchdown_speed);
    READ(bounciness); READ(ground_friction); READ(ground_slope_deg); READ(ground_slope_direction_deg);
    READ(ground_bumps); READ(ground_bump_size); READ(ground_softness);

    READ(physics_dt); READ(max_time);

    READ(mc_dry_mass_percent); READ(mc_dry_cg); READ(mc_thrust_percent); READ(mc_ignition_delay); READ(mc_misalignment_deg);
    READ(mc_launch_tilt_deg); READ(mc_max_wind); READ(mc_blocker_effect); READ(mc_baro_airspeed); READ(mc_max_slope_deg);
    READ(mc_backlash_spread); READ(mc_servo_offset_deg); READ(mc_leg_spring_percent); READ(mc_foot_crush_percent); READ(mc_plunger_limit_percent);
    #define OPT(name) if (values.count(#name)) c.name = std::stod(take(#name))
    if (values.count("lab_ascent_motor")) c.lab_ascent_motor = take("lab_ascent_motor");
    OPT(lab_rail); OPT(lab_smooth); OPT(lab_dead); OPT(lab_slew); OPT(lab_ki); OPT(lab_ki_max); OPT(lab_land_kp); OPT(lab_land_kd); OPT(lab_soft_land); OPT(lab_boost_filter); OPT(lab_rel_up); OPT(lab_dbg2); OPT(lab_gimbal_max); OPT(lab_guide); OPT(lab_felt); OPT(lab_feel_wind); OPT(lab_fw_k1); OPT(lab_fw_k2); OPT(lab_fw_tau); OPT(lab_fw_h); OPT(lab_gd_up_wind); OPT(lab_gd_ff); OPT(lab_gd_kl); OPT(lab_turn); OPT(lab_gd_kb); OPT(lab_gd_kf); OPT(lab_gd_Tc); OPT(lab_gd_TL); OPT(lab_gd_climb); OPT(lab_gd_land); OPT(lab_gd_vel); OPT(lab_gd_up); OPT(lab_gd_end); OPT(lab_gd_tau); OPT(lab_gd_west); OPT(lab_gd_h0); OPT(lab_fan_x); OPT(lab_att_vz); OPT(lab_att_tau); OPT(lab_att_fade);
    OPT(lab_gd_home); OPT(lab_bump); OPT(lab_grip); OPT(lab_push_lo); OPT(lab_push_hi); OPT(lab_can_r); OPT(lab_gd_cut); OPT(lab_gd_cv); OPT(lab_gd_cl); OPT(lab_gd_ck); OPT(lab_clear); OPT(lab_gd_far); OPT(lab_gd_share); OPT(lab_turn_up); OPT(lab_home_far); OPT(lab_spare); OPT(lab_lower); OPT(lab_home_h); OPT(lab_fin_fall); OPT(lab_tilt_max); OPT(lab_P2_missing); OPT(lab_aim_stop); OPT(lab_aim_mix); OPT(lab_aim_wmax); OPT(lab_plan); OPT(lab_plan_slack); OPT(lab_flare); OPT(lab_need_td); OPT(lab_aim_c); OPT(lab_aim_T); OPT(lab_wind_err); OPT(lab_wx); OPT(lab_wy); OPT(lab_gf_A); OPT(lab_gf_x); OPT(lab_gf_cds); OPT(lab_leg_alt); OPT(lab_td_gain); OPT(lab_lean_low); OPT(lab_lowfix); OPT(lab_upspring); OPT(lab_soft); OPT(lab_soft_boost); OPT(lab_boost_kp); OPT(lab_boost_kd); OPT(lab_fin_vlo); OPT(lab_fin_vhi); OPT(lab_link2); OPT(lab_gsv_speed); OPT(lab_gsv_stall); OPT(lab_gsv_acc); OPT(lab_gimbal_I); OPT(lab_fc_rest); OPT(lab_dbg); OPT(lab_burn_margin); OPT(lab_fc_touch); OPT(lab_fc_baro); OPT(lab_laser); OPT(lab_laser_drop); OPT(lab_laser_err); OPT(lab_att_T); OPT(lab_att_H); OPT(lab_att_kp); OPT(lab_att_kd); OPT(lab_att_burn); OPT(lab_share_plan); OPT(lab_share_low); OPT(lab_share_td); OPT(lab_vcap); OPT(lab_steer_thr); OPT(lab_fire_vz); OPT(lab_legs_down); OPT(lab_leg_spring); OPT(lab_leg_curve); OPT(lab_min_wind); OPT(lab_P2_spring); OPT(lab_P2_hinge); OPT(lab_drop); OPT(lab_drop_speed); OPT(lab_sep_cda); OPT(lab_sep_hold); OPT(lab_fin_ctrl); OPT(lab_can_m); OPT(lab_can_x); OPT(lab_fin_cn_mc); OPT(lab_coast_kp); OPT(lab_coast_kd); OPT(lab_foot_r); OPT(lab_contact); OPT(lab_imu_x);
    OPT(lab_fc_imu_comp);
    OPT(max_slide_speed);
    OPT(fc_learn); OPT(fc_claw_tau); OPT(fc_motor_sure); OPT(fc_claws_sure); OPT(fc_learn_noise); OPT(fc_motor_drift); OPT(fc_claws_drift);
    OPT(fc_brake_hard); OPT(fc_sync); OPT(fc_warm_air); OPT(fc_burnout_wait); OPT(fc_leg_wait); OPT(fc_level); OPT(fc_level_max);
    OPT(real_world); OPT(rw_motor_thrust); OPT(rw_motor_time); OPT(rw_motor_peak); OPT(rw_motor_fade); OPT(rw_igniter_spread); OPT(rw_igniter_slow); OPT(rw_igniter_slow_by); OPT(rw_no_light); OPT(rw_early_light); OPT(rw_claw_leak); OPT(rw_claw_wear); OPT(rw_claw_curve); OPT(rw_claw_side); OPT(rw_claw_lag); OPT(rw_claw_arm); OPT(rw_battery_full); OPT(rw_battery_low); OPT(rw_battery_ohms); OPT(rw_servo_amps); OPT(rw_igniter_amps); OPT(rw_slop); OPT(rw_soft_mount); OPT(rw_delay); OPT(rw_crooked_motor); OPT(rw_crooked_sensor); OPT(rw_sensor_drift); OPT(rw_shake); OPT(rw_puff); OPT(rw_hot_day); OPT(rw_drag); OPT(rw_tail_grip); OPT(rw_plume_drag); OPT(rw_gusts); OPT(rw_thermals); OPT(rw_veer); OPT(rw_gust_twist); OPT(rw_ground);
    OPT(lab_aero_face);
    OPT(lab_stowed_drag);
    OPT(lab_mc_burn_time);
    OPT(lab_burnthrough);
    OPT(lab_legs_fixed);
    OPT(lab_gimbal_scale);
    OPT(lab_fc_sched);
    OPT(lab_fc_ff);
    OPT(lab_gps_tilt_loss);
    OPT(lab_foot_scale);
    OPT(lab_release_at_burnout);
    OPT(lab_P1_n);
    OPT(lab_P1_area);
    OPT(lab_P1_x);
    OPT(lab_P1_r);
    OPT(lab_P1_tilt);
    OPT(lab_P1_cn);
    OPT(lab_P1_when);
    OPT(lab_P2_n);
    OPT(lab_P2_area);
    OPT(lab_P2_x);
    OPT(lab_P2_r);
    OPT(lab_P2_tilt);
    OPT(lab_P2_cn);
    OPT(lab_P2_when);
    OPT(lab_X1_m);
    OPT(lab_X1_x);
    OPT(lab_X2_m);
    OPT(lab_X2_x);
    OPT(lab_X3_m);
    OPT(lab_X3_x);
    OPT(lab_X4_m);
    OPT(lab_X4_x);
    OPT(lab_blk_range);
    OPT(lab_blk_play);
    OPT(lab_blk_bias);
    OPT(lab_blk_bias_sd);
    OPT(lab_trim);
    #undef READ

    // Anything left over is probably a typo
    for (auto& [name, value] : values)
        std::cerr << "Warning: unknown setting '" << name << "' in " << path << "\n";
    if (missing) std::exit(1);
    return c;
}
