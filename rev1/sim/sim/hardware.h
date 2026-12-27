#pragma once
#include <cmath>
#include <deque>
#include <random>
#include "config.h"
#include "flight_computer.h"
#include "math3d.h"
#include "physics.h"
#include "thrust_curve.h"

// Simple models of the real hardware: motors, sensors and wind. (The servos and linkages are in mechanism.cpp.)

// One real motor. Knows when it was lit and how much propellant is left.
struct Motor {
    const ThrustCurve* curve = nullptr;
    double thrust_scale = 1.0;  // real motors are a few percent off the datasheet
    double ignition_time = -1;  // sim time it actually lights, -1 = not lit
    double ts = 1;  // burn time scale

    double thrust(double t) const {
        if (ignition_time < 0 || t < ignition_time) return 0;
        return thrust_scale / ts * curve->thrust((t - ignition_time) / ts);
    }

    // Share of the propellant burned so far, 0 to 1
    double burned(double t) const {
        if (ignition_time < 0 || t <= ignition_time) return 0;
        return curve->impulseUpTo((t - ignition_time) / ts) / curve->totalImpulse();
    }

    double mass(double t) const {
        double burned = 0;
        if (ignition_time >= 0 && t > ignition_time)
            burned = curve->impulseUpTo(t - ignition_time) / curve->totalImpulse();
        return curve->totalMass() - curve->propellantMass() * burned;
    }
};

// The spent ascent motor after the landing motor kicks it out the bottom.
// Just a tube falling with gravity and drag, until it lands on the grass.
struct EjectedCase {
    bool out = false;
    bool down = false;  // lying on the ground
    Vec3 position;      // center of the tube
    Vec3 velocity;
    double drag = 0;    // 0.5 * air density * drag coefficient * area / mass

    void update(double dt, const Ground& ground, Vec3 air = {}, Vec3 lift = {}) {
        if (!out || down) return;
        Vec3 rel = velocity - air; double sp = length(rel);
        velocity += (Vec3{0, 0, -GRAVITY} - rel * (drag * sp) + lift * (drag * sp * sp)) * dt;
        position += velocity * dt;
        double grass = ground.height(position.x, position.y) + 0.015;
        if (position.z < grass) {
            position.z = grass;
            velocity = {};
            down = true;
        }
    }
};

// Black powder motors flutter instead of burning smoothly. This wobbles the thrust a few percent.
struct ThrustNoise {
    double value = 0;

    void update(double strength, double dt, std::mt19937& rng) {
        std::normal_distribution<double> gauss(0.0, 1.0);
        double keep = std::exp(-dt / 0.05);  // changes over about 50 ms
        value = value * keep + strength * std::sqrt(1 - keep * keep) * gauss(rng);
    }
};

// Steady wind that slows down near the ground, plus gusts that wander around smoothly
class Wind {
public:
    explicit Wind(const Config& cfg) : cfg(cfg) {
        double direction = cfg.wind_direction_deg * DEG;
        steady = Vec3{std::cos(direction), std::sin(direction), 0} * cfg.wind_speed;
        gust_size = cfg.gust_strength * cfg.wind_speed;
        across = Vec3{-std::sin(direction), std::cos(direction), 0} * cfg.wind_speed;
        std::normal_distribution<double> g(0.0, 1.0);
        dice.seed((unsigned)(cfg.wind_speed * 1e6) + (unsigned)(cfg.wind_direction_deg * 1e3) + 5u);
        warm = Vec3{g(dice), g(dice), g(dice)};
    }

    void update(double dt, double height, std::mt19937& rng) {
        // Each step the gust keeps most of its old value and gets a small random kick. Gusts change
        // over about a second, and falling through the air we also meet new ones.
        std::normal_distribution<double> gauss(0.0, 1.0);
        double moved = std::fabs(height - last_height);
        last_height = height;
        double keep = std::exp(-dt / 1.0 - moved / 10.0);
        double kick = gust_size * std::sqrt(1 - keep * keep);
        gust.x = gust.x * keep + kick * gauss(rng);
        gust.y = gust.y * keep + kick * gauss(rng);
        gust.z = gust.z * keep + 0.5 * kick * gauss(rng);  // up and down drafts are weaker

        if (cfg.rw_warm > 0) {  // warm air rising off the ground: big, slow swirls, there even on a day with no wind
            std::normal_distribution<double> g(0.0, 1.0);
            double hold = std::exp(-dt / 12.0 - moved / 60.0), push = std::sqrt(1 - hold * hold);
            warm = warm * hold + Vec3{g(dice), g(dice), g(dice)} * push;
        }
        if (cfg.rw_twist > 0) {  // small eddies about the rocket's own size blow harder on one end than the other
            std::normal_distribution<double> g(0.0, 1.0);
            double hold = std::exp(-dt / 0.15 - moved / 0.8), push = std::sqrt(1 - hold * hold);
            twist = twist * hold + Vec3{g(dice), g(dice), g(dice)} * (push * cfg.rw_twist * (0.3 + gust_size + 0.5 * cfg.rw_warm));
        }
    }

