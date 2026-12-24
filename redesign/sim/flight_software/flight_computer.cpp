#include "flight_computer.h"
#include "blocker_keeper_map.h"
#include "tvc_command_map.h"
#include "vehicle.h"

const char* stateName(FlightState state) {
    switch (state) {
        case FlightState::Pad: return "Pad";
        case FlightState::Boost: return "Boost";
        case FlightState::Coast: return "Coast";
        case FlightState::LandingBurn: return "LandingBurn";
    }
    return "?";
}

FlightComputer::FlightComputer(const Config& cfg, const ThrustCurve& curve) : cfg(cfg), curve(curve) {
    average_thrust = curve.totalImpulse() / curve.burnTime();
    legs_released = cfg.lab_legs_fixed > 0;
}

Commands FlightComputer::update(const SensorData& data) {
    double dt = data.time - last_time;
    last_time = data.time;
    Commands cmd;

    if (state == FlightState::Pad) {
        calibrateOnPad(data, cmd);
        return cmd;
    }
    estimate(data, dt);
    if (state == FlightState::Coast && velocity.z < -6) drag_k += 0.05 * (std::clamp(data.accel.x / (velocity.z * velocity.z), 0.0, 0.1) - drag_k);  // air drag felt while falling, before the burn

    switch (state) {
        case FlightState::Boost:
            // Only a small lean: holding over the pad in wind means flying at an angle to the air,
            // which makes the coast tumble worse
            if (cfg.lab_aim_stop > 0 && data.time - state_start > cfg.lab_aim_stop) {  // straighten up before the motor stops, so it leaves the burn calm: 0 = straight up, 1 = straight into the air it feels
                Vec3 air = velocity - Vec3{cfg.lab_wx, cfg.lab_wy, 0};
                steer(data, normalize(normalize(air) * cfg.lab_aim_mix + Vec3{0, 0, 1} * (1 - cfg.lab_aim_mix)), cmd);
            } else steer(data, padDirection(data, cfg.pad_return, cfg.boost_max_lean_deg), cmd);  // (with lab_aim_T: climb slightly upwind, so the wind carries it back over the pad)
            // Burnout: the push along the nose drops off
            if (data.time - state_start > 1.0 && data.accel.x < 5.0) changeState(FlightState::Coast, data.time);
            break;

        case FlightState::Coast:
            if (cfg.lab_fin_ctrl > 0) steer(data, Vec3{0, 0, 1}, cmd);
            // Past the top and starting to fall: let the legs go while the air is still slow enough for their springs
            if (velocity.z < -cfg.leg_release_speed) sleeve_dropped = true;
            if (cfg.lab_leg_alt <= 0 && (velocity.z < -cfg.leg_release_speed || cfg.lab_release_at_burnout > 0)) releaseLegs();
            if (cfg.landing_motor && timeToLight(data)) {
                cmd.fire_landing = true;
                landing_lit_at = data.time + cfg.landing_ignition_delay;
                changeState(FlightState::LandingBurn, data.time);
            }
            break;

        case FlightState::LandingBurn:
            if (cfg.lab_leg_alt <= 0 || (altitude < cfg.lab_leg_alt && data.time > landing_lit_at + 0.1)) releaseLegs();  // in case the coast was too short to do it
            sleeve_dropped = true;
            // Fly toward the pad up high, but arrive with no sideways speed
            steer(data, padDirection(data, cfg.pad_return * std::clamp(altitude / cfg.pad_return_height, 0.0, 1.0),
                                     cfg.max_lean_deg), cmd);
            cmd.throttle = landingThrottle(data);
            // The feet hit the ground: a jolt far above anything the motor can give. Stop pushing, or it hops
            if (cfg.lab_fc_touch > 0 && data.time > landing_lit_at + 0.5 && altitude < 1.2 && length(data.accel) > 35) touched = true;
            if (touched) cmd.throttle = cfg.throttle_min;
            last_throttle = cmd.throttle;
            if (cfg.lab_trim > 0 && !touched) {
                double step = trim_t < 0 ? 0 : std::clamp(data.time - trim_t, 0.0, 0.05); trim_t = data.time;
                double full = curve.thrust(data.time - landing_lit_at);
                expected += (cmd.throttle - expected) * std::min(1.0, step / 0.06);
                double felt = (data.accel.x - drag_k * velocity.z * velocity.z) * mass / std::max(full, 4.0), asked = cmd.throttle;
                bool free = asked < 0.98 && asked > cfg.throttle_min + 0.02;
                if (full > 4 && data.time - landing_lit_at > 0.25 && free) trim = std::clamp(trim + cfg.lab_trim * step * (expected - felt), -0.2, 0.2);
                cmd.throttle = std::clamp(cmd.throttle + trim, cfg.throttle_min, 1.0);
            }
            break;

        default:
            break;
    }
    if (cfg.lab_att_T > 0 && !touched && velocity.z < 1 && (state == FlightState::Coast || (state == FlightState::LandingBurn && cfg.lab_att_burn > 0))) {
        bool lit = state == FlightState::LandingBurn && data.time > landing_lit_at + 0.1;
        Vec3 to = rotateBack(attitude, lit ? padDirection(data, cfg.pad_return * std::clamp(altitude / cfg.pad_return_height, 0.0, 1.0), cfg.max_lean_deg) : Vec3{0, 0, 1});
        double angle = std::acos(std::clamp(to.x, -1.0, 1.0));
        Vec3 want = (normalize(cross({1, 0, 0}, to)) * angle * cfg.lab_att_kp - (data.gyro - gyro_bias) * cfg.lab_att_kd) * inertia;
        double size = std::hypot(want.y, want.z), k = size > cfg.lab_att_T ? cfg.lab_att_T / size : 1;
        cmd.att_y = want.y * k; cmd.att_z = want.z * k;
    }
    servoCommands(cmd);
    return cmd;
}

