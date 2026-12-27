#include "physics.h"
#include <cmath>

// How fast each part of the state is changing
struct Derivative {
    Vec3 velocity;
    Vec3 acceleration;
    Quat attitude_rate;
    Vec3 angular_acceleration;
};

double airDensity(double altitude) {
    // Simple exponential atmosphere, fine for a few hundred meters
    return 1.225 * std::exp(-altitude / 8500.0);
}

Ground::Ground(const Config& cfg, std::mt19937& rng) : cfg(cfg) {
    double uphill = cfg.ground_slope_direction_deg * DEG;
    double rise = std::tan(cfg.ground_slope_deg * DEG);
    slope_x = rise * std::cos(uphill);
    slope_y = rise * std::sin(uphill);

    std::uniform_real_distribution<double> uniform(0.0, 1.0);
    auto makeWaves = [&](double spacing, double size) {
        std::vector<Wave> list;
        int count = 6;
        for (int i = 0; i < count; i++) {
            double direction = 2 * PI * uniform(rng);
            double k = 2 * PI / (spacing * (0.5 + uniform(rng)));
            list.push_back({k * std::cos(direction), k * std::sin(direction), 2 * PI * uniform(rng),
                            size / std::sqrt(count / 2.0)});
        }
        return list;
    };
    bumps = makeWaves(cfg.ground_bump_size, cfg.ground_bumps);
    soft = makeWaves(3.0, cfg.ground_softness);
    bump_at_launch = waves(bumps, 0, 0);
}

double Ground::waves(const std::vector<Wave>& list, double x, double y) const {
    double sum = 0;
    for (const Wave& w : list) sum += w.size * std::sin(w.kx * x + w.ky * y + w.phase);
    return sum;
}

double Ground::height(double x, double y) const {
    return slope_x * x + slope_y * y + waves(bumps, x, y) - bump_at_launch;
}

Vec3 Ground::normal(double x, double y) const {
    double rise_x = slope_x, rise_y = slope_y;
    for (const Wave& w : bumps) {
        double c = w.size * std::cos(w.kx * x + w.ky * y + w.phase);
        rise_x += c * w.kx;
        rise_y += c * w.ky;
    }
    return normalize(Vec3{-rise_x, -rise_y, 1});
}

double Ground::stiffness(double x, double y) const {
    return cfg.ground_stiffness * std::max(0.3, 1 + waves(soft, x, y));
}

// ---------------------------------------------------------------------------------------------------------------
// The feet. Each is an EPS ball on the end of a carbon tube. Pressing it into the ground has two parts:
//   - springy: the grass, in series with the tube bending sideways under the part of the force that is across it
//   - permanent: the ball crushes. Pushing the ball in by s flattens a patch of area pi (2 R s - s^2), and the foam
//     holds up a crush stress sigma over that patch, so the crush force is sigma pi (2 R s - s^2).
// A hard hit: the force climbs the crush curve. Letting go: it springs back along the stiff part only, and a
// second hit does nothing new until it pushes past the deepest crush so far.
// Past half way (s = R) the patch can't get any wider than the ball, so the crush force levels off at
// sigma pi R^2 until the ball is squashed flat (s = 2 R), and after that the foot is rigid.
// ---------------------------------------------------------------------------------------------------------------
struct FootContact {
    double force = 0;     // N along the ground normal, before damping
    double stiffness = 0; // N/m of the springy part
    double compression = 0;
    Vec3 out;             // ground normal, world
    Vec3 centre, point;   // world
    Vec3 arm;             // from the CG to the contact point, body frame
    bool touching = false;
    bool crushing = false;  // the foam is giving way right now (no extra damping then, the crush already soaks up the energy)
};

// What the foam holds up when it has been crushed s deep
static double crushForce(double s, double R, double sigma) {
    s = std::min(s, R);
    return sigma * PI * (2 * R * s - s * s);
}

// Crush depth that goes with a given total compression p (the plastic branch), for crush stress sigma.
// p = s + F(s) / k_e: the foam crushes s and the grass and tube give the rest.
static double plasticCrush(double p, double R, double sigma, double k_e) {
    double c = sigma * PI / k_e;
    double b = 1 + 2 * R * c;
    double disc = std::max(0.0, b * b - 4 * c * p);
    double s = (b - std::sqrt(disc)) / (2 * c);
    if (s <= R) return s;
    double plateau = crushForce(R, R, sigma);
    return std::min(2 * R, std::max(R, p - plateau / k_e));
}

