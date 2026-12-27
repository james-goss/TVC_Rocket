#include "real_world.h"
#include <algorithm>
#include <cmath>
#include <random>

static double between(const double x[4], const double y[4], double at) {
    at = std::clamp(at, x[0], x[3]);
    int i = at < x[1] ? 0 : at < x[2] ? 1 : 2;
    return y[i] + (y[i + 1] - y[i]) * (at - x[i]) / (x[i + 1] - x[i]);
}
static const double VOLTS[4] = {3.8, 6.0, 7.4, 8.4};
double servoSpeedAt(double volts) { static const double y[4] = {60 / 0.18, 60 / 0.15, 60 / 0.12, 60 / 0.09}; return between(VOLTS, y, volts); }
double servoTorqueAt(double volts) { static const double y[4] = {0.235, 0.378, 0.474, 0.520}; return between(VOLTS, y, volts); }

void makeReal(Config& c, unsigned run) {
    const double k = c.real_world;
    if (k <= 0) return;
    std::mt19937 rng(run * 2654435761u + 77u);  // its own dice, so turning this on doesn't reshuffle anything else
    std::normal_distribution<double> gauss(0.0, 1.0);
    std::uniform_real_distribution<double> uniform(0.0, 1.0);
    auto g = [&](double size) { return size * k * gauss(rng); };         // either way, size = one standard deviation
    auto up = [&](double most) { return most * k * uniform(rng); };      // one way only, anywhere from nothing to most

    // Motors. Each one is its own: how strong, how long, how tall the first spike is, and whether it fades as it burns
    c.ascent_thrust_scale *= 1 + g(c.rw_motor_thrust);
    c.landing_thrust_scale *= 1 + g(c.rw_motor_thrust);
    c.rw_ascent_time = std::max(0.7, 1 + g(c.rw_motor_time));
    c.rw_landing_time = std::max(0.7, 1 + g(c.rw_motor_time));
    c.rw_ascent_peak = std::max(-0.6, g(c.rw_motor_peak));
    c.rw_landing_peak = std::max(-0.6, g(c.rw_motor_peak));
    c.rw_ascent_fade = g(c.rw_motor_fade);
    c.rw_landing_fade = g(c.rw_motor_fade);

    // Igniters. Most are close to normal, now and then one smoulders first
    auto light = [&](double& delay) {
        delay += g(c.rw_igniter_spread);
        if (uniform(rng) < c.rw_igniter_slow * k) delay += -c.rw_igniter_slow_by * std::log(1 - 0.98 * uniform(rng));
        delay = std::max(0.03, delay);
    };
    light(c.ascent_ignition_delay);
    light(c.landing_ignition_delay);
    double luck = uniform(rng);
    c.rw_fault = luck < c.rw_no_light * k ? 1 : luck < (c.rw_no_light + c.rw_early_light) * k ? 2 : 0;

    // Claws
    c.blocker_effectiveness *= std::max(0.3, 1 - up(c.rw_claw_leak));
    c.blocker_erosion += up(c.rw_claw_wear);
    c.rw_claw_shape = std::exp(g(c.rw_claw_curve));
    c.rw_claw_y = g(c.rw_claw_side);
    c.rw_claw_z = g(c.rw_claw_side);
    c.rw_claw_tau = c.rw_claw_lag * std::min(k, 1.0);

    // Battery and steering
    c.rw_volts = c.rw_battery_full - (c.rw_battery_full - c.rw_battery_low) * uniform(rng);
    c.rw_ohms = c.rw_battery_ohms * (0.7 + 0.8 * uniform(rng)) * std::max(k, 0.3);
    c.backlash_scale *= 1 + up(c.rw_slop);
    c.lab_blk_play *= 1 + up(c.rw_slop);
    c.gimbal_wobble_hz *= std::max(0.3, 1 - up(c.rw_soft_mount));
    c.gimbal_wobble_damping *= std::max(0.3, 1 - up(c.rw_soft_mount));
    c.control_delay += up(c.rw_delay);
    c.gimbal_misalignment_y_deg += g(c.rw_crooked_motor);
    c.gimbal_misalignment_z_deg += g(c.rw_crooked_motor);

    // Sensors
    c.imu_misalignment_deg += up(c.rw_crooked_sensor);
    c.accel_bias *= 1 + up(c.rw_sensor_drift);
    c.gyro_bias_deg *= 1 + up(c.rw_sensor_drift);
    c.rw_shake_now = c.rw_shake * k * std::exp(0.6 * gauss(rng));
    c.rw_buzz_hz = 60 + 340 * uniform(rng);
    c.rw_puff_now = g(c.rw_puff);
    c.rw_temp = 15 + (c.rw_hot_day - 15) * k * uniform(rng);

    // Air
    double drag = std::max(0.4, 1 + g(c.rw_drag));
    c.cd_nose_first *= drag;
    c.cd_tail_first *= std::max(0.4, 1 + g(c.rw_drag));
    c.cd_crossflow *= std::max(0.4, 1 + g(c.rw_drag));
    c.aero_tail_potential = std::min(1.0, c.aero_tail_potential + up(c.rw_tail_grip));
    c.rw_plume = 1 - std::min(0.95, up(c.rw_plume_drag));
    c.gust_strength *= std::max(0.3, 1 + g(c.rw_gusts));
    c.wind_shear *= std::max(0.3, 1 + g(c.rw_gusts));
    c.rw_warm = up(c.rw_thermals);
    c.rw_veer_deg = g(c.rw_veer);
    c.rw_twist = c.rw_gust_twist * k;

    // Ground
    c.ground_friction = std::max(0.2, c.ground_friction * std::exp(g(c.rw_ground)));
    c.ground_bumps *= std::exp(g(c.rw_ground));
}
