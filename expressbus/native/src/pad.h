#pragma once
#include "routegen.h"
namespace kb {
// Stop areas (terminal bays, rest-area coach park): level paving laid out in route coordinates (along, lateral)
struct PadS { double E, N, H, hd; };
struct Pad { int i = 0, kind = 0; float L0 = 0, L1 = 0, lf = 0, rt = 0, fr = 0; std::vector<PadS> q; double cE = 0, cN = 0; };
static inline Pad make_pad(const Route &R, int i, int kind) { // kind 0 departure terminal, 1 rest area, 2 arrival terminal
	Pad p; p.i = i; p.kind = kind; if (kind == 1) { p.L0 = 72; p.L1 = 72; p.lf = 15; p.rt = 42; p.fr = 66; } else { p.L0 = kind ? 40 : 36; p.L1 = kind ? 32 : 28; p.lf = 21; p.rt = 3.f; p.fr = 24; }
	for (float s = -p.L0; s <= p.L1 + .1f; s += 4) { double o[6]; R.pose(i * (double)R.ds + s, 0, o); p.q.push_back({ o[0], o[1], o[2], o[3] }); } double o[6]; R.pose(i * (double)R.ds, 0, o); p.cE = o[0]; p.cN = o[1]; return p;
}
static inline bool pad_uv(const Pad &p, double E, double N, float &u, float &v, double &H) { // nearest station; returns false when far away
	double dx = E - p.cE, dy = N - p.cN; if (dx * dx + dy * dy > 170 * 170) return false; double bd = 1e18; int b = 0; for (size_t k = 0; k < p.q.size(); k++) { double x = E - p.q[k].E, y = N - p.q[k].N, d = x * x + y * y; if (d < bd) { bd = d; b = k; } }
	const PadS &s = p.q[b]; double x = E - s.E, y = N - s.N; u = -p.L0 + b * 4 + (float)(x * sin(s.hd) + y * cos(s.hd)); v = (float)(x * cos(s.hd) - y * sin(s.hd)); H = s.H; return true;
}
static inline float pad_out(const Pad &p, float u, float v) { float a = std::max(std::max(-p.L0 - u, u - p.L1), 0.f), b = std::max(std::max(-p.lf - 1 - v, v - p.fr), 0.f); return std::sqrt(a * a + b * b); }
struct MainRd { std::vector<std::array<float, 5>> s; // x0 y0 x1 y1 hw, relative to pad centre
	void add(const Tile &t, const Pad &p) { double ox = t.ix * 2048. - p.cE, oy = t.iy * 2048. - p.cN; for (auto &q : t.roads) if (q.cls <= 1 && !(q.flags & 2)) for (size_t i = 0; i + 1 < q.p.size(); i++) { float x0 = q.p[i].x + ox, y0 = -q.p[i].z + oy, x1 = q.p[i + 1].x + ox, y1 = -q.p[i + 1].z + oy; if (std::min(std::hypot(x0, y0), std::hypot(x1, y1)) < 260) s.push_back({ x0, y0, x1, y1, q.hw }); } }
	float dist(float x, float y) const { float m = 1e9; for (auto &a : s) { float dx = a[2] - a[0], dy = a[3] - a[1], l = dx * dx + dy * dy, t = l > 0 ? std::max(0.f, std::min(1.f, ((x - a[0]) * dx + (y - a[1]) * dy) / l)) : 0; m = std::min(m, std::hypot(x - a[0] - dx * t, y - a[1] - dy * t) - a[4]); } return m; } };
static void pad_apply(const Pad &p, Tile &t) {
	double ox = t.ix * 2048., oy = t.iy * 2048.; if (p.cE < ox - 200 || p.cE > ox + 2248 || p.cN < oy - 200 || p.cN > oy + 2248) return; MainRd M; M.add(t, p); float u, v; double H; auto in = [&](double x, double y, float m) { return pad_uv(p, ox + x, oy + y, u, v, H) && pad_out(p, u, v) <= m; };
	auto level = [&](std::vector<float> &h, double x0, double y0, float c) { for (int j = 0; j < 65; j++) for (int i = 0; i < 65; i++) { double x = x0 + i * c, y = y0 + j * c; if (!pad_uv(p, ox + x, oy + y, u, v, H)) continue; float d = pad_out(p, u, v) - 5; if (d > 16) continue; float w = d <= 0 ? 1 : 1 - d / 16; w = w * w * (3 - 2 * w); float md = M.dist(ox + x - p.cE, oy + y - p.cN); w *= std::max(0.f, std::min(1.f, (md - 5) / 8)); float &g = h[j * 65 + i]; g += ((float)H - .14f - g) * w; } };
	for (int a = 0; a < 16; a++) if (t.a[a].on) level(t.a[a].h, a % 4 * 512., a / 4 * 512., 8); level(t.h32, 0, 0, 32);
	for (int j = 0; j < 256; j++) for (int i = 0; i < 256; i++) if (in(i * 8 + 4, j * 8 + 4, 4)) t.lc[j * 256 + i] = 7;
	t.bld.erase(std::remove_if(t.bld.begin(), t.bld.end(), [&](const Bld &b) { Vector2 c; for (auto &q : b.p) { if (in(q.x, q.y, 2)) return true; c += q; } c /= (float)b.p.size(); return in(c.x, c.y, 2); }), t.bld.end());
	t.cars.erase(std::remove_if(t.cars.begin(), t.cars.end(), [&](const Car &c) { return in(c.p.x, -c.p.z, 3); }), t.cars.end());
	std::vector<uint8_t> g; for (size_t i = 0; i + 1 < t.gh.size(); i += 2) if (!in(t.gh[i] * 32 + 16, t.gh[i + 1] * 32 + 16, 24)) { g.push_back(t.gh[i]); g.push_back(t.gh[i + 1]); } t.gh = g;
	std::vector<Piece> o; for (auto &q : t.roads) { bool main_ = q.cls <= 1 && !(q.flags & 2); bool any = false; if (!main_) for (auto &w : q.p) if (in(w.x, -w.z, .5f)) { any = true; break; } if (!any) { o.push_back(q); continue; } Piece z = q; z.p.clear(); z.f.clear(); auto flush = [&] { if (z.p.size() > 1) o.push_back(z); z.p.clear(); z.f.clear(); }; for (size_t i = 0; i < q.p.size(); i++) { if (in(q.p[i].x, -q.p[i].z, .5f)) flush(); else { z.p.push_back(q.p[i]); if (i < q.f.size()) z.f.push_back(q.f[i]); } } flush(); } t.roads.swap(o);
}
static void pad_mesh(const Pad &p, const Route &R, const MainRd &M, ChunkOut &o) { // paving; UV = (lateral, along), UV2 = (kind, 8)
	const float U0 = -p.L0; auto pt = [&](size_t k, float v) { const PadS &s = p.q[k]; return Vector3(s.E + cos(s.hd) * v - o.ox, s.H, -(s.N - sin(s.hd) * v - o.oy)); }; std::vector<float> l(p.q.size());
	for (size_t k = 0; k < p.q.size(); k++) { float v = -2.4f; for (; v > -p.lf; v -= 1) { const PadS &s = p.q[k]; if (M.dist(s.E + cos(s.hd) * (v - 1) - p.cE, s.N - sin(s.hd) * (v - 1) - p.cN) < 5) break; } l[k] = v; }
	Color K(.5f, 0, 0, 0); Vector2 u2(p.kind, 8); Vector3 up(0, 1, 0); float rt = p.kind == 1 ? p.rt : p.fr; for (size_t k = 0; k + 1 < p.q.size(); k++) { float s0 = U0 + k * 4, s1 = s0 + 4; int v = o.road.add(pt(k, l[k]), up, Vector2(l[k], s0), K, u2); o.road.add(pt(k + 1, l[k + 1]), up, Vector2(l[k + 1], s1), K, u2); o.road.add(pt(k + 1, rt), up, Vector2(rt, s1), K, u2); o.road.add(pt(k, rt), up, Vector2(rt, s0), K, u2); o.road.quad(v, v + 1, v + 2, v + 3); }
}
} // namespace kb
