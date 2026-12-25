#pragma once
#include <cstdint>
#include <cmath>
#include <cstring>
#include <memory>
#include <vector>
#include <string>
#include <algorithm>
#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/variant/packed_byte_array.hpp>
#include <godot_cpp/variant/packed_float32_array.hpp>
using namespace godot;
namespace kb {
struct Rd { // little-endian cursor
	const uint8_t *p, *e;
	template <class T> T g() { T v{}; if (p + sizeof(T) <= e) memcpy(&v, p, sizeof(T)); p += sizeof(T); return v; }
	const uint8_t *raw(size_t n) { const uint8_t *q = p; p += n; return q; }
};
static inline uint32_t hsh(uint32_t a) { a ^= a >> 16; a *= 0x7feb352dU; a ^= a >> 15; a *= 0x846ca68bU; a ^= a >> 16; return a; }
static inline uint32_t hsh2(int a, int b, int s = 0) { return hsh((uint32_t)a * 73856093u ^ hsh((uint32_t)b * 19349663u ^ (uint32_t)s * 83492791u)); }
static inline float rf(uint32_t h) { return (h & 0xffffff) / 16777216.f; }
static inline void undelta(const uint8_t *q, int n, int32_t *o) {
	int N = n * n;
	for (int i = 0; i < N; i++) o[i] = (int16_t)(q[i] | (q[i + N] << 8));
	for (int j = 1; j < n; j++) for (int i = 0; i < n; i++) o[j * n + i] += o[(j - 1) * n + i];
	for (int j = 0; j < n; j++) for (int i = 1; i < n; i++) o[j * n + i] += o[j * n + i - 1];
}
struct Patch { std::vector<float> h; std::vector<uint16_t> holes; bool on = false; };
struct Piece { uint8_t cls, flags, lanes, mask; float hw; std::vector<Vector3> p; std::vector<uint8_t> f; }; // local x=E,y=h,z=-N
struct Bld { uint8_t type, seed; float base, h; std::vector<Vector2> p; }; // local E,N (ccw)
struct Span { Vector3 a, b; };
struct Car { Vector3 p; float ang; uint8_t seed; };
struct Tile { // level b
	int ix = 0, iy = 0; std::vector<float> h32; std::vector<uint8_t> lc; uint8_t ori[64]; Patch a[16];
	std::vector<Piece> roads; std::vector<Bld> bld; std::vector<Span> spans; std::vector<uint8_t> gh; std::vector<Car> cars;
	PackedByteArray webp;
	float height(float x, float y) const { // local metres E,N
		int i = std::min(3, std::max(0, (int)(x / 512))), j = std::min(3, std::max(0, (int)(y / 512))); const Patch &q = a[j * 4 + i];
		if (q.on) return bil(q.h.data(), (x - i * 512) / 8, (y - j * 512) / 8);
		return bil(h32.data(), x / 32, y / 32);
	}
	static float bil(const float *h, float u, float v) {
		int i = std::min(63, std::max(0, (int)u)), j = std::min(63, std::max(0, (int)v)); float fu = std::min(1.f, std::max(0.f, u - i)), fv = std::min(1.f, std::max(0.f, v - j)); const float *q = h + j * 65 + i;
		return fu + fv <= 1 ? q[0] + (q[1] - q[0]) * fu + (q[65] - q[0]) * fv : q[66] + (q[65] - q[66]) * (1 - fu) + (q[1] - q[66]) * (1 - fv);
	}
	int code(float x, float y) const { int i = std::min(255, std::max(0, (int)(x / 8))), j = std::min(255, std::max(0, (int)(y / 8))); return lc[j * 256 + i]; }
};
static inline bool read_blob(const String &path, PackedByteArray &raw, PackedByteArray &webp) {
	PackedByteArray f = FileAccess::get_file_as_bytes(path); if (f.size() < 12) return false;
	Rd r{ f.ptr(), f.ptr() + f.size() }; uint32_t n = r.g<uint32_t>(), z = r.g<uint32_t>(), w = r.g<uint32_t>();
	raw = f.slice(12, 12 + z).decompress(n, 2); webp = f.slice(12 + z, 12 + z + w); return raw.size() == (int64_t)n;
}
static inline std::shared_ptr<Tile> load_b(const String &path) {
	PackedByteArray raw; auto t = std::make_shared<Tile>(); if (!read_blob(path, raw, t->webp)) return nullptr;
	Rd r{ raw.ptr(), raw.ptr() + raw.size() }; r.g<uint32_t>(); t->ix = r.g<int32_t>(); t->iy = r.g<int32_t>(); int am = r.g<uint16_t>();
	int32_t tmp[65 * 65]; undelta(r.raw(65 * 65 * 2), 65, tmp); t->h32.resize(4225); for (int i = 0; i < 4225; i++) t->h32[i] = tmp[i] * .1f;
	const uint8_t *l = r.raw(32768); t->lc.resize(65536); for (int i = 0; i < 32768; i++) { t->lc[i * 2] = l[i] & 15; t->lc[i * 2 + 1] = l[i] >> 4; }
	memcpy(t->ori, r.raw(64), 64);
	for (int a = 0; a < 16; a++) if (am >> a & 1) {
		Patch &q = t->a[a]; q.on = true; int b = r.g<int16_t>(); undelta(r.raw(8450), 65, tmp); q.h.resize(4225); for (int i = 0; i < 4225; i++) q.h[i] = b + tmp[i] * .02f;
		int nh = r.g<uint16_t>(); q.holes.resize(nh); for (int i = 0; i < nh; i++) q.holes[i] = r.g<uint16_t>();
	}
	int n = r.g<uint32_t>(); t->roads.resize(n);
	for (auto &p : t->roads) { p.cls = r.g<uint8_t>(); p.flags = r.g<uint8_t>(); p.lanes = r.g<uint8_t>(); p.mask = r.g<uint8_t>(); int m = r.g<uint16_t>(); p.hw = r.g<uint8_t>() * .1f; p.p.resize(m); p.f.resize(m);
		for (auto &v : p.p) { float x = r.g<int16_t>() / 8.f, y = r.g<int16_t>() / 8.f, h = r.g<int16_t>() / 20.f; v = Vector3(x, h, -y); } for (auto &f : p.f) f = r.g<uint8_t>(); }
	n = r.g<uint32_t>(); t->bld.resize(n);
	for (auto &b : t->bld) { b.type = r.g<uint8_t>(); b.seed = r.g<uint8_t>(); b.base = r.g<int16_t>() * .1f; b.h = r.g<uint16_t>() * .1f; int m = r.g<uint8_t>(); b.p.resize(m); for (auto &v : b.p) { float x = r.g<int16_t>() / 8.f; v = Vector2(x, r.g<int16_t>() / 8.f); } }
	n = r.g<uint32_t>(); t->spans.resize(n);
	for (auto &s : t->spans) { float q[6]; for (float &v : q) v = r.g<int16_t>(); s.a = Vector3(q[0] / 4, q[2] / 10, -q[1] / 4); s.b = Vector3(q[3] / 4, q[5] / 10, -q[4] / 4); }
	n = r.g<uint32_t>(); t->gh.assign(r.p, r.p + n * 2); r.p += n * 2;
	n = r.g<uint32_t>(); t->cars.resize(n);
	for (auto &c : t->cars) { float x = r.g<int16_t>() / 8.f, y = r.g<int16_t>() / 8.f, h = r.g<int16_t>() / 10.f; c.p = Vector3(x, h, -y); c.ang = r.g<uint8_t>() / 255.f * 6.2831853f; c.seed = r.g<uint8_t>(); }
	return t;
}
enum { F_MW = 1, F_LK = 2, F_TUN = 4, F_BR = 8, F_GR = 16, F_GL = 32 };
struct Route {
	int n = 0; float ds = 4; double x0 = 0, y0 = 0; std::vector<double> x, y, h; std::vector<float> v, own, opp, oh, cur, hd, roll; std::vector<uint8_t> nl, typ, fl, nbR, nbL, cls, lw; std::vector<double> T; // cumulative driving time
	bool load(const String &path) {
		PackedByteArray f = FileAccess::get_file_as_bytes(path); if (f.size() < 8) return false; Rd q{ f.ptr(), f.ptr() + f.size() }; uint32_t rn = q.g<uint32_t>(), zn = q.g<uint32_t>(); PackedByteArray raw = f.slice(8, 8 + zn).decompress(rn, 2); if (raw.size() != (int64_t)rn) return false;
		Rd r{ raw.ptr(), raw.ptr() + raw.size() }; r.g<uint32_t>(); n = r.g<uint32_t>(); ds = r.g<float>(); x0 = r.g<double>(); y0 = r.g<double>();
		auto dd = [&](std::vector<double> &o, double b) { const uint8_t *p = r.raw(n * 4); o.resize(n); int64_t d = 0, a = 0; for (int i = 0; i < n; i++) { d += (int32_t)(p[i] | p[i + n] << 8 | p[i + 2 * n] << 16 | (uint32_t)p[i + 3 * n] << 24); a += d; o[i] = b + a * 1e-4; } };
		dd(x, x0); dd(y, y0); dd(h, 0);
		auto s2 = [&](std::vector<float> &o, float k) { o.resize(n); for (int i = 0; i < n; i++) o[i] = r.g<int16_t>() * k; };
		s2(v, .001f); s2(own, .01f); s2(opp, .01f); s2(oh, .01f); auto u1 = [&](std::vector<uint8_t> &o) { o.assign(r.p, r.p + n); r.p += n; }; u1(nl); u1(typ); u1(fl); u1(nbR); u1(nbL); u1(cls); u1(lw);
		hd.resize(n); cur.resize(n); roll.resize(n);
		for (int i = 0; i < n; i++) { int a = std::max(0, i - 1), b = std::min(n - 1, i + 1); hd[i] = atan2(x[b] - x[a], y[b] - y[a]); } // heading clockwise from north
		for (int i = 0; i < n; i++) { int a = std::max(0, i - 2), b = std::min(n - 1, i + 2); float d = hd[b] - hd[a]; while (d > M_PI) d -= 2 * M_PI; while (d < -M_PI) d += 2 * M_PI; cur[i] = d / ((b - a) * ds); }
		std::vector<float> t(n); for (int i = 0; i < n; i++) { float k = (fl[i] & F_MW) ? std::max(-.06f, std::min(.06f, cur[i] * 55.f)) : std::max(-.03f, std::min(.03f, cur[i] * 6.f)); t[i] = k; }
		double acc = 0; const int W = 12; for (int i = -W; i < n; i++) { if (i + W < n) acc += t[i + W]; if (i - W - 1 >= 0) acc -= t[i - W - 1]; if (i >= 0) roll[i] = acc / (2 * W + 1); }
		T.resize(n); T[0] = 0; for (int i = 1; i < n; i++) T[i] = T[i - 1] + 2 * ds / std::max(.05f, v[i] + v[i - 1]);
		return true;
	}
	static double cr(double a, double b, double c, double d, double t) { return b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))); }
	// position, heading, pitch, roll at arclength s with lateral offset (right +)
	void pose(double s, double lat, double *o) const {
		double over = s < 0 ? s : std::max(0., s - (n - 1.001) * ds); double u = std::max(0., std::min(n - 1.001, s / ds)); int i = (int)u; double t = u - i; auto at = [&](const std::vector<double> &a, int k) { return a[std::max(0, std::min(n - 1, k))]; };
		// uniform cubic b-spline: C2, removes sample noise
		double b0 = (1 - t) * (1 - t) * (1 - t) / 6, b1 = (3 * t * t * t - 6 * t * t + 4) / 6, b2 = (-3 * t * t * t + 3 * t * t + 3 * t + 1) / 6, b3 = t * t * t / 6; double d0 = -(1 - t) * (1 - t) / 2, d1 = (3 * t * t - 4 * t) / 2, d2 = (-3 * t * t + 2 * t + 1) / 2, d3 = t * t / 2;
		auto ev = [&](const std::vector<double> &a) { return b0 * at(a, i - 1) + b1 * at(a, i) + b2 * at(a, i + 1) + b3 * at(a, i + 2); }; auto dv = [&](const std::vector<double> &a) { return (d0 * at(a, i - 1) + d1 * at(a, i) + d2 * at(a, i + 1) + d3 * at(a, i + 2)) / ds; };
		double X = ev(x), Y = ev(y), H = ev(h), dx = dv(x), dy = dv(y), dh = dv(h); double l = std::sqrt(dx * dx + dy * dy); if (l < 1e-6) { dx = sin(hd[i]); dy = cos(hd[i]); l = 1; }
		double hdg = atan2(dx, dy), r = roll[i] + (roll[std::min(n - 1, i + 1)] - roll[i]) * t; X += sin(hdg) * over; Y += cos(hdg) * over; o[0] = X + cos(hdg) * lat; o[1] = Y - sin(hdg) * lat; o[2] = H - lat * r; o[3] = hdg; o[4] = atan2(dh, l); o[5] = r;
	}
};
} // namespace kb