// The foot's force for a total compression p, with s_old crushed so far (the deepest crush before this)
static double footForce(double p, double s_old, double R, double sigma, double k_e, double& s_now) {
    double springy = k_e * std::max(0.0, p - s_old);
    s_now = s_old;
    if (springy <= crushForce(s_old, R, sigma) && s_old < 2 * R) return springy;
    s_now = std::max(s_old, plasticCrush(p, R, sigma, k_e));
    double crush = crushForce(s_now, R, sigma);
    if (s_now >= 2 * R) return std::max(crush, k_e * (p - 2 * R));  // squashed flat: rigid
    return crush;
}

static FootContact footContact(const Config& cfg, const StepInputs& in, const RigidBodyState& s, int i) {
    FootContact f;
    const Ground& ground = *in.ground;
    double R = in.foot_radius;
    Vec3 arm = in.foot_centre[i] - in.body.cg;
    f.centre = s.position + rotate(s.attitude, arm);
    double clear = f.centre.z - ground.height(f.centre.x, f.centre.y);
    if (clear > 1.5 * R) return f;  // well off the ground (the ground never tilts that far)
    f.out = ground.normal(f.centre.x, f.centre.y);
    double above = clear * f.out.z;
    f.compression = R - above;
    if (f.compression <= 0) return f;
    f.touching = true;

    Vec3 out_body = rotateBack(s.attitude, f.out);
    f.arm = arm - out_body * R;
    f.point = f.centre - f.out * R;

    // How springy: the grass, with the tube bending under the part of the push that is across it
    double across = 1 - std::pow(dot(in.leg_dir[i], out_body), 2);
    f.stiffness = 1 / (1 / ground.stiffness(f.centre.x, f.centre.y) + across / in.tube_stiffness);

    double s_now;
    f.force = footForce(f.compression, in.foot_crush[i], R, cfg.foot_crush_stress, f.stiffness, s_now);
    f.crushing = s_now > in.foot_crush[i];
    return f;
}

// Anything but the feet touching the ground is a stiff, lossy spring. Only worth checking when we're low.
static bool nearGround(const StepInputs& in, const RigidBodyState& s) {
    return s.position.z - in.ground->height(s.position.x, s.position.y) < 1.0;
}

// How high the lowest part of the rocket is above the ground under it
double lowestPoint(const Config& cfg, const Ground& ground, const StepInputs& in, const RigidBodyState& s) {
    (void)cfg;
    if (s.position.z - ground.height(s.position.x, s.position.y) > 2.0) return s.position.z - ground.height(s.position.x, s.position.y) - 0.65;
    // (nothing reaches the ground from up here, and the CG is at most 0.65 m from the lowest point)
    double lowest = 1e9;
    for (int i = 0; i < 4; i++) {
        Vec3 c = s.position + rotate(s.attitude, in.foot_centre[i] - in.body.cg);
        lowest = std::min(lowest, (c.z - ground.height(c.x, c.y)) * ground.normal(c.x, c.y).z - in.foot_radius);
    }
    if (in.body_points)
        for (const Vec3& p : *in.body_points) {
            Vec3 w = s.position + rotate(s.attitude, p - in.body.cg);
            lowest = std::min(lowest, w.z - ground.height(w.x, w.y));
        }
    return lowest;
}

// Hardest push on any foot in this flight, with friction, N: the way the leg opens, sideways, and both at once
// (open + 1.27 x side, because the leg is that much weaker sideways). g_leg_axial is the opening part of that worst mix
double g_leg_open = 0, g_leg_side = 0, g_leg_both = 0, g_leg_axial = 0;
void crushFeet(const Config& cfg, const Ground& ground, const StepInputs& in, const RigidBodyState& s, FootCrush& crush) {
    (void)ground;
    StepInputs now = in;
    now.foot_crush = crush;
    FootLoads full; bool any = false;
    for (int i = 0; i < 4; i++) {
        FootContact f = footContact(cfg, now, s, i);
        if (!f.touching) continue;
        if (!any) { footLoads(cfg, now, s, full); any = true; }
        {
            Vec3 d = in.leg_dir[i], n = cross(d, Vec3{1, 0, 0});
            if (length(n) > 0.05) {
                n = normalize(n); Vec3 e = cross(d, n); if (e.x < 0) e = e * -1.0;
                double open = dot(full.force[i], e), side = std::fabs(dot(full.force[i], n));
                g_leg_open = std::max(g_leg_open, open); g_leg_side = std::max(g_leg_side, side);
                { double b = std::max(open, 0.0) + 1.27 * side; if (b > g_leg_both) { g_leg_both = b; g_leg_axial = std::max(open, 0.0); } } 
            }
        }
        double s_now;
        footForce(f.compression, crush[i], in.foot_radius, cfg.foot_crush_stress, f.stiffness, s_now);
        crush[i] = s_now;
    }
}

