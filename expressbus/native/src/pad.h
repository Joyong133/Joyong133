#pragma once
#include "routegen.h"
namespace kb {
// Stop areas (terminal bays, rest-area coach park): level paving laid out in route coordinates (along, lateral)
struct PadS { double E, N, H, hd; };
struct Pad { int i = 0, kind = 0, a = 0, b = 0; float L0 = 0, L1 = 0, lf = 0, rt = 0, fr = 0; std::vector<PadS> q; std::vector<std::array<double, 3>> rg; double cE = 0, cN = 0; };
// The lot is a straight level rectangle aligned with the parked coach; the route profile is regraded so the drive in and out meets it smoothly
static inline Pad make_pad(Route &R, int i, int kind) { // kind 0 departure terminal, 1 rest area, 2 arrival terminal
	Pad p; p.i = i; p.kind = kind; if (kind == 1) { p.L0 = 72; p.L1 = 72; p.lf = 15; p.rt = 42; p.fr = 66; } else { p.L0 = kind ? 40 : 36; p.L1 = kind ? 32 : 28; p.lf = 21; p.rt = 3.f; p.fr = 24; }
	double o[6]; R.pose(i * (double)R.ds, 0, o); p.cE = o[0]; p.cN = o[1]; double sh = sin(o[3]), ch = cos(o[3]); auto U = [&](int k) { return (R.x[k] - p.cE) * sh + (R.y[k] - p.cN) * ch; }; auto V = [&](int k) { return (R.x[k] - p.cE) * ch - (R.y[k] - p.cN) * sh; }; auto in = [&](int k) { double u = U(k), v = V(k); return u > -p.L0 && u < p.L1 && v > -p.lf && v < (kind == 1 ? p.rt : 5); };
	p.a = p.b = i; while (p.a > 0 && in(p.a - 1)) p.a--; while (p.b < R.n - 1 && in(p.b + 1)) p.b++;
	double g = kind == 1 && p.b > p.a ? std::max(-.008, std::min(.008, (R.h[p.b] - R.h[p.a]) / ((p.b - p.a) * R.ds))) : 0, H = o[2]; int B = kind == 1 ? 46 : 15, na = std::max(0, p.a - B), nb = std::min(R.n - 1, p.b + B); double ga = na > 1 ? (R.h[na] - R.h[na - 2]) / (2 * R.ds) : 0, gb = nb < R.n - 3 ? (R.h[nb + 2] - R.h[nb]) / (2 * R.ds) : 0;
	auto herm = [&](double h0, double m0, double h1, double m1, double L, double t) { double t2 = t * t, t3 = t2 * t; return h0 * (2 * t3 - 3 * t2 + 1) + m0 * L * (t3 - 2 * t2 + t) + h1 * (3 * t2 - 2 * t3) + m1 * L * (t3 - t2); };
	auto worst = [&](double H) { double w = 0; for (int e = 0; e < 2; e++) { int k0 = e ? p.b : na, k1 = e ? nb : p.a; if (k1 <= k0) continue; double hp = H + g * U(e ? p.b : p.a), L = (k1 - k0) * R.ds, l = 0; for (int k = k0; k <= k1; k++) { double t = (double)(k - k0) / (k1 - k0), h = e ? herm(hp, g, R.h[nb], gb, L, t) : herm(R.h[na], ga, hp, g, L, t); if (k > k0) w = std::max(w, std::abs(h - l) / R.ds); l = h; } } return w; };
	if (kind == 1) { double best = 1e9, bh = H; for (double d = -14; d <= 14; d += .25) { double c = std::max(.02, worst(H + d)) + .0006 * std::abs(d); if (c < best) { best = c; bh = H + d; } } H = bh; }
	std::vector<double> z = R.h; for (int k = p.a; k <= p.b; k++) z[k] = H + g * U(k); for (int k = na; k < p.a; k++) z[k] = herm(R.h[na], ga, H + g * U(p.a), g, (p.a - na) * R.ds, (double)(k - na) / (p.a - na)); for (int k = p.b + 1; k <= nb; k++) z[k] = herm(H + g * U(p.b), g, R.h[nb], gb, (nb - p.b) * R.ds, (double)(k - p.b) / (nb - p.b));
	for (int k = na; k <= nb; k++) if ((k < p.a || k > p.b) && std::abs(z[k] - R.h[k]) > .1) p.rg.push_back({ R.x[k], R.y[k], z[k] }); R.h = z;
	for (float s = -p.L0; s <= p.L1 + .1f; s += 4) p.q.push_back({ p.cE + sh * s, p.cN + ch * s, H + g * s, o[3] }); return p;
}
static inline bool pad_uv(const Pad &p, double E, double N, float &u, float &v, double &H) { // nearest station; returns false when far away
	double dx = E - p.cE, dy = N - p.cN; if (dx * dx + dy * dy > 170 * 170) return false; double bd = 1e18; int b = 0; for (size_t k = 0; k < p.q.size(); k++) { double x = E - p.q[k].E, y = N - p.q[k].N, d = x * x + y * y; if (d < bd) { bd = d; b = k; } }
	const PadS &s = p.q[b]; double x = E - s.E, y = N - s.N; u = -p.L0 + b * 4 + (float)(x * sin(s.hd) + y * cos(s.hd)); v = (float)(x * cos(s.hd) - y * sin(s.hd)); H = s.H; return true;
}
static inline float pad_out(const Pad &p, float u, float v) { float a = std::max(std::max(-p.L0 - u, u - p.L1), 0.f), b = std::max(std::max(-p.lf - 1 - v, v - p.fr), 0.f); return std::sqrt(a * a + b * b); }
struct MainRd { std::vector<std::array<float, 5>> s; // x0 y0 x1 y1 hw, relative to pad centre
	void add(const Tile &t, const Pad &p) { double ox = t.ix * 2048. - p.cE, oy = t.iy * 2048. - p.cN; for (auto &q : t.roads) if (q.cls <= 1 && !(q.flags & 2)) for (size_t i = 0; i + 1 < q.p.size(); i++) { float x0 = q.p[i].x + ox, y0 = -q.p[i].z + oy, x1 = q.p[i + 1].x + ox, y1 = -q.p[i + 1].z + oy; if (std::min(std::hypot(x0, y0), std::hypot(x1, y1)) < 460) s.push_back({ x0, y0, x1, y1, q.hw }); } }
	float dist(float x, float y) const { float m = 1e9; for (auto &a : s) { float dx = a[2] - a[0], dy = a[3] - a[1], l = dx * dx + dy * dy, t = l > 0 ? std::max(0.f, std::min(1.f, ((x - a[0]) * dx + (y - a[1]) * dy) / l)) : 0; m = std::min(m, std::hypot(x - a[0] - dx * t, y - a[1] - dy * t) - a[4]); } return m; } };
static void pad_apply(const Pad &p, Tile &t) {
	double ox = t.ix * 2048., oy = t.iy * 2048.; if (p.cE < ox - 420 || p.cE > ox + 2468 || p.cN < oy - 420 || p.cN > oy + 2468) return; MainRd M; M.add(t, p); float u, v; double H; auto in = [&](double x, double y, float m) { return pad_uv(p, ox + x, oy + y, u, v, H) && pad_out(p, u, v) <= m; };
	auto level = [&](std::vector<float> &h, double x0, double y0, float c) { for (int j = 0; j < 65; j++) for (int i = 0; i < 65; i++) { double x = x0 + i * c, y = y0 + j * c; if (!pad_uv(p, ox + x, oy + y, u, v, H)) continue; float d = pad_out(p, u, v) - 5; if (d > 16) continue; float w = d <= 0 ? 1 : 1 - d / 16; w = w * w * (3 - 2 * w); float md = M.dist(ox + x - p.cE, oy + y - p.cN); w *= std::max(0.f, std::min(1.f, (md - 5) / 8)); float &g = h[j * 65 + i]; g += ((float)H - .14f - g) * w; }
		if (p.rg.size()) for (int j = 0; j < 65; j++) for (int i = 0; i < 65; i++) { double x = ox + x0 + i * c, y = oy + y0 + j * c, bd = 1e9, bh = 0; if (std::hypot(x - p.cE, y - p.cN) > 420) continue; if (pad_uv(p, x, y, u, v, H) && pad_out(p, u, v) < 5) continue; for (auto &q : p.rg) { double d = std::hypot(x - q[0], y - q[1]); if (d < bd) { bd = d; bh = q[2]; } } if (bd > 26) continue; float w = bd < 9 ? 1 : 1 - (bd - 9) / 17; w = w * w * (3 - 2 * w) * std::max(0.f, std::min(1.f, (M.dist(x - p.cE, y - p.cN) - 5) / 8)); float &g = h[j * 65 + i]; g += ((float)bh - .25f - g) * w; } };
	for (int a = 0; a < 16; a++) if (t.a[a].on) level(t.a[a].h, a % 4 * 512., a / 4 * 512., 8); level(t.h32, 0, 0, 32);
	auto near = [&](double x, double y, double m) { if (std::hypot(ox + x - p.cE, oy + y - p.cN) > 420) return false; for (auto &q : p.rg) if (std::abs(ox + x - q[0]) < m && std::hypot(ox + x - q[0], oy + y - q[1]) < m) return true; return false; };
	for (int j = 0; j < 256; j++) for (int i = 0; i < 256; i++) { double x = i * 8 + 4, y = j * 8 + 4; if (in(x, y, p.kind == 1 ? 8 : 14)) t.lc[j * 256 + i] = 11; else if (p.kind == 1 && (in(x, y, 34) || near(x, y, 30))) t.lc[j * 256 + i] = 3; else if (p.kind != 1 && in(x, y, 34)) { uint8_t &c = t.lc[j * 256 + i]; if (c == 3 || c == 6 || c == 4) c = 5; } }
	t.bld.erase(std::remove_if(t.bld.begin(), t.bld.end(), [&](const Bld &b) { Vector2 c; for (auto &q : b.p) { if (in(q.x, q.y, 2)) return true; c += q; } c /= (float)b.p.size(); return in(c.x, c.y, 2); }), t.bld.end());
	t.cars.erase(std::remove_if(t.cars.begin(), t.cars.end(), [&](const Car &c) { return in(c.p.x, -c.p.z, p.kind == 1 ? 34 : 6) || near(c.p.x, -c.p.z, p.kind == 1 ? 34 : 12); }), t.cars.end());
	std::vector<uint8_t> g; for (size_t i = 0; i + 1 < t.gh.size(); i += 2) if (!in(t.gh[i] * 32 + 16, t.gh[i + 1] * 32 + 16, 24)) { g.push_back(t.gh[i]); g.push_back(t.gh[i + 1]); } t.gh = g;
	std::vector<Piece> o; for (auto &q : t.roads) { bool main_ = q.cls <= 1 && !(q.flags & 2); bool any = false; if (!main_) for (auto &w : q.p) if (in(w.x, -w.z, .5f) || (p.kind == 1 && (q.cls >= 5 || (q.flags & 2)) && (in(w.x, -w.z, 24) || near(w.x, -w.z, 14)))) { any = true; break; } if (!any) { o.push_back(q); continue; } Piece z = q; z.p.clear(); z.f.clear(); auto flush = [&] { if (z.p.size() > 1) o.push_back(z); z.p.clear(); z.f.clear(); }; for (size_t i = 0; i < q.p.size(); i++) { if (in(q.p[i].x, -q.p[i].z, .5f) || (p.kind == 1 && (q.cls >= 5 || (q.flags & 2)) && (in(q.p[i].x, -q.p[i].z, 24) || near(q.p[i].x, -q.p[i].z, 14)))) flush(); else { z.p.push_back(q.p[i]); if (i < q.f.size()) z.f.push_back(q.f[i]); } } flush(); } t.roads.swap(o);
}
static void pad_mesh(const Pad &p, const Route &R, const MainRd &M, ChunkOut &o) { // paving; UV = (lateral, along), UV2 = (kind, 8)
	const float U0 = -p.L0; auto pt = [&](size_t k, float v) { const PadS &s = p.q[k]; return Vector3(s.E + cos(s.hd) * v - o.ox, s.H, -(s.N - sin(s.hd) * v - o.oy)); }; std::vector<float> l(p.q.size());
	for (size_t k = 0; k < p.q.size(); k++) { float v = -2.4f; for (; v > -p.lf; v -= 1) { const PadS &s = p.q[k]; if (M.dist(s.E + cos(s.hd) * (v - 1) - p.cE, s.N - sin(s.hd) * (v - 1) - p.cN) < 5) break; } l[k] = v; }
	Color K(.5f, 0, 0, 0); Vector2 u2(p.kind, 8); Vector3 up(0, 1, 0); float rt = p.kind == 1 ? p.rt : p.fr; for (size_t k = 0; k + 1 < p.q.size(); k++) { float s0 = U0 + k * 4, s1 = s0 + 4; int v = o.road.add(pt(k, l[k]), up, Vector2(l[k], s0), K, u2); o.road.add(pt(k + 1, l[k + 1]), up, Vector2(l[k + 1], s1), K, u2); o.road.add(pt(k + 1, rt), up, Vector2(rt, s1), K, u2); o.road.add(pt(k, rt), up, Vector2(rt, s0), K, u2); o.road.quad(v, v + 1, v + 2, v + 3); }
}
// cut out ground cells that would cross the inside of a tunnel tube (slopes next to the portals)
static void tunnel_clear(const Route &R, Tile &t) {
	double ox = t.ix * 2048., oy = t.iy * 2048.; std::vector<std::pair<int, uint16_t>> add; std::vector<uint8_t> seen(16 * 4096, 0);
	for (int i = 0; i + 1 < R.n; i++) {
		if (!(R.fl[i] & F_TUN) || !(R.fl[i + 1] & F_TUN)) continue; double X = R.x[i] - ox, Y = R.y[i] - oy; if (X < -60 || X > 2108 || Y < -60 || Y > 2108) continue;
		bool mw = R.fl[i] & F_MW; float hw = R.nl[i] * R.lw[i] * .05f, ls = mw ? 1.f : .3f, rs = mw ? 1.4f : ((R.fl[i] & F_LK) ? 2.f : .5f), md = R.typ[i] == 1 ? 0.f : ls;
		for (int e = 0; e < (R.typ[i] == 2 ? 2 : 1); e++) {
			float a = (e ? R.opp[i] - hw - rs : R.own[i] - hw - md) - .9f, b = (e ? R.opp[i] + hw + md : R.own[i] + hw + rs) + .9f, w = (b - a) / 2, rise = std::min(5.2f, w * .72f), oh = e ? R.oh[i] : 0.f;
			for (int z = 0; z < 4; z++) { double f = z * .25, cx = X + (R.x[i + 1] - R.x[i]) * f, cy = Y + (R.y[i + 1] - R.y[i]) * f, ch = R.h[i] + (R.h[i + 1] - R.h[i]) * f + oh, c = cos(R.hd[i]), s = sin(R.hd[i]);
				for (float x = a; x <= b; x += .8f) {
					double px = cx + c * x, py = cy - s * x; if (px < 0 || py < 0 || px >= 2048 || py >= 2048) continue; int I = (int)(px / 512), J = (int)(py / 512); const Patch &q = t.a[J * 4 + I]; if (!q.on) continue;
					double gx = (px - I * 512) / 8, gy = (py - J * 512) / 8; int u = std::min(63, (int)gx), v = std::min(63, (int)gy); double fx = gx - u, fy = gy - v; float h0 = q.h[v * 65 + u], h1 = q.h[v * 65 + u + 1], h2 = q.h[(v + 1) * 65 + u], h3 = q.h[(v + 1) * 65 + u + 1];
					double h = fx + fy <= 1 ? h0 + fx * (h1 - h0) + fy * (h2 - h0) : h3 + (1 - fx) * (h2 - h3) + (1 - fy) * (h1 - h3); float k = (x - (a + b) / 2) / w, top = 3.2f + rise * std::sqrt(std::max(0.f, 1 - k * k)); if (h < ch - .05 || h > ch + top) continue;
					int id = (J * 4 + I) * 4096 + v * 64 + u; if (!seen[id]) { seen[id] = 1; add.push_back({ J * 4 + I, (uint16_t)(v * 64 + u) }); }
				} }
		}
	}
	for (auto &q : add) t.a[q.first].holes.push_back(q.second);
}
} // namespace kb
