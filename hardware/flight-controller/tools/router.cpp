// Small grid router for the flight controller: 2 signal layers, 0.1 mm grid, 45 degree tracks, rip up and retry until no two nets touch.
// Reads a plain list on stdin (written by route.py), writes tracks and vias on stdout.
#include <array>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <queue>
#include <sstream>
#include <string>
#include <vector>
#include <algorithm>
using namespace std;
const double G = .1, LO = -36.5; const int N = 731, NN = N * N;
struct Pad { int net; double x1, y1, x2, y2; int layers; bool hole; double cx, cy; int grp; };       // layers: bit 0 top, bit 1 bottom
struct Seg { int net, layer; double x1, y1, x2, y2, hw; };
struct Region { string kind; int net; int layers; double k; vector<pair<double,double>> p; };
struct Net { string name; double hw, clr; int plane = -1; int planeGoal = 0; vector<vector<int>> groups; vector<array<int,3>> cells; vector<int> vias; double viaR = .25; vector<pair<int,int>> out; vector<vector<array<int,3>>> paths; };
vector<Pad> pads; vector<Seg> fixedSeg; vector<array<double,4>> fixedVia; vector<Region> regs; vector<Net> nets;
int ix(double v) { return (int)lround((v - LO) / G); } double xy(int i) { return LO + i * G; }
bool inside(const vector<pair<double,double>>& p, double x, double y) { bool c = false; for (size_t i = 0, j = p.size() - 1; i < p.size(); j = i++) if ((p[i].second > y) != (p[j].second > y) && x < (p[j].first - p[i].first) * (y - p[i].second) / (p[j].second - p[i].second) + p[i].first) c = !c; return c; }
double distSeg(double px, double py, const Seg& s) { double dx = s.x2 - s.x1, dy = s.y2 - s.y1, l = dx * dx + dy * dy, t = l > 0 ? max(0., min(1., ((px - s.x1) * dx + (py - s.y1) * dy) / l)) : 0; return hypot(px - s.x1 - t * dx, py - s.y1 - t * dy); }
vector<uint8_t> hardT[2], hardV; vector<float> softT[2], softV, hist[2], histV; vector<int> lastT[2], lastV; int stampId = 0;
void rectStamp(vector<uint8_t>& m, double x1, double y1, double x2, double y2, double r) {
    for (int i = max(0, ix(x1 - r) - 1); i <= min(N - 1, ix(x2 + r) + 1); i++) for (int j = max(0, ix(y1 - r) - 1); j <= min(N - 1, ix(y2 + r) + 1); j++) {
        double x = xy(i), y = xy(j), dx = max({x1 - x, 0., x - x2}), dy = max({y1 - y, 0., y - y2}); if (hypot(dx, dy) < r - 1e-6) m[j * N + i] = 1; } }
void segStamp(vector<uint8_t>& m, const Seg& s, double r) {
    for (int i = max(0, ix(min(s.x1, s.x2) - r) - 1); i <= min(N - 1, ix(max(s.x1, s.x2) + r) + 1); i++) for (int j = max(0, ix(min(s.y1, s.y2) - r) - 1); j <= min(N - 1, ix(max(s.y1, s.y2) + r) + 1); j++) if (distSeg(xy(i), xy(j), s) < r - 1e-6) m[j * N + i] = 1; }