    // The ground drags the air back, so the wind is slower low down
    Vec3 velocity(double height) const {
        double scale = std::pow(std::max(height, 0.5) / cfg.wind_height, cfg.wind_shear);
        Vec3 out = steady * scale + gust;
        if (cfg.rw_veer_deg != 0) out += across * (scale * std::sin(cfg.rw_veer_deg * DEG * std::log(std::max(height, 1.0) / 2.0) / std::log(25.0)));  // the wind up high blows from a slightly different side
        if (cfg.rw_warm > 0) {
            double low = std::cbrt(std::clamp(height, 0.5, 100.0) / 50.0);  // it can't rise or sink through the ground
            out += Vec3{0.6 * warm.x, 0.6 * warm.y, 0.45 * low * warm.z} * cfg.rw_warm;
        }
        return out;
    }

    Vec3 spin() const { return twist; }  // rad/s

private:
    const Config& cfg;
    Vec3 steady, gust, across, warm, twist;
    std::mt19937 dice;
    double gust_size = 0;
    double last_height = 0;
};

// Fake IMU, barometer and GPS: the true values plus everything that makes real sensors messy
class Sensors {
public:
    Sensors(const Config& cfg, std::mt19937& rng) : cfg(cfg), rng(rng) {
        gyro_bias = noise(cfg.gyro_bias_deg * DEG);
        gyro_scale = noise(cfg.gyro_scale_error);
        accel_bias = noise(cfg.accel_bias);
        crooked = fromAxisAngle(noise(1.0), cfg.imu_misalignment_deg * DEG);  // IMU mounted slightly off
        dice.seed((unsigned)(cfg.rw_buzz_hz * 1e5) + 3u);
        std::normal_distribution<double> g(0.0, 1.0);
        temp_off = cfg.rw_temp != 15 ? 3 * g(dice) : 0; buzz_way = normalize(Vec3{g(dice), g(dice), g(dice)}); lean_way = Vec3{g(dice), g(dice), g(dice)};
    }

    double push = 0;  // how hard the motor is pushing, against its average
    double puff = 0;  // m, false height from the pressure of a motor lighting, bursting or the fins leaving