void FlightComputer::releaseLegs() {
    if (legs_released) return;
    legs_released = true;
    massNumbers();
}

// Turn the wanted gimbal tilt and throttle into servo horn angles with the CAD maps
void FlightComputer::servoCommands(Commands& cmd) const {
    float yaw_servo = 0, pitch_servo = 0;
    tvc_command((float)(cmd.gimbal_z / DEG / cfg.lab_gimbal_scale), (float)(cmd.gimbal_y / DEG / cfg.lab_gimbal_scale), &yaw_servo, &pitch_servo);
    cmd.tvc_yaw_servo_deg = yaw_servo;
    cmd.tvc_pitch_servo_deg = pitch_servo;

    // Full close blocks 1 - throttle_min of the thrust, so the share of full close is the wanted loss over that
    double share = std::clamp((1 - cmd.throttle) / (1 - cfg.throttle_min), 0.0, 1.0);
    cmd.blocker_servo_deg = blocker_servo_for_share((float)share);
    cmd.release_legs = legs_released;
    cmd.drop_sleeve = sleeve_dropped;
    cmd.keeper_servo_deg = legs_released ? KEEPER_RELEASE_DEG : KEEPER_HOLD_DEG;
}

// Sit still and average the sensors. That gives the gyro bias, which way is up, and the
// barometer reading at ground level. Then light the ascent motor.
void FlightComputer::calibrateOnPad(const SensorData& data, Commands& cmd) {
    gyro_sum += data.gyro;
    accel_sum += data.accel;
    baro_sum += data.baro_altitude;
    samples++;
    if (data.time < cfg.launch_time) return;

    gyro_bias = gyro_sum / samples;
    attitude = rotationBetween(accel_sum / samples, {0, 0, 1});
    ground_altitude = baro_sum / samples;
    cmd.fire_ascent = true;
    changeState(FlightState::Boost, data.time);
}

void FlightComputer::changeState(FlightState next, double time) {
    state = next;
    state_start = time;
    massNumbers();
}

// Rough mass numbers, pretending the burning motor is half used up. The spent ascent motor
// gets kicked out when the landing motor lights. The legs weigh in differently once they are out.
void FlightComputer::massNumbers() {
    double full = curve.totalMass();
    double half = full - curve.propellantMass() / 2;
    const ThrustCurve& now = state == FlightState::Boost && ascent_curve.burnTime() > 0 ? ascent_curve : curve;
    average_thrust = now.totalImpulse() / now.burnTime();
    MassProps p = (state == FlightState::Boost) ? massProperties(cfg, ascent_curve.totalMass() - ascent_curve.propellantMass() / 2, full, legs_released)
                                                : massProperties(cfg, 0, half, legs_released);
    mass = p.mass;
    inertia = p.inertia_pitch;
    lever_arm = p.cg - cfg.gimbal_position;
}