// A springy leg rings a little before it settles: a fifth of what would stop it dead, N per m/s
static double gripDamping(const StepInputs& in) { return 0.4 * std::sqrt(in.tube_stiffness * in.body.mass / 4); }

// Pushes from the ground on everything that touches it. Each point gets pushed back out along the ground's
// surface normal (which tilts on slopes and bumps), with a damper for the bounciness asked for. Friction fights
// sliding. That gives landings, skids and tipping over. When foot_out is given, the foot forces are saved there.
static void groundForces(const Config& cfg, const StepInputs& in, const RigidBodyState& s, Vec3& force_world,
                         Vec3& torque_body, FootLoads* foot_out, FootGrip* new_grip = nullptr) {
    const BodyProps& b = in.body;
    const Ground& ground = *in.ground;

    // How easily a point on the rocket moves when pushed in a (world) direction, counting the
    // rocket turning about its CG. Used to keep the ground forces from overshooting in one time step.
    auto give = [&](const Vec3& arm, Vec3 direction) {
        Vec3 turn = cross(arm, rotateBack(s.attitude, direction));
        return 1 / b.mass + dot(turn, b.inverse_inertia * turn);
    };

    // One contact: push is the springy force along the normal, before damping
    auto apply = [&](const Vec3& arm, const Vec3& out, double push_in, double stiffness, double depth, int foot, bool crushing) {
        Vec3 v = s.velocity + rotate(s.attitude, cross(s.angular_velocity, arm));
        double sinking = dot(v, out);  // negative while going in

        // Pick the damping that gives the bounciness asked for, even if a single point takes the
        // whole rocket. With several points touching it's deader still, which suits grass.
        double loss = -std::log(std::clamp(cfg.bounciness, 0.001, 0.999));
        double damping_ratio = loss / std::sqrt(PI * PI + loss * loss);
        double damping = 2 * damping_ratio * std::sqrt(stiffness * b.mass);

        // The damper stops this point sinking in, but can't fling it back out, so it's capped at the
        // force that would just stop the point within one time step (keeps hard crashes stable)
        double most = 0.2 * std::fabs(sinking) / (give(arm, out) * cfg.physics_dt);
        double damper = crushing ? 0.0 : std::clamp(damping * sinking, -most, most);
        double push = std::max(push_in - damper, 0.0);
        if (cfg.lab_contact > 0) {
            // Hunt-Crossley: damping grows with the squeeze, so no force jump at first touch. No step size in here.
            double hc = crushing ? 0.0 : 1.5 * (1 - cfg.bounciness) / 1.0;  // s/m, about 1 m/s impacts
            push = std::max(push_in * (1 - hc * sinking), 0.0);
        }
        (void)depth;

        // Friction fights sliding. It can stop a sliding foot but never push it backwards, so it's
        // capped at the force that would just stop this point within one time step.
        Vec3 f = out * push;
        Vec3 sliding = v - out * sinking;
        double slide = length(sliding);
        if (cfg.lab_grip > 0 && foot >= 0) {
            // Grip, then slip: the leg bends sideways like a spring until the push passes what friction can hold
            Vec3 stretch;
            if (in.foot_grip.held[foot]) { stretch = s.position + rotate(s.attitude, arm) - in.foot_grip.anchor[foot]; stretch = stretch - out * dot(stretch, out); }
            Vec3 pull = stretch * in.tube_stiffness + sliding * gripDamping(in);
            double size = length(pull), most_grip = cfg.ground_friction * push;
            if (size > 1e-9) f = f - pull * (std::min(size, most_grip) / size);
            if (new_grip) {
                Vec3 at = s.position + rotate(s.attitude, arm);
                double bend = length(stretch) * in.tube_stiffness;
                if (bend > most_grip) stretch = stretch * (most_grip / bend);
                new_grip->anchor[foot] = at - stretch; new_grip->held[foot] = true;
            }
        } else if (slide > 1e-6) {
            Vec3 direction = sliding / slide;
            double stopping_force = 0.2 * slide / (give(arm, direction) * cfg.physics_dt);
            double friction = cfg.lab_contact > 0 ? cfg.ground_friction * push * std::tanh(slide / 0.05) : std::min(cfg.ground_friction * push, stopping_force);
            f = f - direction * friction;
        }
        force_world += f;
        torque_body += cross(arm, rotateBack(s.attitude, f));
        if (foot_out && foot >= 0) foot_out->force[foot] += rotateBack(s.attitude, f);
    };

    for (int i = 0; i < 4; i++) {
        FootContact f = footContact(cfg, in, s, i);
        if (!f.touching) continue;
        if (foot_out) {
            foot_out->point[i] = in.foot_centre[i];
            foot_out->compression[i] = f.compression;
        }
        apply(f.arm, f.out, f.force, f.stiffness, f.compression, i, f.crushing);
        if (foot_out) foot_out->point[i] = f.arm + b.cg;
    }

    if (!in.body_points || !nearGround(in, s)) return;
    for (const Vec3& p : *in.body_points) {
        Vec3 arm = p - b.cg;
        Vec3 point = s.position + rotate(s.attitude, arm);
        double below = ground.height(point.x, point.y) - point.z;
        if (below <= 0) continue;
        Vec3 out = ground.normal(point.x, point.y);
        double k = ground.stiffness(point.x, point.y);
        apply(arm, out, k * below * out.z, k, below * out.z, -1, false);
    }
}

