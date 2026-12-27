#include "simulation.h"
#include <cmath>
#include <deque>
#include <fstream>
#include <random>
#include "flight_computer.h"
#include "hardware.h"
#include "mechanism.h"
#include "physics.h"
#include "vehicle.h"

// Heights of the field around the pad, so the viewer can draw it
static void writeTerrain(const Ground& ground, const std::string& path) {
    std::ofstream out(path);
    double size = 12, step = 0.25;
    out << "size,step,slope_x,slope_y\n" << size << "," << step << "," << ground.slope_x << "," << ground.slope_y << "\n";
    for (double y = -size; y <= size + 1e-9; y += step) {
        for (double x = -size; x <= size + 1e-9; x += step)
            out << ground.height(x, y) << (x + step <= size + 1e-9 ? "," : "\n");
    }
}

// The carbon tube is 14 mm outside and 12 mm inside. Pushed sideways at the foot it bends like a cantilever:
// stiffness 3 E I / L^3.
extern double g_leg_open, g_leg_side, g_leg_both, g_leg_axial;
static double tubeStiffness(const Config& cfg, const VehicleData& v) {
    double od = v.legs.tube_od, id = od - 2 * 0.001;  // 1 mm wall (CAD: 14 x 12 mm tube)
    double I = PI / 64 * (std::pow(od, 4) - std::pow(id, 4));
    double L = length(v.legs.leg[0].foot_stowed - v.legs.leg[0].hinge_origin);
    return 3 * cfg.tube_modulus * I / (L * L * L);
}

