// What can each character reach with which moves? Walks and jumps over a level's real collision mesh
// using the jump physics from the decomp (daPly_c). Input: export.py. Build: g++ -O3 -fopenmp reach.cpp -o reach
// usage: reach level.txt [-v] [-s x,y,z]...     (-s: start here instead of at the first entrance)
// Speed and launch speed are multiplied by the environment variables SPD and VY (default .97 and .985: a small
// safety margin; 1 and 1 is frame-perfect play). Not modelled: moving parts, poles, enemies, slides,
// tornadoes, cannons, shells. "reachable" is therefore good evidence; "unreachable" only means "not by plain movement".
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <vector>
using namespace std;
struct V { float x, y, z; };
static V operator-(V a, V b) { return {a.x-b.x, a.y-b.y, a.z-b.z}; }
static V operator+(V a, V b) { return {a.x+b.x, a.y+b.y, a.z+b.z}; }
static V operator*(V a, float k) { return {a.x*k, a.y*k, a.z*k}; }
static float dot(V a, V b) { return a.x*b.x + a.y*b.y + a.z*b.z; }
static V cross(V a, V b) { return {a.y*b.z-a.z*b.y, a.z*b.x-a.x*b.z, a.x*b.y-a.y*b.x}; }
struct Tri { V a, b, c, n; int cls, bad, water; };
struct Goal { V p; string n; };
struct Node { V p; float ny; int cls; bool water; int gx, gz; };
static vector<Tri> T; static vector<Goal> G; static vector<V> E; static vector<Node> N;
static float SPD = .97f, VY = .985f;
static const float C = 100, B = 400, R = 45;
static float x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; static int W, H, BW, BH;
static vector<vector<int>> bins, cells;
enum { TJ = 1, LJ = 2, BF = 4, SF = 8, WK = 16, LG = 32, FJ = 64 };
static const char *MN[] = {"TJ", "LJ", "BF", "SF", "WK", "LG", "FJ"};