void slipFeet(const Config& cfg, const StepInputs& in, const RigidBodyState& s, FootGrip& grip) {
    FootGrip now; Vec3 force, torque; StepInputs feet_only = in; feet_only.body_points = nullptr; feet_only.foot_grip = grip;
    if (in.ground_active) groundForces(cfg, feet_only, s, force, torque, nullptr, &now);
    grip = now;
}

void footLoads(const Config& cfg, const StepInputs& in, const RigidBodyState& s, FootLoads& out) {
    out = FootLoads{};
    Vec3 force, torque;
    // Only the feet matter here
    StepInputs feet_only = in;
    feet_only.body_points = nullptr;
    if (in.ground_active) groundForces(cfg, feet_only, s, force, torque, &out);
}

static Derivative derivative(const Config& cfg, const StepInputs& in, const RigidBodyState& s) {
    const BodyProps& b = in.body;
    Vec3 force;   // body frame
    Vec3 torque;  // body frame, about the CG

    // Thrust pushes along the gimbal direction, through the gimbal pivot
    Vec3 push = in.thrust_dir * in.thrust + in.side_force;
    force += push;
    torque += cross(in.thrust_point - b.cg, push);
    torque.x += in.roll_torque;
    torque += in.extra_torque;
    force += in.fan_force;

    // Jet damping: exhaust leaving the nozzle carries some of the rocket's wobble away with it
    double nozzle_arm = b.cg.x - in.nozzle_x;
    torque.y -= in.mass_flow * nozzle_arm * nozzle_arm * s.angular_velocity.y;
    torque.z -= in.mass_flow * nozzle_arm * nozzle_arm * s.angular_velocity.z;

    // Aerodynamics. First, how is the rocket moving through the air, seen from the rocket?
    Vec3 air_velocity = rotateBack(s.attitude, s.velocity - in.wind);
    bool tail_first = air_velocity.x < 0;
    double cd = tail_first ? cfg.cd_tail_first * in.plume : cfg.cd_nose_first;
    if (cfg.aero_model >= 0.5) {
        // Strip model. Axial drag as before; the sideways force comes from adding up strips along the body:
        //  - slender-body (Munk) force on the nose, rho * u * v_n * dS, which is what makes a nose lift going forward
        //    and (kept at aero_tail_potential) pushes the wrong way going tail-first
        //  - Allen-Perkins crossflow drag, eta * cd_crossflow * width * |v_n| * v_n, on every strip
        // Every strip sees its own sideways speed (the rocket's turning is included), so damping comes out by itself.
        double rho_air = in.air_scale * airDensity(s.position.z);
        double area0 = PI * cfg.body_diameter * cfg.body_diameter / 4;
        Vec3 w = s.angular_velocity - in.air_spin;
        Vec3 drag = {-0.5 * rho_air * area0 * cd * std::fabs(air_velocity.x) * air_velocity.x, 0, 0};
        force += drag;
        int n = (int)cfg.aero_strips;
        double dx = cfg.body_length / n;
        double Rb = cfg.body_diameter / 2, Ln = cfg.body_length - cfg.aero_nose_base;
        double rho_og = (Rb * Rb + Ln * Ln) / (2 * Rb);
        auto radius = [&](double x) {
            if (x > cfg.aero_nose_base) {
                double xt = cfg.body_length - x;
                return std::max(0.0, std::sqrt(std::max(rho_og * rho_og - (Ln - xt) * (Ln - xt), 0.0)) + Rb - rho_og);
            }
            if (x < cfg.aero_body_start && cfg.lab_lowfix > 0 && in.case_out) return x < 0.089 ? 0.0 : 0.016;  // first motor gone: only the claws are left down there
            return x < cfg.aero_body_start ? cfg.aero_low_radius : Rb;
        };
        double kvis = 0.5 * rho_air * cfg.aero_eta * cfg.cd_crossflow;
        Vec3 F_side, M_side;
        for (int i = 0; i < n; i++) {
            double x = (i + 0.5) * dx;
            double r0 = radius(x - dx / 2), r1 = radius(x + dx / 2), r = radius(x);
            double px = x - b.cg.x;
            double vny = air_velocity.y + w.z * px, vnz = air_velocity.z - w.y * px;
            double vnm = std::hypot(vny, vnz);
            double fy = -kvis * 2 * r * dx * vnm * vny, fz = -kvis * 2 * r * dx * vnm * vnz;
            if (x > cfg.aero_nose_base) {
                double dS = PI * (r1 * r1 - r0 * r0);  // negative toward the tip
                double kp = tail_first ? cfg.aero_tail_potential : 1.0;
                fy += rho_air * air_velocity.x * vny * dS * kp;
                fz += rho_air * air_velocity.x * vnz * dS * kp;
            }
            F_side += Vec3{0, fy, fz};
            M_side += Vec3{0, -fz * px, fy * px};   // (px,0,0) x (0,fy,fz)
        }
        // Optional fin / flare sets (A aft, B forward). A fin set gives a lift-type sideways force 0.5 rho A_n |u| v_n
        // (A_n = CN_alpha * S_ref, stalls at about 14 deg) plus a crossflow term on its planform; it opposes the sideways
        // speed whichever way the air flows, so an aft set steadies nose-first flight and upsets tail-first flight.
        const double fin_set[2][3] = {{cfg.aero_finA_area, cfg.aero_finA_x, cfg.aero_finA_cross},
                                      {cfg.aero_finB_area, cfg.aero_finB_x, cfg.aero_finB_cross}};
        for (int k = 0; k < 2; k++) {
            if (fin_set[k][0] <= 0 && fin_set[k][2] <= 0) continue;
            double px = fin_set[k][1] - b.cg.x;
            double vny = air_velocity.y + w.z * px, vnz = air_velocity.z - w.y * px;
            double vnm = std::hypot(vny, vnz);
            double ueff = std::min(std::fabs(air_velocity.x), 4.0 * vnm);
            double kf = 0.5 * rho_air * fin_set[k][0] * ueff;
            double kc = 0.5 * rho_air * 1.2 * fin_set[k][2] * vnm;
            double fy = -(kf + kc) * vny, fz = -(kf + kc) * vnz;
            F_side += Vec3{0, fy, fz};
            M_side += Vec3{0, -fz * px, fy * px};
        }
        if (cfg.lab_gf_A > 0 && in.fallen) {  // fold-out grid fins near the nose, open only on the way down
            double px = cfg.lab_gf_x - b.cg.x, vny = air_velocity.y + w.z * px, vnz = air_velocity.z - w.y * px, vnm = std::hypot(vny, vnz);
            double k = 0.5 * rho_air * cfg.lab_gf_A * std::min(std::fabs(air_velocity.x), 2.5 * vnm);  // stalls past about 22 deg
            double fy = -k * vny, fz = -k * vnz;
            F_side += Vec3{-0.5 * rho_air * cfg.lab_gf_cds * std::fabs(air_velocity.x) * air_velocity.x, fy, fz}; M_side += Vec3{0, -fz * px, fy * px};
        }
        force += F_side;
        torque += M_side;
    } else {
    double cp = tail_first ? cfg.cp_tail_first : cfg.cp_nose_first;
    Vec3 cp_arm = Vec3{cp, 0, 0} - b.cg;

    // Spinning also swings the CP through the air. This is what damps out wobbles.
    Vec3 v = air_velocity + cross(s.angular_velocity, cp_arm);
    double speed = length(v);
    double area = PI * cfg.body_diameter * cfg.body_diameter / 4;
    double k = 0.5 * in.air_scale * airDensity(s.position.z) * area;

    Vec3 aero;
    aero.x = -k * cd * std::fabs(v.x) * v.x;   // drag along the body
    aero.y = -k * cfg.cn_alpha * speed * v.y;  // normal force from flying at an angle
    aero.z = -k * cfg.cn_alpha * speed * v.z;
    force += aero;
    torque += cross(cp_arm, aero);

    // Crossflow drag: when the rocket goes sideways through the air, the whole side of the tube
    // acts like a flat plate. Tiny at small angles, but it's what calms down a tumbling rocket.
    Vec3 middle_arm = Vec3{cfg.body_length / 2, 0, 0} - b.cg;
    Vec3 side = air_velocity + cross(s.angular_velocity, middle_arm);
    double side_speed = std::hypot(side.y, side.z);
    double side_k = 0.5 * in.air_scale * airDensity(s.position.z) * cfg.cd_crossflow * cfg.body_length * cfg.body_diameter;
    Vec3 crossflow = {0, -side_k * side_speed * side.y, -side_k * side_speed * side.z};
    force += crossflow;
    torque += cross(middle_arm, crossflow);
    }

    // lab: flat panels (fins, petals). tilt = angle from the rocket axis; normal is tangential for tilt < 0 (a fin), else radial-axial
    {
        double sets[2][7] = {{cfg.lab_P1_n, cfg.lab_P1_area, cfg.lab_P1_x, cfg.lab_P1_r, cfg.lab_P1_tilt, cfg.lab_P1_cn, cfg.lab_P1_when},
                             {cfg.lab_P2_n, cfg.lab_P2_area, cfg.lab_P2_x, cfg.lab_P2_r, cfg.lab_P2_tilt, cfg.lab_P2_cn, cfg.lab_P2_when}};
        double rho = in.air_scale * airDensity(s.position.z);
        for (auto& q : sets) {
            int n = (int)q[0];
            if (n <= 0 || (q[6] == 1 && !in.fallen) || (q[6] == 2 && !in.burnt) || (q[6] == 3 && in.case_out)) continue;
            const bool airy = q[6] == 5;  // petals on a light spring, held at whatever angle the air allows (never past the stop)
            const double PL = q[1] / 0.062;
            for (int i = 0; i < n; i++) {
                if (&q == &sets[1] && i < (int)cfg.lab_P2_missing) continue;  // a petal that never opened
                double az = PI / 4 + 2 * PI * i / n;
                Vec3 er{0, std::cos(az), std::sin(az)}, et{0, -std::sin(az), std::cos(az)};
                double tilt = q[4], px = q[2], pr = q[3];
                if (airy) {
                    auto moment = [&](double deg) {  // opening torque on this petal at this angle
                        double st = std::sin(deg * DEG), ct = std::cos(deg * DEG);
                        Vec3 a = Vec3{cfg.lab_P2_hinge - PL / 2 * ct, 0, 0} + er * (0.04 + PL / 2 * st) - b.cg, u = air_velocity + cross(s.angular_velocity, a);
                        return cfg.lab_P2_spring - 0.6 * rho * q[1] * PL / 2 * length(u) * dot(u, Vec3{st, 0, 0} + er * ct);
                    };
                    double lo = 0, hi = q[4];
                    if (moment(hi) > 0) lo = hi;
                    else if (moment(0) <= 0) continue;  // blown shut: part of the skin
                    else for (int k = 0; k < 9; k++) { double m = (lo + hi) / 2; if (moment(m) > 0) lo = m; else hi = m; }
                    tilt = lo; px = cfg.lab_P2_hinge - PL / 2 * std::cos(tilt * DEG); pr = 0.04 + PL / 2 * std::sin(tilt * DEG);
                }
                Vec3 nrm = q[4] < 0 ? et : Vec3{std::sin(tilt * DEG), 0, 0} + er * std::cos(tilt * DEG);
                Vec3 at = Vec3{px, 0, 0} + er * pr;
                if (q[6] == 3) { nrm = in.gimbal_R * nrm; at = in.gimbal_pivot + in.gimbal_R * (at - in.gimbal_pivot); }
                Vec3 arm = at - b.cg;
                Vec3 v = air_velocity + cross(s.angular_velocity, arm);
                double sp = length(v), c = sp > 1e-6 ? dot(v, nrm) / sp : 0;
                double cn = q[4] < 0 ? std::clamp(q[5] * in.fin_scale * c, -1.0, 1.0) : 1.2 * c;
                Vec3 f = nrm * (-0.5 * rho * q[1] * cn * sp * sp);
                force += f; torque += cross(arm, f);
            }
        }
        if (cfg.lab_aero_face > 0 && tail_first) {  // slender-body normal force on the blunt end that leads, tail-first
            double px = cfg.aero_body_start - b.cg.x, S = PI * cfg.body_diameter * cfg.body_diameter / 4;
            double vy = air_velocity.y + s.angular_velocity.z * px, vz = air_velocity.z - s.angular_velocity.y * px;
            double lim = std::fabs(air_velocity.x) * 0.36;  // stalls near 20 deg
            double k = rho * air_velocity.x * S * cfg.lab_aero_face * std::min(1.0, lim / std::max(1e-6, std::hypot(vy, vz)));
            Vec3 f{0, k * vy, k * vz};
            force += f; torque += Vec3{0, -f.z * px, f.y * px};
        }
    }

    force += in.leg_force;
    torque += in.leg_torque;

    Vec3 ground;  // world frame
    if (in.ground_active) groundForces(cfg, in, s, ground, torque, nullptr);

    Derivative d;
    d.velocity = s.velocity;
    d.acceleration = (rotate(s.attitude, force) + ground) / b.mass + Vec3{0, 0, -GRAVITY};

    // Euler's rotation equations, with the full inertia tensor (the CAD rocket isn't perfectly symmetric)
    Vec3 w = s.angular_velocity;
    Vec3 net = torque - cross(w, b.inertia * w);
    d.angular_acceleration = b.inverse_inertia * net;

    Quat q = s.attitude * Quat{0, w.x, w.y, w.z};
    d.attitude_rate = {0.5 * q.w, 0.5 * q.x, 0.5 * q.y, 0.5 * q.z};
    return d;
}