void disc(vector<float>& m, vector<int>& last, int c, double r, float v) { int k = (int)(r / G) + 1, ci = c % N, cj = c / N; for (int dj = -k; dj <= k; dj++) for (int di = -k; di <= k; di++) if (hypot(di, dj) * G < r - 1e-6) { int i = ci + di, j = cj + dj; if (i < 0 || j < 0 || i >= N || j >= N) continue; int q = j * N + i; if (last[q] != stampId) { last[q] = stampId; m[q] += v; } } }
const int DX[8] = {1, 1, 0, -1, -1, -1, 0, 1}, DY[8] = {0, 1, 1, 1, 0, -1, -1, -1};
vector<float> g; vector<int> gen, from; int curGen = 0;
void prepare(int n, float present) {
    Net& A = nets[n];
    for (int l = 0; l < 2; l++) { fill(hardT[l].begin(), hardT[l].end(), 0); fill(softT[l].begin(), softT[l].end(), 0.f); } fill(hardV.begin(), hardV.end(), 0); fill(softV.begin(), softV.end(), 0.f);
    for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { double x = xy(i), y = xy(j), r = hypot(x, y); double e = min(36.0 - r, y + 35.3); if (e < .35 + A.hw) hardT[0][j * N + i] = hardT[1][j * N + i] = 1; if (e < .35 + A.viaR) hardV[j * N + i] = 1; }
    for (auto& p : pads) { bool own = p.net == n; double c = p.hole ? max(A.clr, p.net < 0 ? .31 : .2) : A.clr;
        if (!own) { for (int l = 0; l < 2; l++) if (p.layers >> l & 1) rectStamp(hardT[l], p.x1, p.y1, p.x2, p.y2, A.hw + c); rectStamp(hardV, p.x1, p.y1, p.x2, p.y2, A.viaR + c); }
        else rectStamp(hardV, p.x1, p.y1, p.x2, p.y2, A.viaR + .03); }
    for (auto& s : fixedSeg) if (s.net != n) { segStamp(hardT[s.layer], s, s.hw + A.hw + A.clr); segStamp(hardV, s, s.hw + A.viaR + A.clr); }
    for (auto& v : fixedVia) { Seg s{0, 0, v[1], v[2], v[1], v[2], 0}; if ((int)v[0] != n) { for (int l = 0; l < 2; l++) segStamp(hardT[l], s, v[3] + A.hw + A.clr); segStamp(hardV, s, v[3] + A.viaR + A.clr); } else segStamp(hardV, s, .56); }
    for (auto& R : regs) { if (R.net == n) continue; double x1 = 99, x2 = -99, y1 = 99, y2 = -99; for (auto& q : R.p) { x1 = min(x1, q.first); x2 = max(x2, q.first); y1 = min(y1, q.second); y2 = max(y2, q.second); }
        if (R.kind == "plane") continue;
        for (int i = max(0, ix(x1)); i <= min(N - 1, ix(x2)); i++) for (int j = max(0, ix(y1)); j <= min(N - 1, ix(y2)); j++) if (inside(R.p, xy(i), xy(j))) { int c = j * N + i;
            for (int l = 0; l < 2; l++) if (R.layers >> l & 1) { if (R.kind == "block") hardT[l][c] = 1; else softT[l][c] += R.k; }
            if (R.kind == "block") { if (R.layers & 4) hardV[c] = 1; } else softV[c] += R.k * 4; } }
    for (int o = 0; o < (int)nets.size(); o++) if (o != n) { Net& O = nets[o]; double c = max(A.clr, O.clr);
        stampId++; for (auto& q : O.cells) disc(softT[q[0]], lastT[q[0]], q[1], O.hw + A.hw + c, present);
        for (int v : O.vias) for (int l = 0; l < 2; l++) disc(softT[l], lastT[l], v, O.viaR + A.hw + c, present);
        stampId++; for (auto& q : O.cells) disc(softV, lastV, q[1], O.hw + A.viaR + c, present * 2); for (int v : O.vias) disc(softV, lastV, v, O.viaR + A.viaR + c, present * 2); }
}
// cells of a pad that a track may end on
void padCells(const Pad& p, vector<array<int,2>>& out) { double w = p.x2 - p.x1, h = p.y2 - p.y1, mx = w < .72 ? .051 : w / 2 - .2, my = h < .72 ? .051 : h / 2 - .2; bool any = false;
    for (int i = ix(p.cx - mx); i <= ix(p.cx + mx); i++) for (int j = ix(p.cy - my); j <= ix(p.cy + my); j++) if (fabs(xy(i) - p.cx) <= mx + 1e-6 && fabs(xy(j) - p.cy) <= my + 1e-6) { any = true; for (int l = 0; l < 2; l++) if (p.layers >> l & 1) out.push_back({l, j * N + i}); }
    if (!any) for (int l = 0; l < 2; l++) if (p.layers >> l & 1) out.push_back({l, ix(p.cy) * N + ix(p.cx)}); }