    SensorData read(double time, const RigidBodyState& s, Vec3 acceleration, bool burning, double airspeed, Vec3 alpha = {}, double cg_x = 0) {
        SensorData d;
        d.time = time;
        double dt = last_time < 0 ? 0 : time - last_time;
        last_time = time;

        // Gyro: seen through the crooked mount, a bit off scale, biased, noisy, and shaken by the motor
        Vec3 rate = rotateBack(crooked, s.angular_velocity);
        rate = {rate.x * (1 + gyro_scale.x), rate.y * (1 + gyro_scale.y), rate.z * (1 + gyro_scale.z)};
        d.gyro = rate + gyro_bias + noise(cfg.gyro_noise_deg * DEG);
        if (burning) d.gyro += noise(cfg.vibration_gyro_deg * DEG);
        double shake = cfg.rw_shake_now * std::min(push, 2.0), buzz = 0;
        if (shake > 0) {  // the motor shakes the board: hiss, a steady buzz, and a small false reading that lasts as long as the shaking
            std::normal_distribution<double> g(0.0, 1.0);
            double x = PI * cfg.rw_buzz_hz * 0.01;  // the readings are averaged over each 10 ms step, which takes out most of a fast buzz
            buzz = 6 * shake * std::fabs(std::sin(x) / x) * std::sin(2 * PI * cfg.rw_buzz_hz * time);
            d.gyro += (Vec3{g(dice), g(dice), g(dice)} + buzz_way * (buzz / shake) + lean_way * 0.5) * (0.4 * DEG * shake);
        }

        // Accelerometer: feels every force except gravity, so sitting still it reads 1 g up
        Vec3 felt = acceleration + Vec3{0, 0, GRAVITY};
        Vec3 fb = rotateBack(s.attitude, felt);
        if (cfg.lab_imu_x >= 0) { Vec3 r{cfg.lab_imu_x - cg_x, 0, 0}; fb += cross(alpha, r) + cross(s.angular_velocity, cross(s.angular_velocity, r)); }
        d.accel = rotateBack(crooked, fb) + accel_bias + noise(cfg.accel_noise);
        if (burning) d.accel += noise(cfg.vibration_accel);
        if (shake > 0) { std::normal_distribution<double> g(0.0, 1.0); d.accel += Vec3{g(dice), g(dice), g(dice)} * shake + buzz_way * buzz + lean_way * (0.08 * shake); }

        // Barometer: airflow over the rocket lowers the pressure it sees, so it reads high when
        // moving fast, and its filtering makes it lag behind
        double reading = s.position.z + cfg.baro_airspeed_error * airspeed * airspeed / (2 * GRAVITY);
        if (cfg.rw_temp != 15) reading -= s.position.z * (1 - 288.15 / (273.15 + cfg.rw_temp));  // warm air is thinner, so it reads low
        puff *= std::exp(-dt / 0.12);
        reading += puff;
        if (dt == 0) baro = reading;
        else baro += (reading - baro) * dt / (cfg.baro_lag + dt);
        d.baro_altitude = baro + cfg.baro_noise * gauss(rng);
        d.air_temp = cfg.rw_temp + temp_off;

        readGps(time, s, acceleration, d);
        return d;
    }

private:
    // GPS velocity: a fix every 1/gps_rate seconds, saying how fast we were going about
    // gps_latency ago. Fixes go missing now and then (radio noise, the antenna facing the wrong
    // way), it's noisier when shaken hard or close to the ground, and once in a while it's just wrong.
    void readGps(double time, const RigidBodyState& s, Vec3 acceleration, SensorData& d) {
        history.push_back({time, s.velocity});
        while (history.front().time < time - 1.0) history.pop_front();
        if (time < next_fix) return;
        next_fix = time + 1.0 / cfg.gps_rate;

        if (time >= outage_until && chance(rng) < cfg.gps_outage_rate / cfg.gps_rate)
            outage_until = time + 1 + 2 * chance(rng);  // lost lock for 1-3 s
        if (time < outage_until || chance(rng) < cfg.gps_dropout) return;
        if (cfg.lab_gps_tilt_loss > 0) {  // antenna looks along the nose: lock goes when it points away from the sky, and takes a moment to come back
            if (rotate(s.attitude, {1, 0, 0}).z < std::cos(cfg.lab_gps_tilt_loss * DEG)) { blind_until = time + 0.5; return; }
            if (time < blind_until) return;
        }

        double age = cfg.gps_latency + cfg.gps_latency_jitter * (2 * chance(rng) - 1);
        Vec3 then = history.front().velocity;
        for (const Past& p : history)
            if (p.time <= time - age) then = p.velocity;

        double shaken = 1 + length(acceleration) / GRAVITY;
        double near_ground = s.position.z < cfg.gps_multipath_height ? 2 : 1;
        d.gps_new = true;
        d.gps_velocity = then + noise(cfg.gps_velocity_noise * shaken * near_ground);
        if (chance(rng) < cfg.gps_glitch) d.gps_velocity += noise(1.5);
    }

    Vec3 noise(double size) { return Vec3{gauss(rng), gauss(rng), gauss(rng)} * size; }

    const Config& cfg;
    std::mt19937& rng;
    std::normal_distribution<double> gauss{0.0, 1.0};
    std::uniform_real_distribution<double> chance{0.0, 1.0};

    Vec3 gyro_bias, gyro_scale, accel_bias, buzz_way, lean_way;
    std::mt19937 dice;
    Quat crooked;
    double baro = 0, temp_off = 0;  // the sensor reads the bay's temperature, a few degrees off the air outside
    double last_time = -1;

    struct Past {
        double time;
        Vec3 velocity;
    };
    std::deque<Past> history;
    double next_fix = 0;
    double outage_until = 0, blind_until = 0;
};