void FlightComputer::estimate(const SensorData& data, double dt) {
    // Attitude: integrate the gyro. Flights are short, so the drift stays small.
    Vec3 rate = data.gyro - gyro_bias;
    attitude = normalize(attitude * fromAxisAngle(rate, length(rate) * dt));

    Vec3 a_body = data.accel;
    if (cfg.lab_fc_imu_comp > 0 && cfg.lab_imu_x >= 0) {  // move the reading from the IMU to the CG
        Vec3 r{cfg.lab_imu_x - (cfg.gimbal_position + lever_arm), 0, 0};
        Vec3 raw = dt > 0 ? (rate - rate_prev) / dt : Vec3{};
        alpha_f += (raw - alpha_f) * 0.4;
        a_body = a_body - cross(rate, cross(rate, r)) - cross(alpha_f, r);
    }
    rate_prev = rate;
    // Velocity: integrate the accelerometer, which feels every force except gravity
    velocity += (rotate(attitude, a_body) - Vec3{0, 0, GRAVITY}) * dt;

    // Altitude: integrate the velocity, and gently pull both toward the barometer
    double w = cfg.estimator_gain;
    double error = data.baro_altitude - ground_altitude - altitude;
    if (cfg.lab_fc_baro > 0) error -= cfg.lab_fc_baro * dot(velocity, velocity) / (2 * GRAVITY);  // moving air makes the barometer read high by a known amount
    if (data.time - laser_seen < 0.3) error = 0;  // the laser is better
    if (data.laser_new && altitude < 12 && std::fabs(data.laser_height - altitude) < 3) { altitude += 0.2 * (data.laser_height - altitude); laser_seen = data.time; }
    altitude += (velocity.z + 2 * w * error) * dt;
    velocity.z += w * w * error * dt;
    position += Vec3{velocity.x, velocity.y, 0} * dt;

    // GPS velocity is good but arrives gps_latency late. Compare each fix with what we thought
    // back then, and nudge today's estimate by part of the difference.
    history.push_back({data.time, velocity});
    while (history.front().time < data.time - 1.0) history.pop_front();
    if (data.gps_new) {
        Vec3 then = history.front().velocity;
        for (const Snapshot& s : history)
            if (s.time <= data.time - cfg.gps_latency) then = s.velocity;
        velocity += (data.gps_velocity - then) * cfg.gps_velocity_gain;
    }
}

// Point the nose at target (a world direction) with PD control on the gimbal
void FlightComputer::steer(const SensorData& data, Vec3 target, Commands& cmd) {
    bool fins_on = cfg.lab_fin_ctrl > 0 && !(cfg.lab_drop > 0 && sleeve_dropped) && !(state == FlightState::LandingBurn && data.time > landing_lit_at);
    bool burning = data.accel.x >= 2.0 && state != FlightState::Coast;
    if (!cfg.tvc_enabled || (!burning && !fins_on)) return;
    if (cfg.lab_fc_rest > 0 && state == FlightState::LandingBurn && data.time > landing_lit_at + curve.burnTime() + 0.3) return;  // down, or out of motor: hold still

    // How far, and around which axis, the nose has to turn to reach the target. Using the real
    // angle (not just its sideways part) keeps this right even when we're tipped way over.
    Vec3 to = rotateBack(attitude, target);
    double angle = std::acos(std::clamp(to.x, -1.0, 1.0));
    Vec3 error = normalize(cross({1, 0, 0}, to)) * angle;
    Vec3 rate = data.gyro - gyro_bias;
    // Low-pass the rate so the derivative term does not drive the gimbal's own flex mode (restarts after any gap in steering)
    if (cfg.rate_filter_hz > 0) {
        double dt = data.time - rate_filter_time;
        if (rate_filter_time < 0 || dt > 0.05) rate_filtered = rate;
        else {
            double tau = 1.0 / (2 * PI * cfg.rate_filter_hz);
            rate_filtered += (rate - rate_filtered) * (dt / (tau + dt));
        }
        rate_filter_time = data.time;
        rate = rate_filtered;
    }

    // The angular acceleration we want, then the gimbal angle that gives it
    Vec3 want = error * cfg.kp - rate * cfg.kd;
    if (state == FlightState::Boost && cfg.lab_boost_kp > 0) want = error * cfg.lab_boost_kp - rate * cfg.lab_boost_kd;
    double thrust_now = average_thrust;
    if (cfg.lab_fc_sched > 0) {  // use the thrust we expect right now, claws included
        if (state == FlightState::Boost) thrust_now = ascent_curve.thrust(data.time - state_start - cfg.ascent_ignition_delay);
        else thrust_now = curve.thrust(data.time - landing_lit_at) * last_throttle;
        thrust_now = std::clamp(thrust_now, 5.0, 25.0);
    }
    double torque_per_radian = burning ? thrust_now * lever_arm : 0;
    if (fins_on) {  // the fins on the spent motor steer too. Their push follows the airspeed along the rocket, and flips when falling tail first
        double u = rotateBack(attitude, velocity).x;
        torque_per_radian += 0.5 * 1.225 * u * std::fabs(u) * cfg.lab_P1_cn * 2 * cfg.lab_P1_area * (cfg.gimbal_position + lever_arm - cfg.lab_P1_x);
        if (!burning) want = error * cfg.lab_coast_kp - rate * cfg.lab_coast_kd;
        double soft = burning ? cfg.lab_soft_boost : cfg.lab_soft;  // gentle while nearly straight, full strength from 12 deg off
        if (soft > 0 && state != FlightState::LandingBurn) want = want * (soft + (1 - soft) * std::clamp((angle / DEG - 5) / 7, 0.0, 1.0));
        if (std::fabs(torque_per_radian) < 0.02) torque_per_radian = torque_per_radian < 0 ? -0.02 : 0.02;
    }
    cmd.gimbal_y = -want.y * inertia / torque_per_radian;
    cmd.gimbal_z = -want.z * inertia / torque_per_radian;
    if (!burning && cfg.lab_fin_vhi > 0) {  // coasting: the fins only grip while there is air over them, so ease off as we slow down and rest near the top
        double k = std::clamp((rotateBack(attitude, velocity).x - cfg.lab_fin_vlo) / (cfg.lab_fin_vhi - cfg.lab_fin_vlo), 0.0, 1.0);
        double size = std::hypot(cmd.gimbal_y, cmd.gimbal_z), most = 10 * DEG;
        if (size > most) k *= most / size;
        cmd.gimbal_y *= k; cmd.gimbal_z *= k;
    }
}

