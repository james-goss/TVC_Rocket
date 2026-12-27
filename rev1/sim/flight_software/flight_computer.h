#pragma once
#include <deque>
#include "config.h"
#include "math3d.h"
#include "thrust_curve.h"

// The flight software. The sim feeds it fake sensor data, but the same code is meant to run on
// the real flight computer.

// What the flight computer reads each loop
struct SensorData {
    double air_temp = 15;  // C, the height sensor measures this too
    double time = 0;
    Vec3 gyro;   // rad/s, body frame
    Vec3 accel;  // m/s^2, body frame. Reads about +9.81 on x (the nose axis) sitting on the pad
    double baro_altitude = 0;
    bool gps_new = false;  // a fresh GPS fix arrived this loop
    Vec3 gps_velocity;     // m/s (east, north, up), gps_latency old
    bool laser_new = false;
    double laser_height = 0;  // m above the ground right under us
};

// What the flight computer tells the hardware to do
struct Commands {
    double gimbal_y = 0;  // the gimbal tilt the steering wants, radians (pitch about the body y axis)
    double gimbal_z = 0;  // (yaw about the body z axis)
    double att_y = 0, att_z = 0;  // turning effort asked of the attitude actuator, N m
    double throttle = 1;  // share of the landing motor's thrust wanted, 1 = blockers wide open
    bool fire_ascent = false;
    bool fire_landing = false;
    bool drop_sleeve = false;
    bool release_legs = false;  // let the leg keeper go (stays true once sent)

    // What actually goes to the five KST X08H Plus servos: horn angles in degrees
    double tvc_yaw_servo_deg = 0;
    double tvc_pitch_servo_deg = 0;
    double blocker_servo_deg = -80;  // both blocker claws
    double keeper_servo_deg = 0;
};

enum class FlightState { Pad, Boost, Coast, LandingBurn };

const char* stateName(FlightState state);

class FlightComputer {
public:
    FlightComputer(const Config& cfg, const ThrustCurve& curve);
    Commands update(const SensorData& data);
    void setAscentMotor(const ThrustCurve& c) { ascent_curve = c; }

    // What the flight computer believes. Public so the sim can log it.
    Vec3 wind_guess;  // the wind worked out from the sideways push we feel
    FlightState state = FlightState::Pad;
    Quat attitude;
    double altitude = 0;  // above the pad
    Vec3 velocity;        // m/s (east, north, up)
    Vec3 position;        // m east and north of the pad, from adding up the velocity
    double motor = 1, claws = 1;  // how strong this landing motor is and how well the claws block, both 1 = as designed

private:
    void calibrateOnPad(const SensorData& data, Commands& cmd);
    void estimate(const SensorData& data, double dt);
    void steer(const SensorData& data, Vec3 target, Commands& cmd);
    Vec3 padDirection(const SensorData& data, double return_gain, double max_lean_deg) const;
    bool timeToLight(const SensorData& data) const;
    double landingThrottle(const SensorData& data) const;
    void changeState(FlightState next, double time);
    void massNumbers();
    void servoCommands(Commands& cmd) const;
    void releaseLegs();

    // Learned in the landing burn from the push it feels: how strong this motor is, and how much the claws really block
    double sure_mm = 0, sure_cc = 0, sure_mc = 0, asked_block = 0, learn_t = -1;
    void learnMotor(const SensorData& data);
    double landingFull(double time) const;   // N, what this motor gives now with the claws wide open
    double burnLeft(double time) const;      // s, a strong motor burns out sooner, because the total push is the same
    Config cfg;
    double easeWind() const { double w = std::hypot(cfg.lab_wx, cfg.lab_wy); return cfg.lab_aim_wmax > 0 && w > cfg.lab_aim_wmax ? cfg.lab_aim_wmax / w : 1; }  // on windy days aim no further upwind than this
    ThrustCurve curve, ascent_curve;
    bool sleeve_dropped = false;
    Vec3 fins_at; bool fins_set = false;  // where the dropped fins should land
    double last_time = 0;
    double state_start = 0;

    // Measured on the pad
    Vec3 gyro_sum, accel_sum;
    double baro_sum = 0;
    int samples = 0;
    Vec3 gyro_bias;
    double ground_altitude = 0;

    // Recent velocity estimates, so a late GPS fix can be compared with what we thought back then
    struct Snapshot {
        double time;
        Vec3 velocity;
    };
    std::deque<Snapshot> history;

    // Rough numbers for the motor that's burning, for the steering and paddle math
    double mass = 0;
    double inertia = 0;
    double lever_arm = 0;  // gimbal pivot to CG
    double average_thrust = 0;

    Vec3 rate_filtered;          // gyro rate after the low-pass, for the steering derivative term
    double rate_filter_time = -1; // when steer() last updated it (it restarts after a gap)

    Vec3 lean_sum;                // slow correction for a crooked motor or a steady side wind
    double held_y = 0, held_z = 0, smooth_y = 0, smooth_z = 0, calm_t = -1; int lean_phase = -1;
    void calm(double time, Commands& cmd);
    Vec3 climbGuide(const SensorData& data) const;   // one gentle planned curve: lean a little upwind in the climb...
    Vec3 landGuide(const SensorData& data) const;    // ...and a little the other way in the landing burn, to stop over the pad
    Vec3 leanFor(const SensorData& data, Vec3 side, double max_deg) const;
    double thrust_felt = 0; bool lit_felt = false; Vec3 aim{0, 0, 1}; double aim_t = -1;
    bool wind_set = false; Vec3 side_felt; double wind_time = 0, gy_now = 0, gz_now = 0, held_cmd_y = 0, held_cmd_z = 0;
    void feelWind(const SensorData& data, double dt);
    Vec3 push_felt;  // m/s^2 (east, north, up), everything but gravity, smoothed
    double peak_at = -1;         // when it stopped climbing
    double pushed_at = 0;        // when the first motor was last felt pushing
    double landing_lit_at = -1;  // when we expect the landing motor to light
    Vec3 rate_prev, alpha_f;
    double last_throttle = 1;
    bool touched = false;
    double laser_seen = -9;
    double trim = 0, expected = 1, trim_t = -1, drag_k = 0;  // self-correction: what the claws gave against what was asked
    bool legs_released = false;  // we sent the leg release, so the legs are (about to be) out
};