static bool hit(const Tri &t, V o, V d, float &k, bool twoSided = false) {       // segment o..o+d
    float dn = dot(d, t.n); if (!twoSided && dn >= 0 || fabsf(dn) < 1e-6f) return false;
    float s = dot(t.a - o, t.n) / dn; if (s < 0 || s > k) return false;
    V p = o + d * s, u = cross(t.b-t.a, p-t.a), v = cross(t.c-t.b, p-t.b), w = cross(t.a-t.c, p-t.c);
    float a = dot(u, t.n), b = dot(v, t.n), c = dot(w, t.n), e = -2;
    if (!(a >= e && b >= e && c >= e || a <= -e && b <= -e && c <= -e)) return false;
    k = s; return true;
}
static int bin(float x, float z) { return clamp(int((z-z0)/B), 0, BH-1)*BW + clamp(int((x-x0)/B), 0, BW-1); }
static const Tri *ray(V o, V d, float &k, int kind = 0) {       // kind 0 solid, 1 water
    const Tri *r = nullptr; k = 1; int last = -1, n = 1 + int(max(fabsf(d.x), fabsf(d.z)) / (B/2));
    for (int i = 0; i <= n; i++) {
        int b = bin(o.x + d.x*i/n, o.z + d.z*i/n); if (b == last) continue; last = b;
        for (int j : bins[b]) if (T[j].water == kind && hit(T[j], o, d, k)) r = &T[j];
    }
    return r;
}
static float uphill(int c) { return c == 3 ? .939f : c >= 4 ? .967f : .866f; }
struct Edge { int to, need; };
static const float NOFALL = 3000;
static vector<int> near(V p, float r, float dy) {               // nodes near a landing point
    vector<int> o; int gx = int((p.x-x0)/C), gz = int((p.z-z0)/C), k = int(r/C)+1;
    for (int z = max(0, gz-k); z <= min(H-1, gz+k); z++) for (int x = max(0, gx-k); x <= min(W-1, gx+k); x++)
        for (int i : cells[z*W+x]) if (fabsf(N[i].p.y-p.y) < dy && hypotf(N[i].p.x-p.x, N[i].p.z-p.z) < r) o.push_back(i);
    return o;
}
static const float GRD[] = {.9f, .8f, .75f, .8f}, VF[] = {1, 1, .82f, .9f};
enum Kind { WALK, J1, J2, J3, BFL, SFL, LNG, WATER, KINDS };
static const int NEED[] = {0, 0, TJ, TJ, BF, SF, LJ, 0};       // the mod locks the double jump (J2) together with the triple jump
// One flight. Adds an edge per landing, and marks goals touched on the way.
static void fly(int ch, V p, float dir, int kind, bool run, bool flut, int wk, vector<Edge> &out, vector<Edge> &goals) {
    float f = GRD[ch], top = 40*f, v, s; bool rise34 = true, spin = false;
    float g0 = run ? top*SPD : 6;
    switch (kind) {
        case WALK: v = 0; s = min(g0, 20.f); break;
        case J1: case J2: v = ((kind == J1 ? 42 : 52) + g0/4)*VF[ch]; s = g0*.8f; break;
        case J3: v = (69 + g0/4)*VF[ch]; s = g0*.8f; break;
        case BFL: v = ch == 1 ? 76 : 62; s = 16; break;
        case SFL: v = 62; s = 8; break;
        case LNG: v = 30; s = min(g0*1.5f, 60.f); break;
        default: v = 42; s = 18;
    }
    v *= VY; float air = (kind == LNG ? 60 : 33)*f*SPD, acc = kind == J1 || kind == J2 || kind == J3 ? .8f : kind == BFL && false ? 1 : 1.5f;
    if (ch == 1) acc *= 2;
    if (!run && kind <= J2) air = 14;                            // a short hop
    int need = NEED[kind] | (flut ? FJ : 0), phase = 0, kicks = 0; float peak = p.y, dx = sinf(dir), dz = cosf(dir), k;
    bool held = kind == J1 || kind == J2; V start = p;
    for (int t = 0; t < 500; t++) {
        s += s < air ? min(acc, air-s) : -min(acc, s-air);
        float a = -4;
        if (kind == LNG && !kicks) a = -2;
        else if (phase == 1) {                                   // flutter
            a = 0; s *= .9375f; v += v < 0 ? .75f : 1; if (v >= 17) phase = 2;
        } else if (v >= 0) a = ch == 3 && (held || kicks) ? -2.7f : -3.25f;
        else if (ch == 1 && held) a = -1;
        else if (ch == 3 && held) a = -3.6f;
        if (ch == 1 && kind == BFL && v < 0) { spin = true; a = -4; }
        v += a; if (spin) v = max(v, -9.f); v = max(v, -75.f);
        if (flut && !phase && v < -8) phase = 1;
        V q = {p.x + dx*s, p.y + v, p.z + dz*s};
        // walls: feet, waist and head
        for (float h : {35.f, 80.f, 130.f}) {
            const Tri *w = ray({p.x, p.y+h, p.z}, {dx*(s+R), 0, dz*(s+R)}, k);
            if (w && fabsf(w->n.y) < .3f) {
                if (v <= 0 && !(need & LG)) {                    // ledge top 100..200 above the feet
                    V o = {p.x + dx*(s+R+60), p.y + 215, p.z + dz*(s+R+60)}; float kk;
                    const Tri *l = ray(o, {0, -130, 0}, kk);
                    float up; if (l && !l->bad && l->n.y > .94f && !ray({p.x, p.y+60, p.z}, {0, 160, 0}, up) && !ray({p.x, o.y-130*kk+60, p.z}, {dx*(s+R+60), 0, dz*(s+R+60)}, up))
                        for (int i : near({o.x, o.y-130*kk, o.z}, 120, 40)) out.push_back({i, need | LG});
                }
                if (ch == 0 && wk && kicks < 4 && fabsf(w->n.y) < .02f && kind != LNG && kind != WALK && p.y - start.y > 60) {
                    dx = w->n.x; dz = w->n.z; float l = hypotf(dx, dz); dx /= l; dz /= l;
                    v = 62*VY; s = 24*SPD; kicks++; need |= WK; held = false; q = p;
                } else { q.x = p.x; q.z = p.z; s = min(s, 3.f); }
                break;
            }
            if (w && w->n.y < -.3f) { q.x = p.x; q.z = p.z; s = min(s, 3.f); break; }
        }
        if (v > 0 && ray({q.x, p.y+100, q.z}, {0, v+45, 0}, k)) { q.y = p.y; v = 0; if (phase == 1) phase = 2; }
        peak = max(peak, q.y);
        for (size_t i = 0; i < G.size(); i++) { V d = G[i].p - q; if (fabsf(d.x) < 90 && fabsf(d.z) < 90 && d.y > -80 && d.y < 140) goals.push_back({int(i), need}); }
        if (v <= 0) {
            if (const Tri *w = ray({q.x, p.y+30, q.z}, {0, q.y-p.y-30, 0}, k, 1)) {
                (void)w; for (int i : near({q.x, p.y+30+(q.y-p.y-30)*k, q.z}, 75, 60)) if (N[i].water) out.push_back({i, need});
                return;
            }
            if (const Tri *f2 = ray({q.x, p.y+30, q.z}, {0, q.y-p.y-30, 0}, k)) {
                V l = {q.x, p.y+30+(q.y-p.y-30)*k, q.z};
                if (f2->bad || peak - l.y > NOFALL) return;
                if (f2->n.y > .3f) { for (int i : near(l, 75, 30 + 75*sqrtf(1-f2->n.y*f2->n.y)/f2->n.y)) out.push_back({i, need}); return; }
            }
        }
        p = q; if (p.y < -12000) return;
    }
}
int main(int c, char **v) {
    vector<V> starts; bool verb = false; FILE *f = fopen(v[1], "r"); if (!f) return 1; char l[512];
    for (int i = 2; i < c; i++) {
        if (!strcmp(v[i], "-v")) verb = true;
        else if (!strcmp(v[i], "-s")) { V p; sscanf(v[++i], "%f,%f,%f", &p.x, &p.y, &p.z); starts.push_back(p); }
    }
    while (fgets(l, 512, f)) {
        if (*l == 'T') { Tri t; sscanf(l+1, "%f%f%f%f%f%f%f%f%f%f%f%f%d%d%d", &t.a.x, &t.a.y, &t.a.z, &t.b.x, &t.b.y, &t.b.z, &t.c.x, &t.c.y, &t.c.z, &t.n.x, &t.n.y, &t.n.z, &t.cls, &t.bad, &t.water); T.push_back(t);
            for (V p : {t.a, t.b, t.c}) { x0 = min(x0, p.x); x1 = max(x1, p.x); z0 = min(z0, p.z); z1 = max(z1, p.z); } }
        else if (*l == 'G') { Goal g; char n[200]; sscanf(l+1, "%f%f%f%199s", &g.p.x, &g.p.y, &g.p.z, n); g.n = n; G.push_back(g); }
        else if (*l == 'E') { V p; sscanf(l+1, "%f%f%f", &p.x, &p.y, &p.z); E.push_back(p); }
    }
    if (getenv("SPD")) SPD = atof(getenv("SPD")); if (getenv("VY")) VY = atof(getenv("VY"));
    if (starts.empty() && !E.empty()) starts = getenv("ALL_ENTRANCES") ? E : vector<V>{E[0]};
    W = int((x1-x0)/C)+1; H = int((z1-z0)/C)+1; BW = int((x1-x0)/B)+1; BH = int((z1-z0)/B)+1; bins.resize(BW*BH); cells.resize(W*H);
    for (size_t i = 0; i < T.size(); i++) {
        auto &t = T[i]; int a = clamp(int((min({t.a.x, t.b.x, t.c.x})-5-x0)/B), 0, BW-1), b = clamp(int((max({t.a.x, t.b.x, t.c.x})+5-x0)/B), 0, BW-1);
        int d = clamp(int((min({t.a.z, t.b.z, t.c.z})-5-z0)/B), 0, BH-1), e = clamp(int((max({t.a.z, t.b.z, t.c.z})+5-z0)/B), 0, BH-1);
        for (int z = d; z <= e; z++) for (int x = a; x <= b; x++) bins[z*BW+x].push_back(int(i));
    }
    for (int z = 0; z < H; z++) for (int x = 0; x < W; x++) {
        V o = {x0+(x+.5f)*C, 30000, z0+(z+.5f)*C}; vector<pair<float, const Tri *>> hs; float wy = -1e9;
        for (int j : bins[bin(o.x, o.z)]) { float k = 1; if (T[j].n.y > .3f && hit(T[j], o, {0, -60000, 0}, k)) hs.push_back({30000-60000*k, &T[j]}); }
        sort(hs.begin(), hs.end(), [](auto &a, auto &b) { return a.first > b.first; }); float prev = 1e9;
        for (auto &h : hs) {
            if (prev - h.first < 5) continue;
            prev = h.first; if (h.second->water) { wy = h.first; cells[z*W+x].push_back(int(N.size())); N.push_back({{o.x, wy, o.z}, 1, 0, true, x, z}); continue; }
            bool uw = h.first < wy - 100; float k; if (h.second->bad && !uw) continue;
            if (ray({o.x, h.first+10, o.z}, {0, 130, 0}, k)) continue;
            cells[z*W+x].push_back(int(N.size())); N.push_back({{o.x, h.first, o.z}, uw ? 1 : h.second->n.y, h.second->cls, uw, x, z});
        }
    }
    vector<int> st; for (V p : starts) { float k; const Tri *t = ray({p.x, p.y+60, p.z}, {0, -6000, 0}, k); if (t) for (int i : near({p.x, p.y+60-6000*k, p.z}, 110, 60)) st.push_back(i); }
    sort(st.begin(), st.end()); st.erase(unique(st.begin(), st.end()), st.end());
    fprintf(stderr, "%zu triangles, %zu nodes, %zu start nodes\n", T.size(), N.size(), st.size());
    printf("%-34s", "goal (minimal move sets)"); puts("");
    vector<string> res(G.size());
    for (int ch = 0; ch < 4; ch++) {
        vector<vector<Edge>> ed(N.size()), ge(N.size());
        vector<char> known(N.size()); vector<int> front = st; for (int i : st) known[i] = 1;
        while (!front.empty()) {                                 // only expand what full moves can reach
        #pragma omp parallel for schedule(dynamic, 16)
        for (size_t fi = 0; fi < front.size(); fi++) {
            int i = front[fi]; Node &n = N[i]; auto &o = ed[i]; auto &g = ge[i]; float k;
            for (size_t j = 0; j < G.size(); j++) { V d = G[j].p - n.p; if (fabsf(d.x) < 90 && fabsf(d.z) < 90 && d.y > -80 && d.y < 140) g.push_back({int(j), 0}); }
            bool ok[8] = {};
            for (int z = -1; z <= 1; z++) for (int x = -1; x <= 1; x++) if ((x || z) && n.gx+x >= 0 && n.gx+x < W && n.gz+z >= 0 && n.gz+z < H)
                for (int j : cells[(n.gz+z)*W+n.gx+x]) {
                    Node &m = N[j]; float dy = m.p.y-n.p.y, d = hypotf(float(x), float(z))*C;
                    if (n.water && m.water) { if (!ray(n.p + V{0, 20, 0}, m.p - n.p, k)) o.push_back({j, 0}); continue; }
                    if (n.water != m.water && fabsf(dy) < 110) { o.push_back({j, 0}); continue; }
                    if (n.water || m.water) continue;
                    if (dy > d*.6f+12 || dy < -d*1.2f || ray(n.p + V{0, 60, 0}, m.p - n.p, k)) continue;
                    if (dy > 10 && (n.ny < uphill(n.cls) || m.ny < uphill(m.cls))) continue;
                    o.push_back({j, 0}); int oct = int(lroundf(atan2f(float(x), float(z))/float(M_PI/4))+8)%8; if (fabsf(dy) < 45) ok[oct] = true;
                }
            if (n.water) {                                       // swim up and down, or jump out at the surface
                for (int j : cells[n.gz*W+n.gx]) if (N[j].water && j != int(i) && !ray(n.p + V{0, 10, 0}, N[j].p - n.p, k)) o.push_back({j, 0});
                for (int a = 0; a < 16; a++) fly(ch, n.p, a*float(M_PI/8), WATER, false, false, 0, o, g);
                continue;
            }
            bool steep = n.ny < uphill(n.cls);
            for (int a = 0; a < 32; a++) {
                float dir = a*float(M_PI/16); int back = (int(lroundf(a/4.f))+4)%8; bool run = ok[back];
                if (run) {                                       // a full-speed jump needs about 350 units of run-up
                    float y = n.p.y; for (int s = 1; s <= 3 && run; s++) { V q = {n.p.x-sinf(dir)*s*C, y, n.p.z-cosf(dir)*s*C}; auto m = near(q, 75, 60); run = !m.empty(); if (run) y = N[m[0]].p.y; }
                }
                fly(ch, n.p, dir, WALK, run, false, 0, o, g); if (steep) continue;
                for (int r = 0; r <= int(run); r++) for (int kd : {J1, J2}) {
                    if (kd == J2 && !r && none_of(ok, ok+8, [](bool b) { return b; })) continue;
                    fly(ch, n.p, dir, kd, r, false, 0, o, g);
                    if (ch == 3) fly(ch, n.p, dir, kd, r, true, 0, o, g);
                    if (ch == 0) fly(ch, n.p, dir, kd, r, false, 1, o, g);
                }
                if (run) { fly(ch, n.p, dir, J3, true, false, 0, o, g); fly(ch, n.p, dir, LNG, true, false, 0, o, g); }
                fly(ch, n.p, dir, BFL, false, false, 0, o, g); if (any_of(ok, ok+8, [](bool b) { return b; })) fly(ch, n.p, dir, SFL, false, false, 0, o, g);
            }
            sort(o.begin(), o.end(), [](Edge a, Edge b) { return a.to != b.to ? a.to < b.to : a.need < b.need; });
            o.erase(unique(o.begin(), o.end(), [](Edge a, Edge b) { return a.to == b.to && a.need == b.need; }), o.end());
            sort(g.begin(), g.end(), [](Edge a, Edge b) { return a.to != b.to ? a.to < b.to : a.need < b.need; });
            g.erase(unique(g.begin(), g.end(), [](Edge a, Edge b) { return a.to == b.to && a.need == b.need; }), g.end());
        }
        vector<int> next; for (int i : front) for (auto &e : ed[i]) if (!known[e.to]) { known[e.to] = 1; next.push_back(e.to); }
        front = next; }
        int all = TJ|LJ|BF|SF|LG | (ch == 0 ? WK : 0) | (ch == 3 ? FJ : 0); vector<vector<int>> sets(G.size());
        vector<int> order; for (int m = 0; m < 128; m++) if (!(m & ~all)) order.push_back(m);
        sort(order.begin(), order.end(), [](int a, int b) { int p = __builtin_popcount(a), q = __builtin_popcount(b); return p != q ? p < q : a < b; });
        vector<vector<char>> got(128);
        #pragma omp parallel for schedule(dynamic, 1)
        for (size_t oi = 0; oi < order.size(); oi++) {
            int m = order[oi]; vector<char> seen(N.size()), gg(G.size()); vector<int> q = st; for (int i : q) seen[i] = 1;
            while (!q.empty()) { int i = q.back(); q.pop_back(); for (auto &e : ge[i]) if (!(e.need & ~m)) gg[e.to] = 1; for (auto &e : ed[i]) if (!(e.need & ~m) && !seen[e.to]) { seen[e.to] = 1; q.push_back(e.to); } }
            got[m] = gg;
        }
        for (size_t j = 0; j < G.size(); j++) for (int m : order) if (got[m][j] && none_of(sets[j].begin(), sets[j].end(), [&](int s) { return !(s & ~m); })) sets[j].push_back(m);
        for (size_t j = 0; j < G.size(); j++) {
            string r; for (int m : sets[j]) { string t; for (int b = 0; b < 7; b++) if (m >> b & 1) t += string(t.empty() ? "" : "+") + MN[b]; r += (r.empty() ? "" : " ") + (t.empty() ? "free" : t); }
            res[j] += string("  ") + "MLWY"[ch] + "[" + (r.empty() ? "-" : r) + "]";
        }
    }
    map<string, int> shown;
    for (size_t j = 0; j < G.size(); j++) {
        char b[700]; snprintf(b, 700, "%-24s %6.0f %6.0f %6.0f", G[j].n.c_str(), G[j].p.x, G[j].p.y, G[j].p.z);
        bool dull = res[j] == "  M[free]  L[free]  W[free]  Y[free]";
        if (verb || !dull) printf("%s%s\n", b, res[j].c_str()); else shown["all free"]++;
    }
    printf("%d more goals are free for everyone\n", shown["all free"]);
}