// Which way to point while a motor burns: head back toward the pad (return_gain m/s per meter
// away), leaning to reach that sideways speed within drift_kill_time
Vec3 FlightComputer::padDirection(const SensorData& data, double return_gain, double max_lean_deg) const {
    double push = std::max(data.accel.x, 1.0);  // what the motor gives us right now, m/s^2
    Vec3 want = Vec3{-position.x, -position.y, 0} * return_gain;
    if (state == FlightState::Boost && cfg.lab_aim_T > 0) want = Vec3{-position.x - cfg.lab_aim_c * cfg.lab_wx * easeWind(), -position.y - cfg.lab_aim_c * cfg.lab_wy * easeWind(), 0} * (1 / cfg.lab_aim_T);
    Vec3 side = (want - Vec3{velocity.x, velocity.y, 0}) * (1 / cfg.drift_kill_time);
    double most = push * std::sin(max_lean_deg * DEG);
    if (length(side) > most) side = normalize(side) * most;
    return normalize(Vec3{side.x, side.y, std::sqrt(push * push - dot(side, side))});
}

// Light the landing motor once we're falling fast enough that we need our planned braking to stop
// at the ground. Look ahead by the igniter delay, since that's where we'll be when it lights.
bool FlightComputer::timeToLight(const SensorData& data) const {
    if (cfg.lab_fire_vz != 0) return velocity.z < -cfg.lab_fire_vz && sleeve_dropped;  // light just past the top, so it never falls fast without steering
    if (velocity.z > -2) return false;  // not really falling yet

    double delay = cfg.landing_ignition_delay;
    double height = altitude + velocity.z * delay - 0.5 * GRAVITY * delay * delay;
    double speed = -velocity.z + GRAVITY * delay;
    double braking_needed = speed * speed / (2 * std::max(height, 0.1));
    if (cfg.predict_ignition > 0.5) {
        // Fly the planned burn forward with the real thrust curve (predict_share of full thrust) and light as late as
        // possible while we still arrive at predict_speed or slower. braking_needed stays for the urgent test below.
        double up = 1.0;  // thrust assumed straight up; the steering keeps the lean small in the burn
        double h = height, v = -speed, t = 0, dt = 0.01;
        double bt = curve.burnTime();
        while (h > 0 && t < bt + 2.0) {
            double thr = cfg.predict_share;
            double full = curve.thrust(t);
            double a = thr * full * up / std::max(mass, 0.1) - GRAVITY;
            v += a * dt; h += v * dt; t += dt;
            if (v > 0 && h > 0 && t > bt) break;  // dry and still up: overshoot, no problem
        }
        double arrive = (h <= 0) ? -v : 0;
        if (cfg.lab_plan > 0) {  // light when full braking would bring us to the settling speed just above the grass
            h = height; v = -speed; t = 0;
            while (h > 0 && v < -cfg.touchdown_speed && t < bt) { v += (cfg.predict_share * curve.thrust(t) / std::max(mass, 0.1) - GRAVITY) * dt; h += v * dt; t += dt; }
            if (h > cfg.lab_flare + cfg.lab_plan_slack) return false;
        } else if (arrive < cfg.predict_speed) return false;
    } else if (braking_needed < cfg.landing_brake) return false;

    // If the nose will be tipped way over by then, wait for the tumble to swing back, unless
    // waiting would need much harder braking than planned
    Vec3 rate = data.gyro - gyro_bias;
    Quat soon = attitude * fromAxisAngle(rate, length(rate) * delay);
    bool tipped = tiltDegrees(soon) > cfg.max_fire_tilt_deg;
    bool urgent = braking_needed > 1.2 * cfg.landing_brake;
    return !tipped || urgent;
}

