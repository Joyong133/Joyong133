#pragma once
#include "data.h"
#include <godot_cpp/variant/packed_color_array.hpp>
namespace kb {
// Car-following traffic around the coach.  Coordinates: route station s and lateral offset (right positive).
struct Veh { double s = 0; float v = 0, k = 1, lat = 0, len = 4.6f; int lane = 0, type = 0; bool opp = false; uint32_t id = 0; float brake = 0, hold = 0; };
struct Traffic {
	std::vector<Veh> q; uint32_t seq = 1; double last = -1e9; float density = 1; 
	static float vlen(int t) { static const float L[6] = { 4.9f, 4.7f, 5.1f, 5.2f, 10.9f, 12.f }; return L[t]; }
	static int pick(uint32_t h, bool town) { float r = rf(h); if (town) return r < .5f ? 0 : r < .75f ? 1 : r < .86f ? 2 : r < .96f ? 3 : 5; return r < .38f ? 0 : r < .64f ? 1 : r < .73f ? 2 : r < .83f ? 3 : r < .95f ? 4 : 5; }
	static int at(const Route &R, double s) { return std::max(0, std::min(R.n - 1, (int)(s / R.ds))); }
	static float limit(const Route &R, int i) { bool mw = R.fl[i] & F_MW, lk = R.fl[i] & F_LK; float v = mw ? 29.f : (lk ? 13.f : (R.cls[i] <= 1 ? 21.f : 14.f)); return std::min(v, std::sqrt(3.2f / std::max(1e-4f, std::abs(R.cur[i])))); }
	static float lanelat(const Route &R, int i, int l, bool o) { float n = R.nl[i], w = R.lw[i] * .1f; return o ? R.opp[i] + (n * .5f - .5f - l) * w : R.own[i] + (l + .5f - n * .5f) * w; }
	static bool buslane(const Route &R, int i) { return (R.fl[i] & F_MW) && R.nl[i] >= 4 && i * R.ds < 63000; }
	bool free_(const Veh &a, int lane, double fwd, double back) const { for (auto &b : q) if (&b != &a && b.opp == a.opp && b.lane == lane) { double d = a.opp ? a.s - b.s : b.s - a.s; if (d > -back && d < fwd) return false; } return true; }
	bool spawn(const Route &R, double s, bool opp, const std::function<bool(int)> &skip, double bus, float blat) {
		int i = at(R, s); if (s < 40 || s > (R.n - 12) * R.ds || skip(i) || (opp && !R.typ[i]) || (R.fl[i] & F_LK)) return false; Veh a; a.id = seq++; uint32_t h = hsh(a.id * 2654435761u + (uint32_t)std::abs(s)); int nl = std::max(1, (int)R.nl[i]); a.opp = opp; a.s = s; a.type = pick(h, !(R.fl[i] & F_MW)); a.lane = hsh(h + 1) % nl; if (a.type >= 3 && a.type < 5) a.lane = nl - 1 - (nl > 2 ? hsh(h + 2) % 2 : 0); if (buslane(R, i) && a.lane == 0 && a.type != 5) { if (a.type == 2) {} else a.lane = 1 + hsh(h + 3) % (nl - 1); }
		a.len = vlen(a.type); a.k = a.type >= 4 ? .80f + .08f * rf(hsh(h + 4)) : (a.type == 3 ? .86f + .1f * rf(hsh(h + 4)) : .92f + .26f * rf(hsh(h + 4))); if (nl > 1 && a.lane == 0 && a.type < 3) a.k = std::max(a.k, 1.04f); a.v = limit(R, i) * a.k; a.lat = lanelat(R, i, a.lane, opp); if (!free_(a, a.lane, 26, 26)) return false; if (!opp && std::abs(s - bus) < 24 && std::abs(a.lat - blat) < 2.6f) return false; q.push_back(a); return true;
	}
	void step(const Route &R, float dt, double bus, float bv, float blat, float blat2, double stop, const std::function<bool(int)> &skip) {
		int ib = at(R, bus); const double F = 720, B = 320; if (std::abs(bus - last) > 400) { q.clear(); for (int k = 0; k < 90; k++) { uint32_t h = hsh(seq * 7919 + k); bool o = k & 1; spawn(R, bus - B + (F + B) * rf(h), o, skip, bus, blat); } } last = bus;
		int nl = std::max(1, (int)R.nl[ib]); bool mw = R.fl[ib] & F_MW; int want = (int)(density * (mw ? 7.5f : 5.f) * nl), wo = R.typ[ib] ? (int)(density * (mw ? 8.5f : 5.f) * nl) : 0; want = std::min(want, 34); wo = std::min(wo, 34); int c = 0, co = 0; for (auto &a : q) (a.opp ? co : c)++;
		uint32_t h = hsh(seq * 31 + (uint32_t)(bus * 8)); if (c < want) spawn(R, rf(h) < (bv > 24 ? .55f : .25f) ? bus + F - 5 : bus - B + 5, false, skip, bus, blat); if (co < wo) spawn(R, bus + F - 5 - 40 * rf(hsh(h)), true, skip, bus, blat);
		for (auto &a : q) {
			int i = at(R, a.s); int n = std::max(1, (int)R.nl[i]); float v0 = limit(R, i) * a.k; if (a.lane >= n) a.lane = n - 1; if (!a.opp && buslane(R, i) && a.lane == 0 && a.type != 5 && a.type != 2) a.lane = 1;
			double gap = 1e9; float lv = 0; for (auto &b : q) if (&b != &a && b.opp == a.opp && (b.lane == a.lane || std::abs(b.lat - a.lat) < 1.7f)) { double d = (a.opp ? a.s - b.s : b.s - a.s) - (a.len + b.len) * .5; if (d > -3 && d < gap && (a.opp ? a.s > b.s : b.s > a.s)) { gap = d; lv = b.v; } }
			float tl = lanelat(R, i, a.lane, a.opp); if (!a.opp) { double d = bus - a.s - (a.len + 11.5) * .5; bool ov = std::min(std::abs(a.lat - blat), std::abs(a.lat - blat2)) < 2.5f || std::abs(tl - blat2) < 1.8f; if (ov) { if (bus > a.s) { if (d < gap) { gap = std::max(d, .1); lv = bv; } } else { double g = a.s - bus - (a.len + 11.5) * .5; if (g < 70) { v0 = std::max(v0, bv + (g < 28 ? 3.f : .8f)); if (g < 14) a.v = std::max(a.v, bv + 1.2f); } } } if (stop > a.s && stop - a.s < 120) { double g = stop - a.s - a.len * .5; if (g < gap) { gap = std::max(g, .1); lv = 0; } } }
			float T = 1.35f, s0 = 2.6f, ac = a.type >= 4 ? .7f : 1.5f, b = 2.6f; float ss = s0 + a.v * T + a.v * (a.v - lv) / (2 * std::sqrt(ac * b)); float acc = ac * (1 - std::pow(a.v / std::max(1.f, v0), 4.f) - (gap < 200 ? std::pow(std::max(ss, s0) / std::max((float)gap, .5f), 2.f) : 0)); acc = std::max(-7.f, std::min(2.2f, acc)); a.brake += ((acc < -.8f ? 1.f : 0.f) - a.brake) * std::min(1.f, dt * 6); a.v = std::max(0.f, a.v + acc * dt); a.s += (a.opp ? -1 : 1) * a.v * dt;
			a.hold -= dt; if (a.hold < 0 && n > 1 && !(R.fl[i] & F_TUN) && a.type < 4) { a.hold = 1.5f + 3 * rf(hsh(a.id + (uint32_t)a.s)); int nx = -1; if (gap < 45 && lv < v0 - 2) nx = a.lane > 0 && !(buslane(R, i) && a.lane == 1) ? a.lane - 1 : (a.lane + 1 < n ? a.lane + 1 : -1); else if (a.lane == 0 && n > 1 && gap > 150 && a.k < 1.08f) nx = 1; if (nx >= 0 && free_(a, nx, 32, 24)) { float L = lanelat(R, i, nx, a.opp); if (a.opp || std::abs(a.s - bus) > 26 || std::abs(L - blat) > 2.8f) { a.lane = nx; a.hold = 7; } } }
			tl = lanelat(R, i, a.lane, a.opp); float dl = tl - a.lat, mx = std::max(.15f, std::min(1.25f, a.v * .06f)) * dt; if (std::abs(dl) > 6) a.lat = tl; else a.lat += std::max(-mx, std::min(mx, dl));
		}
		q.erase(std::remove_if(q.begin(), q.end(), [&](const Veh &a) { int i = at(R, a.s); return a.s < bus - B || a.s > bus + F || a.s < 20 || a.s > (R.n - 6) * R.ds || skip(i) || (a.opp && !R.typ[i]) || (!a.opp && (R.fl[i] & F_LK) && a.s > bus + 30 && a.s > bus + 200); }), q.end());
	}
};
} // namespace kb