static RigidBodyState advance(RigidBodyState s, const Derivative& d, double dt) {
    s.position += d.velocity * dt;
    s.velocity += d.acceleration * dt;
    s.attitude.w += d.attitude_rate.w * dt;
    s.attitude.x += d.attitude_rate.x * dt;
    s.attitude.y += d.attitude_rate.y * dt;
    s.attitude.z += d.attitude_rate.z * dt;
    s.angular_velocity += d.angular_acceleration * dt;
    return s;
}

// Classic 4th order Runge-Kutta
RigidBodyState rk4Step(const Config& cfg, const StepInputs& in, const RigidBodyState& s, double dt) {
    Derivative k1 = derivative(cfg, in, s);
    Derivative k2 = derivative(cfg, in, advance(s, k1, dt / 2));
    Derivative k3 = derivative(cfg, in, advance(s, k2, dt / 2));
    Derivative k4 = derivative(cfg, in, advance(s, k3, dt));

    // Same as s + dt * (k1 + 2*k2 + 2*k3 + k4) / 6
    RigidBodyState next = s;
    next = advance(next, k1, dt / 6);
    next = advance(next, k2, dt / 3);
    next = advance(next, k3, dt / 3);
    next = advance(next, k4, dt / 6);
    next.attitude = normalize(next.attitude);
    return next;
}