// Paddles: follow a braking curve. At each height there's a speed we should be falling at
// (braking evenly at landing_brake, easing to touchdown_speed at the ground). Falling too fast,
// open the paddles. Too slow, close them.
double FlightComputer::landingThrottle(const SensorData& data) const {
    double full_thrust = curve.thrust(data.time - landing_lit_at);
    if (full_thrust <= 0) return 1;  // motor isn't burning yet (as far as we know)

    double height = std::max(altitude, 0.0);
    double above = std::max(height - cfg.lab_flare, 0.0);  // flare: finish braking this far up, then settle at touchdown_speed
    double target_speed = -std::sqrt(2 * cfg.landing_brake * above) - cfg.touchdown_speed;
    double braking = (cfg.lab_flare > 0 ? above > 0 : height > 0.2) ? cfg.landing_brake : 0;
    if (cfg.lab_vcap > 0 && target_speed < -cfg.lab_vcap) { target_speed = -cfg.lab_vcap; braking = 0; }  // never fall faster than the motor can steer
    if (cfg.lab_share_plan > 0 && height > cfg.lab_share_low) {
        // Aim for the speed from which lab_share_plan of the motor's real remaining thrust just stops us at the ground,
        // so the plan never asks for more braking than the motor has left.
        double t0 = data.time - landing_lit_at, lo = cfg.lab_share_td, hi = 40;
        for (int i = 0; i < 9; i++) {
            double v0 = 0.5 * (lo + hi), h = height, v = -v0, t = t0, dt = 0.03;
            while (h > 0 && v < -cfg.lab_share_td) { v += (cfg.lab_share_plan * curve.thrust(t) / std::max(mass, 0.1) - GRAVITY) * dt; h += v * dt; t += dt; }
            (h > 0 ? lo : hi) = v0;  // stopped above the ground: could come in faster
        }
        target_speed = -0.5 * (lo + hi);
        braking = std::max(0.0, cfg.lab_share_plan * full_thrust / std::max(mass, 0.1) - GRAVITY);
    }
    if (cfg.lab_burn_margin > 0) {  // be down before the motor runs out: slowing evenly to a stop takes 2 h / v, so never fall slower than that allows
        double left = curve.burnTime() - (data.time - landing_lit_at) - cfg.lab_burn_margin;
        double need = left > 0.15 ? 2 * height / left - cfg.lab_need_td : 0;
        if (cfg.lab_plan > 0) {  // brake first, settle last: fall no slower than gets us down in time at a steady speed
            left = std::max(left, 0.12);
            need = height / left;
            double vmax = std::sqrt(2 * cfg.landing_brake * height);  // but never faster than the motor can still stop
            need = std::min(need, std::max(vmax, cfg.touchdown_speed));
        }
        if (need > -target_speed && height > 0.3) { target_speed = -std::min(need, 25.0); braking = std::min(cfg.landing_brake, target_speed * target_speed / (2 * height)); }
    }
    double wanted_accel = braking + (cfg.lab_td_gain > 0 ? cfg.lab_td_gain : 3.0) * (target_speed - velocity.z);

    // Only the upward part of the thrust slows us down
    double pointing_up = std::max(rotate(attitude, {1, 0, 0}).z, 0.5);
    double wanted_thrust = (wanted_accel + GRAVITY) * mass / pointing_up;
    double least = cfg.throttle_min;
    if (cfg.lab_steer_thr > 0 && altitude > 1.5) least = std::clamp(cfg.lab_steer_thr / full_thrust * std::clamp((tiltDegrees(attitude) - 3) / 5, 0.0, 1.0), cfg.throttle_min, 1.0);  // leaning: keep enough thrust to push it back upright
    return std::clamp(wanted_thrust / full_thrust, least, 1.0);
}