vector<uint8_t> goal[2], planeOk;
bool route(int n) {
    Net& A = nets[n]; A.cells.clear(); A.vias.clear(); A.paths.clear();
    vector<vector<array<int,2>>> gc; for (auto& gr : A.groups) { gc.push_back({}); for (int p : gr) padCells(pads[p], gc.back()); }
    vector<char> done(gc.size(), 0); vector<array<int,2>> tree; bool ok = true;
    if (A.planeGoal) { fill(planeOk.begin(), planeOk.end(), 1); for (auto& R : regs) if (R.kind == "plane" && A.planeGoal == 1) { double m = .45; for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { double x = xy(i), y = xy(j); int k = 0; for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) k += inside(R.p, x + a * m, y + b * m); if (R.net == n ? k < 9 : k > 0) planeOk[j * N + i] = 0; } } }
    size_t left = gc.size(); if (!A.planeGoal) { done[0] = 1; tree = gc[0]; left--; }
    while (left) {
        // plane nets: each group finds its own way to a via. Others: grow one tree
        size_t cur = 0; if (A.planeGoal) { while (done[cur]) cur++; tree = gc[cur]; }
        for (int l = 0; l < 2; l++) fill(goal[l].begin(), goal[l].end(), 0);
        double gx1 = 99, gx2 = -99, gy1 = 99, gy2 = -99;
        if (!A.planeGoal) for (size_t k = 0; k < gc.size(); k++) if (!done[k]) for (auto& c : gc[k]) { goal[c[0]][c[1]] = k + 1; double x = xy(c[1] % N), y = xy(c[1] / N); gx1 = min(gx1, x); gx2 = max(gx2, x); gy1 = min(gy1, y); gy2 = max(gy2, y); }
        auto h = [&](int c) { if (A.planeGoal) return 0.; double x = xy(c % N), y = xy(c / N), dx = max({gx1 - x, 0., x - gx2}) / G, dy = max({gy1 - y, 0., y - gy2}) / G; return max(dx, dy) + .414 * min(dx, dy); };
        curGen++; typedef pair<float,int> Q; priority_queue<Q, vector<Q>, greater<Q>> q; const int S = 2 * NN * 8;
        auto push = [&](int s, float c, int f) { if (gen[s] != curGen || c < g[s] - 1e-4) { gen[s] = curGen; g[s] = c; from[s] = f; q.push({c + (float)(s < S ? h((s / 8) % NN) : 0), s}); } };
        for (auto& c : tree) for (int d = 0; d < 8; d++) push((c[0] * NN + c[1]) * 8 + d, 0, -1);
        int end = -1; int hit = 0;
        while (!q.empty()) { auto [f, s] = q.top(); q.pop(); if (s >= S) { end = s; break; }
            int d = s & 7, c = (s >> 3) % NN, l = (s >> 3) / NN; if (f > g[s] + (float)h(c) + 1e-2) continue;
            if (!A.planeGoal && goal[l][c]) { end = s; hit = goal[l][c]; break; }
            int i = c % N, j = c / N; bool start = from[s] == -1;
            for (int t = 0; t < 8; t++) { int b = abs(t - d); b = min(b, 8 - b); if (!start && b > 2) continue; int a = i + DX[t], e = j + DY[t]; if (a < 0 || e < 0 || a >= N || e >= N) continue; int c2 = e * N + a; if (hardT[l][c2]) continue;
                float step = (t & 1 ? 1.414f : 1.f) * (1 + hist[l][c2] + softT[l][c2]) + (start ? 0 : b == 1 ? 1.2f : b == 2 ? 5.f : 0); push((l * NN + c2) * 8 + t, g[s] + step, s); }
            if (!hardV[c] && !start) { float vc = (A.planeGoal ? 3.f : 14.f) + softV[c] * 2 + histV[c] * 4; if (A.planeGoal) { if (planeOk[c]) push(S + l * NN + c, g[s] + vc, s); } else if (!hardT[1 - l][c]) push(((1 - l) * NN + c) * 8 + d, g[s] + vc, s); } }
        if (end < 0) { ok = false; if (getenv("VERB")) fprintf(stderr, "  no way: %s\n", nets[n].name.c_str()); if (A.planeGoal) { done[cur] = 1; left--; continue; } break; }
        vector<array<int,3>> path; int s = end; if (s >= S) { int c = (s - S) % NN; A.vias.push_back(c); for (int e = -5; e <= 5; e++) for (int k = -5; k <= 5; k++) if (hypot(e, k) < 5.6) { int q2 = c + e * N + k; if (q2 >= 0 && q2 < NN) hardV[q2] = 1; } s = from[s]; path.push_back({((s >> 3) / NN), c, 1}); }
        while (s != -1) { int c = (s >> 3) % NN, l = (s >> 3) / NN; if (!path.empty() && path.back()[0] != l) A.vias.push_back(c); if (path.empty() || path.back()[0] != l || path.back()[1] != c) path.push_back({l, c, 0}); s = from[s]; }
        for (auto& p : path) { A.cells.push_back({p[0], p[1], 0}); if (!A.planeGoal) tree.push_back({p[0], p[1]}); }
        A.paths.push_back(path); if (A.planeGoal) { done[cur] = 1; } else { done[hit - 1] = 1; for (auto& c : gc[hit - 1]) tree.push_back(c); } left--;
    }
    return ok;
}
int main() {
    string line; int iters = 60; while (getline(cin, line)) { istringstream f(line); string k; f >> k;
        if (k == "net") { Net a; int pg; f >> a.name >> a.hw >> a.clr >> a.viaR >> pg; a.hw /= 2; a.planeGoal = pg; nets.push_back(a); }
        else if (k == "pad") { Pad p; int h; f >> p.net >> p.cx >> p.cy >> p.x1 >> p.y1 >> p.x2 >> p.y2 >> p.layers >> h; p.hole = h; pads.push_back(p); }
        else if (k == "group") { int n; f >> n; vector<int> v; int p; while (f >> p) v.push_back(p); nets[n].groups.push_back(v); }
        else if (k == "seg") { Seg s; f >> s.net >> s.layer >> s.x1 >> s.y1 >> s.x2 >> s.y2 >> s.hw; s.hw /= 2; fixedSeg.push_back(s); }
        else if (k == "via") { array<double,4> v; f >> v[0] >> v[1] >> v[2] >> v[3]; fixedVia.push_back(v); }
        else if (k == "iters") f >> iters;
        else if (k == "region") { Region r; f >> r.kind >> r.net >> r.layers >> r.k; double x, y; while (f >> x >> y) r.p.push_back({x, y}); regs.push_back(r); } }
    for (int l = 0; l < 2; l++) { hardT[l].assign(NN, 0); softT[l].assign(NN, 0); hist[l].assign(NN, 0); lastT[l].assign(NN, 0); goal[l].assign(NN, 0); } hardV.assign(NN, 0); softV.assign(NN, 0); histV.assign(NN, 0); lastV.assign(NN, 0); planeOk.assign(NN, 1);
    int S = 2 * NN * 8 + 2 * NN; g.assign(S, 0); gen.assign(S, 0); from.assign(S, 0);
    vector<int> todo; for (int n = 0; n < (int)nets.size(); n++) if (nets[n].groups.size() > (nets[n].planeGoal ? 0 : 1)) todo.push_back(n);
    vector<char> bad(nets.size(), 1), fail(nets.size(), 0); float present = .3f;
    for (int it = 0; it < iters; it++) { int nb = 0, nf = 0; string who;
        for (int n : todo) { if (it > 2 && !bad[n]) continue; prepare(n, present); fail[n] = !route(n); }
        for (int n : todo) { int c = 0; Net& A = nets[n];
            // count places where two nets are too close
            for (int l = 0; l < 2; l++) fill(softT[l].begin(), softT[l].end(), 0.f); fill(softV.begin(), softV.end(), 0.f);
            for (int o = 0; o < (int)nets.size(); o++) if (o != n) { Net& O = nets[o]; double cl = max(A.clr, O.clr); stampId++; for (auto& q : O.cells) disc(softT[q[0]], lastT[q[0]], q[1], O.hw + A.hw + cl, 1); for (int v : O.vias) for (int l = 0; l < 2; l++) disc(softT[l], lastT[l], v, O.viaR + A.hw + cl, 1); stampId++; for (auto& q : O.cells) disc(softV, lastV, q[1], O.hw + A.viaR + cl, 1); for (int v : O.vias) disc(softV, lastV, v, O.viaR + A.viaR + cl, 1); }
            for (auto& q : A.cells) if (softT[q[0]][q[1]] > 0) { c++; hist[q[0]][q[1]] += .4f; } for (int v : A.vias) if (softV[v] > 0) { c++; histV[v] += .8f; }
            bad[n] = c > 0 || fail[n]; if (bad[n]) { nb++; if (nb < 9) who += " " + A.name; } nf += fail[n]; }
        fprintf(stderr, "%d: %d nets touching, %d not finished%s\n", it, nb, nf, who.c_str()); present = min(present * 1.35f, 60.f); if (!nb) break; }
    for (int n : todo) { Net& A = nets[n]; for (int v : A.vias) printf("via %s %.3f %.3f %.3f\n", A.name.c_str(), xy(v % N), xy(v / N), A.viaR * 2);
        for (auto& p : A.paths) { size_t i = 0; while (i + 1 < p.size()) { if (p[i][0] != p[i + 1][0]) { i++; continue; } int dx = p[i + 1][1] % N - p[i][1] % N, dy = p[i + 1][1] / N - p[i][1] / N; size_t j = i + 1; while (j + 1 < p.size() && p[j + 1][0] == p[i][0] && p[j + 1][1] % N - p[j][1] % N == dx && p[j + 1][1] / N - p[j][1] / N == dy) j++; printf("seg %s %d %.3f %.3f %.3f %.3f %.3f\n", A.name.c_str(), p[i][0], xy(p[i][1] % N), xy(p[i][1] / N), xy(p[j][1] % N), xy(p[j][1] / N), A.hw * 2); i = j; } } }
}