FlightResult runFlight(const Config& truth, const Config& nominal, const VehicleData& vehicle, const ThrustCurve& curve,
                       unsigned seed, const std::string& log_path) {
    std::mt19937 rng(seed);
    Sensors sensors(truth, rng);
    Wind wind(truth);
    Ground ground(truth, rng);
    ThrustCurve ascent_curve = curve;
    if (!truth.lab_ascent_motor.empty()) { ascent_curve = ThrustCurve(); ascent_curve.load(truth.lab_ascent_motor); }
    Config known = nominal;
    if (nominal.lab_aim_T > 0 && nominal.lab_feel_wind <= 0) {  // the wind read off a pocket wind meter at the pad and typed in, with reading errors
        std::mt19937 own((unsigned)(truth.wind_speed * 1e6) + 17u); std::normal_distribution<double> g(0.0, 1.0);
        double e = nominal.lab_wind_err, sp = std::max(0.0, truth.wind_speed * (1 + 0.6 * e * g(own)) + 1.2 * e * g(own)), a = (truth.wind_direction_deg + 40 * e * g(own)) * DEG;
        known.lab_wx = sp * std::cos(a); known.lab_wy = sp * std::sin(a);
    }
    FlightComputer computer(known, curve);
    computer.setAscentMotor(ascent_curve);
    Mechanism mech(vehicle, truth, nominal, rng);
    ThrustNoise flutter;

    // Which way things are off on this particular rocket: random directions across it
    std::normal_distribution<double> gauss(0.0, 1.0);
    auto sideways = [&]() { return normalize(Vec3{0, gauss(rng), gauss(rng)}); };
    Vec3 cg_shift = sideways() * truth.cg_offset;
    Vec3 kick_direction = sideways();

    const bool real = truth.real_world > 0;
    ThrustCurve ascent_real = ascent_curve.shaped(truth.rw_ascent_peak, truth.rw_ascent_fade), landing_real = curve.shaped(truth.rw_landing_peak, truth.rw_landing_fade);
    Motor ascent{&ascent_real, truth.ascent_thrust_scale};
    Motor landing{&landing_real, truth.landing_thrust_scale};
    if (truth.lab_mc_burn_time > 0 && seed > 0) { std::mt19937 r2(seed * 7919u); std::normal_distribution<double> g2(0, 1); ascent.ts = 1 + truth.lab_mc_burn_time * g2(r2); landing.ts = 1 + truth.lab_mc_burn_time * g2(r2); }
    ascent.ts *= truth.rw_ascent_time; landing.ts *= truth.rw_landing_time;
    const double air_scale = 288.15 / (273.15 + truth.rw_temp), usual_push = curve.totalImpulse() / curve.burnTime();
    double claw_now = 0;  // share blocked, a moment behind the claws
    bool popped = false, puffed_drop = false, puffed_light = false;
    double exhaust_speed = curve.totalImpulse() / curve.propellantMass();  // thrust / exhaust_speed = kg/s burned

    // The spent ascent motor, once the landing motor has kicked it out
    EjectedCase spent;
    double case_mass = vehicle.ascent.casing.mass;
    spent.drag = 0.5 * 1.225 * 1.0 * 0.029 * truth.motor_length / case_mass;

    // The dropped fins and spent motor tumble, so their air drag, their sideways glide and the coils' shove differ every flight
    std::mt19937 sep_rng((unsigned)seed * 104729u + 11u); std::uniform_real_distribution<double> sep_u(0, 1);
    double sep_drag = 0.5 * 1.225 * truth.lab_sep_cda * (0.6 + 0.9 * sep_u(sep_rng)), sep_a = 2 * PI * sep_u(sep_rng), sep_g = 0.15 * sep_u(sep_rng);
    Vec3 sep_lift{sep_g * std::cos(sep_a), sep_g * std::sin(sep_a), 0}; double sep_shove = truth.lab_push_lo + (truth.lab_push_hi - truth.lab_push_lo) * sep_u(sep_rng); bool sep_armed = false; double sep_t = -1, sep_m = 0;

    // Things that can touch the ground besides the feet: the nozzle (the first point), the aft rim, the cheek lobes
    // and the nose tip, all from the CAD
    std::vector<Vec3> body_points;
    body_points.push_back(vehicle.contacts.nozzle_exit_ascent);
    for (const Vec3& p : vehicle.contacts.aft_rim) body_points.push_back(p);
    for (const Vec3& p : vehicle.contacts.cheek_lobes) body_points.push_back(p);
    body_points.push_back(vehicle.contacts.nose_tip);

    auto setMotors = [&](double t) {
        mech.setMotors(!spent.out, ascent.burned(t), truth.landing_motor != 0, landing.burned(t));
    };  // (the loop calls this every step; burned() is cheap enough but thrust() is cached below)
    setMotors(0);
    mech.refreshProps();

    // Start on the pad, nose pointing at the sky, maybe tipped a little
    double start_cg = mech.props().cg.x;
    RigidBodyState state;
    state.position = {0, 0, start_cg};
    state.attitude = fromAxisAngle({1, 0, 0}, truth.launch_tilt_deg * DEG) * rotationBetween({1, 0, 0}, {0, 0, 1});

    const Vec3 rail_from = state.position, rail_dir = rotate(state.attitude, {1, 0, 0}); const Quat rail_att = state.attitude; bool off_rail = false;

    // The landing motor lighting kicks the spent ascent motor out the bottom. Pushing it away
    // nudges the rocket up a little (momentum has to balance). It never leaves perfectly
    // straight, and the sideways part pushes the bottom of the rocket the other way, twisting it.
    auto kickOutSpentCase = [&](double t) {
        BodyProps before = mech.props();
        spent.out = true;
        setMotors(t);
        mech.refreshProps();
        const BodyProps& after = mech.props();
        double gone = before.mass - after.mass;
        double off_axis = std::sin(truth.eject_kick_deg * DEG);
        Vec3 shove = (Vec3{-1, 0, 0} + kick_direction * off_axis) * (truth.lab_drop <= 0 || (landing.ignition_time >= 0 && t >= landing.ignition_time) ? truth.eject_speed : truth.lab_sep_cda > 0 ? sep_shove : truth.lab_drop_speed);
        if (truth.lab_sep_cda > 0) spent.drag = sep_drag / gone;
        sep_t = t; sep_m = gone;  // body frame
        Vec3 recoil = shove * -gone;

        Vec3 case_at = vehicle.links[vehicle.ascent_motor].origin + vehicle.ascent.loaded.cg;
        spent.position = state.position + rotate(state.attitude, case_at - before.cg);
        spent.velocity = state.velocity + rotate(state.attitude, shove);
        state.velocity += rotate(state.attitude, recoil) / after.mass;
        Vec3 twist = cross(case_at - after.cg, recoil);
        state.angular_velocity += after.inverse_inertia * Vec3{0, twist.y, twist.z};
        body_points[0] = vehicle.contacts.nozzle_exit_landing;
    };

    std::ofstream log;
    if (!log_path.empty()) {
        writeTerrain(ground, log_path.substr(0, log_path.find_last_of("/\\") + 1) + "terrain.csv");
        log.open(log_path);
        log << "time,state,x,y,altitude,vx,vy,vz,tilt_deg,gimbal_y_deg,gimbal_z_deg,thrust,throttle,mass,cg,"
               "qw,qx,qy,qz,roll_rate_deg,wind_x,wind_y,est_altitude,est_vertical_speed,est_vx,est_vy,est_tilt_deg,"
               "case_out,case_x,case_y,case_z,"
               "cmd_tvc_yaw_servo,cmd_tvc_pitch_servo,cmd_blocker_servo,cmd_keeper_servo,"
               "tvc_yaw_servo,tvc_pitch_servo,blocker_r_servo,blocker_l_servo,keeper_servo,"
               "gimbal_target_y_deg,gimbal_target_z_deg,gimbal_lash_y_deg,gimbal_lash_z_deg,"
               "claw_r_deg,claw_l_deg,blocked_share,keeper_ring_deg,"
               "leg1_deg,leg2_deg,leg3_deg,leg4_deg,legs_released,legs_latched,legs_failed,"
               "plunger1_n,plunger2_n,plunger3_n,plunger4_n,foot1_n,foot2_n,foot3_n,foot4_n,"
               "crush1_mm,crush2_mm,crush3_mm,crush4_mm,gimbal_at_stop,landing_full_n,landing_push_n,asked_share,learned_motor,learned_claws\n";
    }
    ServoTargets targets;
    std::mt19937 laser_rng(seed * 7919u + 17); double laser_next = 0, laser_scale = 0.01 * std::normal_distribution<double>(0, 1)(laser_rng);
    Vec3 att_now, att_h; double att_peak = 0;
    double fin_scale = 1, sleeve_drop_time = -1;
    if (truth.lab_fin_cn_mc > 0) { std::mt19937 r3(seed * 104729u); std::normal_distribution<double> g3(0, 1); fin_scale = std::max(0.3, 1 + truth.lab_fin_cn_mc * g3(r3)); }
    FootCrush crush{};
    FootGrip grip{};
    FootLoads loads;
    double landing_full_push = 0, landing_push = 0;  // N, the landing motor with the claws open, and what is left after they block it
    auto writeLog = [&](double t, const BodyProps& mp, const Commands& c) {
        if (!log.is_open()) return;
        Vec3 w = wind.velocity(state.position.z);
        double blocked = (1 - truth.throttle_min) * mech.blockedShare() * truth.blocker_effectiveness *
                         (1 - truth.blocker_erosion * landing.burned(t));
        double thrust_share = 1 - blocked;
        int released = 0, latched = 0, failed = 0;
        for (int i = 0; i < 4; i++) {
            released |= mech.leg[i].released << i;
            latched |= mech.leg[i].latched << i;
            failed |= mech.leg[i].failed << i;
        }
        if (truth.lab_dbg2 > 0 && std::fmod(t, 0.3) < 0.0101) std::fprintf(stderr, "%.2f %s h %.0f wind %.1f %.1f guess %.1f %.1f\n", t, stateName(computer.state), state.position.z, w.x, w.y, computer.wind_guess.x, computer.wind_guess.y);
        log << t << "," << stateName(computer.state) << ","
            << state.position.x << "," << state.position.y << "," << state.position.z - start_cg << ","
            << state.velocity.x << "," << state.velocity.y << "," << state.velocity.z << ","
            << tiltDegrees(state.attitude) << "," << mech.gimbal[1] / DEG << "," << mech.gimbal[0] / DEG << ","
            << ascent.thrust(t) + landing.thrust(t) * thrust_share << "," << thrust_share << ","
            << mp.mass << "," << mp.cg.x << ","
            << state.attitude.w << "," << state.attitude.x << "," << state.attitude.y << "," << state.attitude.z << ","
            << state.angular_velocity.x / DEG << "," << w.x << "," << w.y << ","
            << computer.altitude << "," << computer.velocity.z << "," << computer.velocity.x << ","
            << computer.velocity.y << "," << tiltDegrees(computer.attitude) << ","
            << spent.out + spent.down << "," << spent.position.x << "," << spent.position.y << "," << spent.position.z << ","
            << c.tvc_yaw_servo_deg << "," << c.tvc_pitch_servo_deg << "," << c.blocker_servo_deg << "," << c.keeper_servo_deg << ","
            << mech.servo_tvc[0].angle / DEG << "," << mech.servo_tvc[1].angle / DEG << ","
            << mech.servo_blocker[0].angle / DEG << "," << mech.servo_blocker[1].angle / DEG << ","
            << mech.servo_keeper.angle / DEG << ","
            << mech.gimbal_target[1] / DEG << "," << mech.gimbal_target[0] / DEG << ","
            << (mech.gimbal_link[1] - mech.gimbal_target[1]) / DEG << "," << (mech.gimbal_link[0] - mech.gimbal_target[0]) / DEG << ","
            << mech.claw[0] / DEG << "," << mech.claw[1] / DEG << "," << mech.blockedShare() << "," << mech.ring_angle / DEG << ","
            << mech.leg[0].angle / DEG << "," << mech.leg[1].angle / DEG << "," << mech.leg[2].angle / DEG << ","
            << mech.leg[3].angle / DEG << "," << released << "," << latched << "," << failed << ","
            << mech.leg[0].plunger_load << "," << mech.leg[1].plunger_load << "," << mech.leg[2].plunger_load << ","
            << mech.leg[3].plunger_load << ","
            << length(loads.force[0]) << "," << length(loads.force[1]) << "," << length(loads.force[2]) << ","
            << length(loads.force[3]) << ","
            << crush[0] * 1e3 << "," << crush[1] * 1e3 << "," << crush[2] * 1e3 << "," << crush[3] * 1e3 << ","
            << mech.tvc_at_stop << "," << landing_full_push << "," << landing_push << "," << c.throttle << "," << computer.motor << "," << computer.claws << "\n";
    };

    FlightResult result;
    double dt = truth.physics_dt;
    int steps_per_control = std::max(1, (int)std::round(1.0 / (truth.control_rate * dt)));
    bool on_pad = true;
    bool falling = false;
    bool touching = false;
    double end_time = truth.max_time;
    Commands cmd;       // what the hardware is doing now
    std::deque<std::pair<double, Commands>> on_the_way;  // what the flight computer has asked for, each arriving after control_delay
    Vec3 acceleration;  // from the last physics step, the accelerometer and the leg loads need it
    Vec3 angular_acceleration;
    double tube_k = tubeStiffness(truth, vehicle); g_leg_open = g_leg_side = g_leg_both = g_leg_axial = 0;
    Vec3 sway_last; long sway_n = 0;
    double boost_tilt_sum = 0;
    long boost_steps = 0;
    double lean_sum = 0, sv_last[3] = {0,0,0}, sv_ext[3] = {0,0,0}; long lean_n = 0, sv_n = 0; int sv_dir[3] = {0,0,0};

    for (long step = 0; step * dt < end_time; step++) {
        double t = step * dt;
        if (!spent.out && ((landing.ignition_time >= 0 && t >= landing.ignition_time) || (truth.lab_drop > 0 && sleeve_drop_time >= 0 && t > sleeve_drop_time + 0.08))) { kickOutSpentCase(t); result.sep_at = t; result.sep_v = state.velocity.z; result.sep_gone = sep_m; }
        if (truth.lab_sep_cda > 0) spent.update(dt, ground, wind.velocity(spent.position.z), sep_lift); else spent.update(dt, ground);
        if (spent.out && !spent.down && !result.touched_down && step % 5 == 0) {  // has the rocket fallen onto its own dropped fins?
            Vec3 d = rotateBack(state.attitude, spent.position - state.position); double away = length(d), side = std::hypot(d.y, d.z);
            if (away > 0.6) sep_armed = true;
            if (sep_armed) {
                result.sep_min = std::min(result.sep_min, away);
                int hit = d.x > -0.40 && d.x < 0.45 ? (side < 0.15 ? 2 : side < 0.40 && d.x < 0.05 ? 1 : 0) : 0;
                result.sep_hit = std::max(result.sep_hit, hit);
            } else if (t - sep_t > 1.5) result.sep_hit = 3;  // never got clear
        }
        setMotors(t);
        double ascent_now = ascent.thrust(t), landing_now = landing.thrust(t);  // N, before the flutter
        if (truth.lab_bump > 0 && spent.out && !spent.down && !result.touched_down) {  // the dropped fins can bump the rocket, and the landing motor's blast blows them away
            const BodyProps& b = mech.props();
            Vec3 p = rotateBack(state.attitude, spent.position - state.position) + b.cg;  // where they are, seen from the rocket
            double nozzle = vehicle.contacts.nozzle_exit_landing.x, below = nozzle - p.x, side = std::hypot(p.y, p.z);
            if (landing_now > 1.0) {
                if (result.lit_gap < 0) result.lit_gap = length(p - Vec3{nozzle, 0, 0});
                if (below > 0) {
                    double jet = 0.015 + 0.13 * below, share = std::min(1.0, 0.0025 / (jet * jet)) * std::exp(-std::pow(side / (jet + 0.05), 2));
                    Vec3 f = Vec3{-1, side > 1e-4 ? 0.3 * p.y / side : 0.2, side > 1e-4 ? 0.3 * p.z / side : 0.2} * (landing_now * share);
                    spent.velocity += rotate(state.attitude, f) * (dt / sep_m);
                    if (below < 0.10 && side < 0.07) {  // so close that the blast bounces back sideways onto the tail
                        Vec3 back{0, -0.5 * f.y, -0.5 * f.z};
                        state.velocity += rotate(state.attitude, back) * (dt / b.mass);
                        state.angular_velocity += b.inverse_inertia * cross(Vec3{nozzle, 0, 0} - b.cg, back) * dt;
                    }
                }
            }
            auto touch = [&](Vec3 a, Vec3 c, double radius) {  // against a rod from a to c
                Vec3 ac = c - a; double s = std::clamp(dot(p - a, ac) / dot(ac, ac), 0.0, 1.0); Vec3 at = a + ac * s, off = p - at; double d = length(off);
                if (d > radius + truth.lab_can_r || d < 1e-6) return;
                Vec3 n = off * (1 / d), arm = at + n * radius - b.cg;
                Vec3 v_can = rotateBack(state.attitude, spent.velocity), v_here = rotateBack(state.attitude, state.velocity) + cross(state.angular_velocity, arm);
                double closing = -dot(v_can - v_here, n);
                if (closing <= 0) return;
                Vec3 turn = cross(b.inverse_inertia * cross(arm, n), arm);
                double J = 1.3 * closing / (1 / sep_m + 1 / b.mass + dot(turn, n));
                Vec3 rate = b.inverse_inertia * cross(arm, n * -J);
                spent.velocity += rotate(state.attitude, n * J) * (1 / sep_m);
                state.velocity += rotate(state.attitude, n * -J) / b.mass;
                state.angular_velocity += Vec3{0, rate.y, rate.z};
                if (closing > 0.05) result.bumps++;
                result.bump_v = std::max(result.bump_v, closing); result.bump_turn = std::max(result.bump_turn, std::hypot(rate.y, rate.z) / DEG);
                spent.position += rotate(state.attitude, n * std::min(radius + truth.lab_can_r - d, 0.002));
            };
            touch({0.12 + 0.04, 0, 0}, {0.60, 0, 0}, 0.04);
            for (int i = 0; i < 4; i++) if (mech.leg[i].angle > 25 * DEG) touch(vehicle.legs.leg[i].hinge_origin, mech.footCentre(i), 0.008);
        }
        double landing_burned = landing.burned(t);
        const BodyProps& mp = mech.props();

        // The flight computer runs slower than the physics
        if (step % steps_per_control == 0) {
            wind.update(steps_per_control * dt, state.position.z, rng);
            flutter.update(truth.thrust_roughness, steps_per_control * dt, rng);
            bool burning = ascent_now + landing_now > 1.0;
            double airspeed = length(state.velocity - wind.velocity(state.position.z));
            sensors.push = (ascent_now + landing_now) / usual_push;
            SensorData sd = sensors.read(t, state, acceleration, burning, airspeed, angular_acceleration, mp.cg.x);
            if (truth.lab_laser > 0 && t >= laser_next) {  // small laser distance sensor looking down past the tail, 100 readings a second, 10 ms old
                laser_next = t + 0.01;
                double h = state.position.z - start_cg - ground.height(state.position.x, state.position.y) - 0.01 * state.velocity.z, c = std::cos(tiltDegrees(state.attitude) * DEG);
                std::normal_distribution<double> g(0, 1); std::uniform_real_distribution<double> u(0, 1);
                if (h > 0 && c > 0.8 && h / c < truth.lab_laser && u(laser_rng) > (burning ? truth.lab_laser_drop : 0.03)) { sd.laser_new = true; sd.laser_height = h * (1 + laser_scale) + std::max(truth.lab_laser_err, 0.01 * h) * g(laser_rng); }
            }
            Commands next_cmd = computer.update(sd);
            on_the_way.push_back({t + truth.control_delay, next_cmd});

            if (next_cmd.fire_ascent) ascent.ignition_time = t + truth.ascent_ignition_delay;
            const bool ascent_done = ascent.ignition_time >= 0 && t > ascent.ignition_time + ascent.ts * ascent_curve.burnTime();
            if (real) {  // hot gas pushes on the height sensor for a moment
                if (ascent_done && !popped) { popped = true; sensors.puff += truth.rw_puff_now; }
                if (spent.out && !puffed_drop) { puffed_drop = true; sensors.puff += 0.4 * truth.rw_puff_now; }
                if (landing_now > 1.0 && !puffed_light) { puffed_light = true; sensors.puff -= 0.7 * truth.rw_puff_now; }
                if (truth.rw_fault == 2 && landing.ignition_time < 0 && ascent_done) landing.ignition_time = t;
            }
            if (truth.lab_burnthrough > 0 && landing.ignition_time < 0 && ascent.ignition_time >= 0 && t > ascent.ignition_time + ascent.ts * ascent_curve.burnTime()) landing.ignition_time = t;
            if (next_cmd.fire_landing && landing.ignition_time < 0) {
                landing.ignition_time = truth.rw_fault == 1 ? 1e9 : t + truth.landing_ignition_delay;
                result.landing_fire_time = t;
                result.landing_fire_altitude = state.position.z - start_cg;
                result.landing_fire_speed = -state.velocity.z;
                result.landing_fire_tilt_deg = tiltDegrees(state.attitude);
            }
            writeLog(t, mp, cmd);
        }
        while (!on_the_way.empty() && t >= on_the_way.front().first) {
            cmd = on_the_way.front().second;
            on_the_way.pop_front();
        }
        if (cmd.drop_sleeve && sleeve_drop_time < 0) sleeve_drop_time = t;
        if (cmd.release_legs && result.leg_release_time < 0) result.leg_release_time = t;

        // The five servos take their horn angles; the linkages, claws, keeper ring and legs follow
        targets.tvc_yaw = cmd.tvc_yaw_servo_deg;
        targets.tvc_pitch = cmd.tvc_pitch_servo_deg;
        if (truth.lab_link2 > 0) {
            double gy = cmd.gimbal_y / DEG, gz = cmd.gimbal_z / DEG, r = std::hypot(gy, gz), k = r > 10 ? 10 / r : 1;
            targets.tvc_yaw = k * (2.10 * gy + 1.82 * gz); targets.tvc_pitch = k * (-2.10 * gy + 1.82 * gz);
        }
        targets.blocker_r = targets.blocker_l = cmd.blocker_servo_deg;
        targets.keeper = cmd.keeper_servo_deg;

        Vec3 wind_now = wind.velocity(state.position.z);
        double rho = airDensity(state.position.z) * air_scale;
        MechanismMotion motion;
        motion.g_minus_a = rotateBack(state.attitude, Vec3{0, 0, -GRAVITY} - acceleration);
        motion.omega = state.angular_velocity;
        motion.alpha = angular_acceleration;
        motion.air = rotateBack(state.attitude, state.velocity - wind_now);
        motion.air_density = rho;
        motion.landing_burning = landing_now > 1.0;
        motion.landing_burned = landing_burned;
        for (int i = 0; i < 4; i++) {
            motion.foot_force[i] = loads.force[i];
            motion.foot_arm[i] = loads.point[i];
        }
        if (real) {
            // The igniter pulls hard on the same small battery until the motor lights (or for half a second)
            double pull = result.landing_fire_time >= 0 && t < result.landing_fire_time + 0.5 && landing_now < 1.0 ? truth.rw_igniter_amps : 0;
            mech.volts = std::max(4.0, truth.rw_volts - truth.rw_ohms * (mech.amps() + pull));
            result.volts_low = std::min(result.volts_low, mech.volts);
            mech.claw_load = 0.5 * landing_now * (1 - truth.throttle_min) * claw_now * truth.rw_claw_arm;
        }
        mech.update(t, dt, targets, motion);

        // The blockers: they erode as the motor burns, and an uneven pair twists the rocket and pushes some
        // of the blocked exhaust sideways
        double loss_per_share = (1 - truth.throttle_min) * truth.blocker_effectiveness * (1 - truth.blocker_erosion * landing_burned);
        double ascent_thrust = ascent_now * (1 + flutter.value);
        double landing_full = landing_now * (1 + flutter.value);
        double blk_share = mech.blockedShare();
        if (truth.lab_blk_range > 0) {  // claw angle error: gear play + dead band (hysteresis) and a per-flight zero error, turned into thrust by how touchy the claws are
            static thread_local double held = 0; if (t < dt * 1.5) held = 0;
            double ang = (1 - blk_share) * truth.lab_blk_range, half = 0.5 * truth.lab_blk_play;
            if (ang > held + half) held = ang - half; if (ang < held - half) held = ang + half;
            if (landing_now > 1.0) blk_share = std::clamp(1 - (held + truth.lab_blk_bias) / truth.lab_blk_range, 0.0, 1.0);
        }
        if (real) {
            double shaped = std::pow(std::clamp(blk_share, 0.0, 1.0), truth.rw_claw_shape);  // half shut need not mean half blocked
            claw_now += (shaped - claw_now) * (truth.rw_claw_tau > 0 ? std::min(1.0, dt / truth.rw_claw_tau) : 1.0);
            blk_share = claw_now;
        }
        double landing_thrust = landing_full * (1 - loss_per_share * blk_share);
        landing_full_push = landing_full;
        landing_push = landing_thrust;
        Vec3 blocker_push;
        Vec3 blocker_twist = mech.blockerForceTorque(landing_full * loss_per_share, blocker_push);
        if (real) blocker_push += Vec3{0, truth.rw_claw_y, truth.rw_claw_z} * (landing_full * loss_per_share * blk_share);  // the claws never split the jet perfectly evenly

        StepInputs in;
        in.body = mp;
        in.body.cg += cg_shift;
        in.thrust = ascent_thrust + landing_thrust;
        in.thrust_dir = mech.thrustDirection();
        in.thrust_point = mech.thrustPoint();
        in.nozzle_x = (spent.out ? vehicle.contacts.nozzle_exit_landing : vehicle.contacts.nozzle_exit_ascent).x;
        in.mass_flow = in.thrust / exhaust_speed;
        in.roll_torque = in.thrust > 0 ? truth.roll_torque : 0;
        in.extra_torque = mech.gimbalReactionTorque() + blocker_twist;
        Vec3 fan_push;
        if (truth.lab_att_T > 0) {  // attitude actuator (reaction wheels if lab_att_H is set, small side thrusters if not), 30 ms to respond
            Vec3 ask{0, cmd.att_y, cmd.att_z};
            att_now += (ask - att_now) * std::min(1.0, dt / truth.lab_att_tau);
            Vec3 give = att_now;
            if (truth.lab_att_fade > 0) give = give * (1 / (1 + std::fabs(motion.air.x) / truth.lab_att_fade));  // a side fan loses push when air rushes past its opening
            if (truth.lab_att_H > 0) { if (std::fabs(att_h.y + give.y * dt) > truth.lab_att_H) give.y = 0; if (std::fabs(att_h.z + give.z * dt) > truth.lab_att_H) give.z = 0; }
            att_h += give * dt; in.extra_torque += give;
            if (truth.lab_fan_x > 0) { double arm = truth.lab_fan_x - in.body.cg.x; fan_push = Vec3{0, give.z / arm, -give.y / arm}; }
        }
        in.side_force = blocker_push; in.fan_force = fan_push;
        in.wind = wind_now;
        in.air_scale = air_scale;
        if (real) { in.air_spin = wind.spin(); if (landing_now > 1.0) in.plume = truth.rw_plume; }
        in.fallen = falling;
        in.case_out = spent.out; in.gimbal_pivot = vehicle.tvc.pivot; in.fin_scale = fin_scale;
        in.gimbal_R = rotationMatrix({0, 0, 1}, mech.gimbal[0]) * rotationMatrix({0, 1, 0}, mech.gimbal[1]);
        in.burnt = ascent.ignition_time >= 0 && t > ascent.ignition_time + ascent.ts * ascent_curve.burnTime();
        in.ground_active = falling;  // the legs come out on the way down
        in.ground = &ground;
        in.foot_crush = crush;
        in.foot_grip = grip;
        in.foot_radius = truth.lab_foot_r > 0 ? truth.lab_foot_r : vehicle.legs.foot_radius;
        in.tube_stiffness = tube_k;
        in.body_points = &body_points;
        for (int i = 0; i < 4; i++) {
            in.foot_centre[i] = mech.footCentre(i);
            in.leg_dir[i] = normalize(in.foot_centre[i] - vehicle.legs.leg[i].hinge_origin);
            if (mech.leg[i].released || truth.lab_stowed_drag > 0) {  // drag on the leg tubes and feet once they are out in the air
                Vec3 tq;
                in.leg_force += mech.legAeroForce(i, in.body.cg, motion.air, state.angular_velocity, rho, tq);
                in.leg_torque += tq;
            }
        }

        // On the pad nothing moves until the motor pushes up harder than gravity pulls down
        if (on_pad) {
            if (in.thrust * rotate(state.attitude, in.thrust_dir).z < mp.mass * GRAVITY) continue;
            on_pad = false;
        }

        Vec3 old_velocity = state.velocity;
        Vec3 old_rate = state.angular_velocity;
        state = rk4Step(truth, in, state, dt);
        if (truth.lab_rail > 0 && !off_rail) {  // the launch rail keeps it pointing one way until it has slid off the end
            double along = std::max(0.0, dot(state.position - rail_from, rail_dir));
            if (along >= truth.lab_rail) off_rail = true;
            else { state.position = rail_from + rail_dir * along; state.velocity = rail_dir * std::max(0.0, dot(state.velocity, rail_dir)); state.attitude = rail_att; state.angular_velocity = Vec3{}; }
        }
        acceleration = (state.velocity - old_velocity) / dt;
        angular_acceleration = (state.angular_velocity - old_rate) / dt;
        if (mech.tvc_at_stop) result.gimbal_stop_time += dt;

        if (!result.touched_down) {
            double tl = tiltDegrees(state.attitude); lean_sum += tl; lean_n++;
            if (step % 20 == 0) {  // sway before the landing burn
                Vec3 n = rotate(state.attitude, {1, 0, 0}); double d = sway_n++ ? std::acos(std::clamp(dot(n, sway_last), -1.0, 1.0)) / DEG : 0; sway_last = n;
                if (!falling) { result.sway_up += d; result.lean_up = std::max(result.lean_up, tl); } else if (landing_now <= 1.0 && landing.ignition_time < 0) { result.sway_fall += d; result.lean_fall = std::max(result.lean_fall, tl); }
            }
            result.far = std::max(result.far, std::hypot(state.position.x, state.position.y));
            if (landing_now > 1.0 && t > landing.ignition_time + 0.2 && step % 10 == 0) {
                static thread_local Vec3 last; static thread_local double head = 0, when = -1; Vec3 n = rotate(state.attitude, {1, 0, 0}); double hd = std::atan2(n.y, n.x);
                if (when >= 0 && t - when < 0.1 && t > when) { result.swing += std::acos(std::clamp(dot(n, last), -1.0, 1.0)) / DEG; if (tl > 3) result.spiral += std::fabs(std::remainder(hd - head, 2 * PI)) / DEG; }
                last = n; head = hd; when = t;
            }
            if (landing_now > 1.0) { result.burn_lean = std::max(result.burn_lean, tl); if (t > landing.ignition_time + 1.0) result.late_lean = std::max(result.late_lean, tl); }
            if (step % 20 == 0) {
                double now[3] = {mech.servo_tvc[0].angle / DEG, mech.servo_tvc[1].angle / DEG, mech.servo_blocker[0].angle / DEG};
                int ph = landing_now > 1.0 ? 2 : (ascent_now > 1.0 ? 0 : 1);
                for (int i = 0; i < 3; i++) {
                    if (sv_n > 0) { double d = std::fabs(now[i] - sv_last[i]); if (i < 2) { result.sv_trav[ph] += d; result.sv_peak = std::max(result.sv_peak, d / 0.02); } else if (landing_now > 1.0) result.bl_trav += d; }
                    sv_last[i] = now[i];
                    if (sv_n == 0) { sv_ext[i] = now[i]; }
                    if (sv_dir[i] >= 0 && now[i] > sv_ext[i]) sv_ext[i] = now[i];
                    if (sv_dir[i] <= 0 && now[i] < sv_ext[i]) sv_ext[i] = now[i];
                    if (sv_dir[i] == 0 && std::fabs(now[i]) > 3) { sv_dir[i] = now[i] > 0 ? 1 : -1; sv_ext[i] = now[i]; }
                    if ((sv_dir[i] > 0 && now[i] < sv_ext[i] - 3) || (sv_dir[i] < 0 && now[i] > sv_ext[i] + 3)) { sv_dir[i] = -sv_dir[i]; sv_ext[i] = now[i]; (i < 2 ? result.sv_rev : result.bl_rev)++; }
                }
                sv_n++;
            }
        }
        if (!result.touched_down) { double& w = falling ? result.descent_max_tilt : result.climb_max_tilt; w = std::max(w, tiltDegrees(state.attitude)); }
        // Ascent attitude bookkeeping (log only, nothing here feeds back)
        if (!falling) {
            double tilt_now = tiltDegrees(state.attitude);
            if (computer.state == FlightState::Boost) {
                result.boost_peak_tilt_deg = std::max(result.boost_peak_tilt_deg, tilt_now);
                boost_tilt_sum += tilt_now;
                boost_steps++;
                if (std::hypot(cmd.gimbal_y, cmd.gimbal_z) >= 7.9 * DEG) result.boost_sat_time += dt;
            } else if (computer.state == FlightState::Coast) {
                if (result.burnout_time < 0) {
                    result.burnout_time = t;
                    result.burnout_tilt_deg = tilt_now;
                    result.burnout_rate_dps = std::hypot(state.angular_velocity.y, state.angular_velocity.z) / DEG;
                }
                result.coast_peak_tilt_deg = std::max(result.coast_peak_tilt_deg, tilt_now);
            }
        }

        result.apogee = std::max(result.apogee, state.position.z - start_cg);
        if (state.velocity.z < 0 && result.apogee > 1.0) {
            if (!falling) { result.apogee_tilt_deg = tiltDegrees(state.attitude); result.peak_time = t; }
            falling = true;
        }
        if (!falling) continue;

        footLoads(truth, in, state, loads);  // with the crush from before this step, the same forces the step used
        crushFeet(truth, ground, in, state, crush);
        if (truth.lab_grip > 0) slipFeet(truth, in, state, grip);
        double lowest = lowestPoint(truth, ground, in, state);
        bool was_touching = touching;
        touching = lowest <= 0;

        // A new hit on the ground (the first touchdown, or coming back down after a bounce)
        if (touching && !was_touching) {
            result.hardest_impact = std::max(result.hardest_impact, -state.velocity.z);

            if (!result.touched_down) {
                result.touched_down = true; result.vt_x = state.velocity.x; result.vt_y = state.velocity.y; result.ve_x = computer.velocity.x - state.velocity.x; result.ve_y = computer.velocity.y - state.velocity.y; result.ve_z = computer.velocity.z - state.velocity.z;
                if (spent.out) result.case_gap = std::hypot(state.position.x - spent.position.x, state.position.y - spent.position.y);
                result.touchdown_time = t;
                result.touchdown_vertical_speed = -state.velocity.z;
                result.touchdown_horizontal_speed = std::hypot(state.velocity.x, state.velocity.y);
                result.touchdown_tilt_deg = tiltDegrees(state.attitude);
                result.landing_x = state.position.x;
                result.landing_y = state.position.y;
                result.drift = std::hypot(state.position.x, state.position.y);
                for (int i = 0; i < 4; i++) result.legs_latched_at_touchdown += mech.leg[i].latched;

                // Keep going so we see the bounce, until it settles and the motor is done
                double burnout = landing.ignition_time >= 0 && truth.rw_fault != 1 ? landing.ignition_time + (real ? landing.ts : 1.0) * curve.burnTime() : t;
                result.landing_burn_left = std::max(0.0, burnout - t);
                end_time = std::min(truth.max_time, std::max(t + 3.0, burnout + 1.5));
            }
        }
        if (result.touched_down && !touching) result.hop_height = std::max(result.hop_height, lowest);
    }

    for (int i = 0; i < 4; i++) {
        result.foot_crush_used = std::max(result.foot_crush_used, crush[i]);
        result.plunger_failed = result.plunger_failed || mech.leg[i].failed;
        result.peak_plunger_load = std::max(result.peak_plunger_load, mech.leg[i].peak_plunger_load);
        result.legs_out_time = std::max(result.legs_out_time, mech.leg[i].deploy_time); result.leg_slam = std::max(result.leg_slam, mech.leg[i].slam); result.light_time = landing.ignition_time;
    }
    result.leg_open = g_leg_open; result.leg_side = g_leg_side; result.leg_both = g_leg_both; result.leg_axial = g_leg_axial;
    result.boost_mean_tilt_deg = boost_steps ? boost_tilt_sum / boost_steps : 0;
    result.mean_lean = lean_n ? lean_sum / lean_n : 0;
    result.final_tilt_deg = tiltDegrees(state.attitude);
    result.tipped_over = result.final_tilt_deg > 45;
    return result;
}
