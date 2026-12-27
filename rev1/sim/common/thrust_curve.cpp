#include "thrust_curve.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <sstream>

bool ThrustCurve::load(const std::string& path) {
    std::ifstream file(path);
    if (!file) return false;

    // Every motor starts at zero thrust
    times = {0};
    thrusts = {0};
    bool got_header = false;

    std::string line;
    while (std::getline(file, line)) {
        size_t start = line.find_first_not_of(" \t\r");
        if (start == std::string::npos || line[start] == ';') continue;  // blank or comment

        std::stringstream ss(line);
        if (!got_header) {
            // Header: name diameter(mm) length(mm) delays propellant_mass(kg) total_mass(kg) maker
            std::string diameter, length, delays;
            ss >> name >> diameter >> length >> delays >> propellant_mass >> total_mass;
            got_header = true;
            continue;
        }

        double t, f;
        if (ss >> t >> f) {
            times.push_back(t);
            thrusts.push_back(f);
        }
    }
    return got_header && times.size() > 2;
}

double ThrustCurve::thrust(double t) const {
    if (t <= 0 || t >= times.back()) return 0;

    if (!so_far.empty()) {
        double at = t / times[1];
        size_t i = std::min((size_t)at, times.size() - 2);
        return thrusts[i] + (at - i) * (thrusts[i + 1] - thrusts[i]);
    }

    // Find the two points around t and draw a straight line between them
    for (size_t i = 1; i < times.size(); i++) {
        if (t <= times[i]) {
            double fraction = (t - times[i - 1]) / (times[i] - times[i - 1]);
            return thrusts[i - 1] + fraction * (thrusts[i] - thrusts[i - 1]);
        }
    }
    return 0;
}

double ThrustCurve::impulseUpTo(double t) const {
    if (!so_far.empty()) {
        if (t <= 0) return 0;
        if (t >= times.back()) return so_far.back();
        size_t i = std::min((size_t)(t / times[1]), times.size() - 2);
        return so_far[i] + 0.5 * (thrusts[i] + thrust(t)) * (t - times[i]);
    }
    // Area under the curve, one trapezoid at a time
    double impulse = 0;
    for (size_t i = 1; i < times.size(); i++) {
        if (t <= times[i - 1]) break;
        double end = std::min(t, times[i]);
        impulse += (thrusts[i - 1] + thrust(end)) / 2 * (end - times[i - 1]);
    }
    return impulse;
}

ThrustCurve ThrustCurve::shaped(double peak, double fade) const {
    if (peak == 0 && fade == 0) return *this;
    ThrustCurve out = *this;
    out.times.clear();
    out.thrusts.clear();
    double T = burnTime(), top = 0;
    for (size_t i = 1; i < times.size(); i++) if (thrusts[i] > thrusts[(size_t)top]) top = (double)i;
    double when = times[(size_t)top];
    const int n = 120;
    for (int i = 0; i <= n; i++) {
        double t = T * i / n, f = i == n ? 0 : thrust(t);
        f *= 1 + peak * std::exp(-std::pow((t - when) / 0.15, 2)) + fade * (1 - 2 * t / T);
        out.times.push_back(t);
        out.thrusts.push_back(std::max(f, 0.0));
    }
    double sum = 0, step = T / n;
    for (int i = 1; i <= n; i++) sum += 0.5 * step * (out.thrusts[i - 1] + out.thrusts[i]);
    double keep = totalImpulse() / sum;
    out.so_far.assign(1, 0.0);
    for (double& f : out.thrusts) f *= keep;
    for (int i = 1; i <= n; i++) out.so_far.push_back(out.so_far.back() + 0.5 * step * (out.thrusts[i - 1] + out.thrusts[i]));
    return out;
}
