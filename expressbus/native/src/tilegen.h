#pragma once
#include "mesh.h"
namespace kb {
enum L { APT_F, APT_R, VILLA_B, VILLA_P, OFF_G, OFF_S, COMM, SHOP, FACT, HOUSE, SCHOOL, CONC, GALV, RGREEN, RGREY, RTILE, RMETAL, NOISE, VINYL, RETAIN, PLAIN, LAMP, REFL, BRICKP, DIGIT, TILEW, ASPH, WOOD, GRASSL, SOIL, GLASSD, SPARE };
struct FT_ { float w, h; int fl; };
static const FT_ FTAB[11] = { { 12, 11.2f, 4 }, { 12, 11.2f, 4 }, { 9, 8.7f, 3 }, { 9, 8.7f, 3 }, { 12, 14.8f, 4 }, { 12, 10.5f, 3 }, { 12, 10.5f, 3 }, { 16, 3.5f, 1 }, { 12, 6, 1 }, { 8, 3, 1 }, { 12, 10.8f, 3 } };
static inline Vector3 G3(const Vector2 &a, float h) { return Vector3(a.x, h, -a.y); }
static inline float cross2(Vector2 a, Vector2 b) { return a.x * b.y - a.y * b.x; }
static void earclip(const std::vector<Vector2> &p, std::vector<int> &o) {
	std::vector<int> v(p.size()); for (size_t i = 0; i < v.size(); i++) v[i] = i; int guard = 0;
	while (v.size() > 3 && guard++ < 200) { bool cut = false; int n = v.size(); for (int i = 0; i < n; i++) { Vector2 a = p[v[(i + n - 1) % n]], b = p[v[i]], c = p[v[(i + 1) % n]]; if (cross2(b - a, c - b) <= 1e-4f) continue; bool in = false; for (int k = 0; k < n && !in; k++) { if (k == i || k == (i + n - 1) % n || k == (i + 1) % n) continue; Vector2 q = p[v[k]]; if (cross2(b - a, q - a) > 0 && cross2(c - b, q - b) > 0 && cross2(a - c, q - c) > 0) in = true; } if (in) continue; o.push_back(v[(i + n - 1) % n]); o.push_back(v[i]); o.push_back(v[(i + 1) % n]); v.erase(v.begin() + i); cut = true; break; } if (!cut) break; }
	for (size_t i = 1; i + 1 < v.size(); i++) { o.push_back(v[0]); o.push_back(v[i]); o.push_back(v[i + 1]); }
}
static void building(MB &m, const Bld &b, float ground, bool near_) {
	const auto &p = b.p; int n = p.size(); if (n < 3) return; uint32_t s = hsh(b.seed * 7919u + (uint32_t)(p[0].x * 8) * 31u + (uint32_t)(p[0].y * 8)); float r0 = rf(s), r1 = rf(hsh(s + 1)), r2 = rf(hsh(s + 2));
	float g = std::min(ground, b.base), top = b.base + b.h, bot = g - 2.5f; float area = 0, best = 0; int bi = 0; Vector2 cen; for (int i = 0; i < n; i++) { Vector2 e = p[(i + 1) % n] - p[i]; area += cross2(p[i], p[(i + 1) % n]) * .5f; cen += p[i]; if (e.length() > best) { best = e.length(); bi = i; } } cen /= n; Vector2 ax = (p[(bi + 1) % n] - p[bi]).normalized(), ay(-ax.y, ax.x);
	int front = PLAIN, side = PLAIN; Color tint(1, 1, 1); int t = b.type; float FH = 3; bool pitched = false, shop = false; Color rc(1, 1, 1); int rl = RGREY;
	static const Color AP[6] = { Color(1, .98f, .93f), Color(.96f, .95f, .92f), Color(1, .95f, .86f), Color(.90f, .92f, .95f), Color(.97f, .92f, .88f), Color(.88f, .87f, .84f) };
	static const Color RF[7] = { Color(.10f, .22f, .42f), Color(.45f, .15f, .08f), Color(.20f, .20f, .22f), Color(.30f, .13f, .09f), Color(.08f, .25f, .17f), Color(.33f, .32f, .30f), Color(.12f, .30f, .48f) };
	switch (t) {
		case 0: front = APT_F; side = PLAIN; tint = AP[(int)(rf(hsh((int)(cen.x / 300) * 31 + (int)(cen.y / 300))) * 6) % 6]; rl = r0 < .5 ? RGREEN : RGREY; break;
		case 1: case 9: front = side = HOUSE; pitched = area < 260; tint = Color(.9f + .1f * r0, .88f + .1f * r1, .82f + .14f * r2); rc = RF[(int)(r1 * 7) % 7]; rl = r2 < .55 ? RTILE : RMETAL; break;
		case 2: front = side = r0 < .55 ? VILLA_B : VILLA_P; tint = r0 < .55 ? Color(.85f + .15f * r1, .8f + .15f * r1, .8f) : Color(.95f, .92f - .1f * r1, .86f - .12f * r1); rl = r2 < .72 ? RGREEN : RGREY; shop = r1 > .8; break;
		case 3: front = side = r0 < .5 ? OFF_G : OFF_S; tint = Color(.85f + .15f * r1, .88f + .12f * r1, .92f); shop = r2 < .5; break;
		case 4: front = side = r0 < .7 ? COMM : OFF_S; tint = Color(.8f + .2f * r1, .8f + .16f * r2, .78f + .16f * r2); rl = r2 < .5 ? RGREEN : RGREY; shop = true; break;
		case 5: if (b.h > 15) { front = side = r0 < .5 ? OFF_S : (r0 < .8 ? COMM : OFF_G); tint = Color(.88f + .1f * r1, .88f + .08f * r1, .86f + .08f * r2); shop = r2 < .6; break; } front = side = FACT; tint = r0 < .5 ? Color(.93f, .94f, .95f) : (r0 < .7 ? Color(.72f, .80f, .88f) : Color(.88f, .85f, .76f)); pitched = n <= 6 && area < 4000; rc = r1 < .4 ? Color(.14f, .28f, .46f) : (r1 < .7 ? Color(.55f, .57f, .58f) : Color(.16f, .34f, .28f)); rl = RMETAL; break;
		case 6: front = side = SCHOOL; tint = Color(1, .95f - .1f * r0, .86f - .1f * r0); rl = RGREEN; break;
		case 7: front = side = VINYL; pitched = true; rc = Color(.9f, .93f, .95f); rl = VINYL; break;
		case 8: { // canopy
			for (int k = 0; k < n; k++) { Vector2 a = p[k], c = p[(k + 1) % n]; Vector3 nn(c.y - a.y, 0, c.x - a.x); nn = nn.normalized(); float l = (c - a).length(); m.quadn(G3(a, top - .9f), G3(c, top - .9f), G3(c, top), G3(a, top), nn, Vector2(0, 0), Vector2(l / 4, 0), Vector2(l / 4, .25f), Vector2(0, .25f), lay(PLAIN, .85f, .88f, .92f)); if (near_) m.box(G3(a + (cen - a) * .12f, bot), Vector3(.35f, 0, 0), Vector3(0, top - .9f - bot, 0), Vector3(0, 0, .35f), lay(PLAIN, .8f, .8f, .8f), 51); }
			std::vector<int> o; earclip(p, o); for (int f = 0; f < 2; f++) { int i0 = m.p.size(); for (auto &q : p) m.add(G3(q, f ? top - .9f : top), Vector3(0, f ? -1 : 1, 0), q / 4, lay(f ? PLAIN : RMETAL, .8f, .82f, .85f)); for (size_t k = 0; k + 2 < o.size(); k += 3) if (f) m.tri(i0 + o[k], i0 + o[k + 1], i0 + o[k + 2]); else m.tri(i0 + o[k], i0 + o[k + 2], i0 + o[k + 1]); }
			return; }
	}
	float eave = top; if (pitched) eave = b.base + std::max(2.4f, b.h * (t == 5 ? .82f : .72f));
	int nfl = std::max(1, (int)roundf(b.h / (front < 11 ? FTAB[front].h / FTAB[front].fl : 3.f))); FH = b.h / nfl;
	float shopH = shop && nfl > 1 ? FH * 1.1f : 0;
	for (int k = 0; k < n; k++) {
		Vector2 a = p[k], c = p[(k + 1) % n]; float l = (c - a).length(); if (l < .3f) continue; Vector3 nn(c.y - a.y, 0, c.x - a.x); nn = nn.normalized(); int ly = front; Color tc = tint;
		if (t == 0) { float al = std::abs((c - a).normalized().dot(ax)); if (al > .8f && l > 9) ly = (nn.z * 1.f + nn.x * .3f) > 0 ? APT_F : APT_R; else ly = l > 13 ? APT_R : PLAIN; }
		float w0 = bot, w1 = eave; 
		if (ly < 11) { const FT_ &f = FTAB[ly]; float nu = std::max(.25f, roundf(l / f.w * 4) / 4); float u0 = floorf(rf(hsh(s + k)) * 4) / 4; float vb = b.base + shopH; float vh = (w1 - vb) / FH / f.fl; if (ly == FACT || ly == HOUSE) vh = std::max(1.f, roundf((w1 - vb) / f.h)); if (l < f.w * .3f) { ly = PLAIN; }
			if (ly != PLAIN) { m.quadn(G3(a, vb), G3(c, vb), G3(c, w1), G3(a, w1), nn, Vector2(u0, 0), Vector2(u0 + nu, 0), Vector2(u0 + nu, -vh), Vector2(u0, -vh), layc(ly, tc)); w1 = vb; if (shopH > 0) { float su = std::max(.25f, roundf(l / 16 * 4) / 4); m.quadn(G3(a, b.base), G3(c, b.base), G3(c, vb), G3(a, vb), nn, Vector2(u0, 0), Vector2(u0 + su, 0), Vector2(u0 + su, -1), Vector2(u0, -1), lay(SHOP)); w1 = b.base; } } }
		m.quadn(G3(a, w0), G3(c, w0), G3(c, w1), G3(a, w1), nn, Vector2(0, 0), Vector2(l / 4, 0), Vector2(l / 4, -(w1 - w0) / 4), Vector2(0, -(w1 - w0) / 4), ly == PLAIN ? layc(PLAIN, tc) : lay(CONC, .8f, .78f, .75f));
		if (t == 0 && ly == PLAIN && l > 7 && l < 22 && b.h > 18) { // building number and stripe on the gable end
			int no = 101 + b.seed % 24; float dw = std::min(2.2f, l / 5), dh = dw * 1.5f; Vector2 d = (c - a) / l, o = a + d * (l / 2 - dw * 1.5f) + Vector2(nn.x, -nn.z) * .05f; float y = b.base + b.h - 9; int dg[3] = { no / 100, no / 10 % 10, no % 10 };
			for (int q = 0; q < 3; q++) { Vector2 q0 = o + d * (q * dw), q1 = q0 + d * dw; float u = (dg[q] % 5) / 5.f, v = (dg[q] / 5) * .5f; m.quadn(G3(q0, y), G3(q1, y), G3(q1, y + dh), G3(q0, y + dh), nn, Vector2(u, v + .5f), Vector2(u + .2f, v + .5f), Vector2(u + .2f, v), Vector2(u, v), layc(DIGIT, tint)); }
			Color band[4] = { Color(.25f, .45f, .55f), Color(.75f, .42f, .2f), Color(.35f, .5f, .3f), Color(.5f, .35f, .3f) }; Vector2 e = Vector2(nn.x, -nn.z) * .04f; m.quadn(G3(a + e, b.base), G3(a + d * (l * .16f) + e, b.base), G3(a + d * (l * .16f) + e, top), G3(a + e, top), nn, Vector2(0, 0), Vector2(.4f, 0), Vector2(.4f, -b.h / 4), Vector2(0, -b.h / 4), layc(PLAIN, band[(int)(rf(hsh((int)(cen.x / 300) * 17 + (int)(cen.y / 300) + 5)) * 4) % 4])); }
	}
	if (pitched) {
		float lo = 1e9, hi = -1e9, l2 = 1e9, h2 = -1e9; for (auto &q : p) { float u = q.dot(ax), v = q.dot(ay); lo = std::min(lo, u); hi = std::max(hi, u); l2 = std::min(l2, v); h2 = std::max(h2, v); } float ov = t == 5 ? .2f : (t == 7 ? 0.f : .55f); lo -= ov; hi += ov; l2 -= ov; h2 += ov; float mid = (l2 + h2) / 2, hw = (h2 - l2) / 2; bool hip = t != 5 && t != 7 && r2 > .4f && (hi - lo) > hw * 2.2f; float in = hip ? hw * .9f : 0; float ey = eave - ov * .4f;
		auto W = [&](float u, float v, float h) { return G3(ax * u + ay * v, h); }; Color K = layc(rl, rc); float rs = hypotf(hw, top - ey);
		for (int sd = -1; sd <= 1; sd += 2) { Vector3 A = W(lo, mid + sd * hw, ey), B = W(hi, mid + sd * hw, ey), C = W(hi - in, mid, top), D = W(lo + in, mid, top); Vector3 nn = (B - A).cross(C - A).normalized(); if (nn.y < 0) nn = -nn; m.quadn(A, B, C, D, nn, Vector2(lo, 0) / 4, Vector2(hi, 0) / 4, Vector2((hi - in) / 4, rs / 4), Vector2((lo + in) / 4, rs / 4), K);
			float ue = sd < 0 ? lo : hi, ur = sd < 0 ? lo + in : hi - in; Vector3 E1 = W(ue, l2, ey), E2 = W(ue, h2, ey), E3 = W(ur, mid, top); Vector3 n2 = (E2 - E1).cross(E3 - E1).normalized(); Vector3 outw = W(ue, mid, 0) - W((lo + hi) / 2, mid, 0); if (n2.dot(outw) < 0) n2 = -n2; m.quadn(E1, E2, E3, E3, n2, Vector2(l2, 0) / 4, Vector2(h2, 0) / 4, Vector2(mid / 4, rs / 4), Vector2(mid / 4, rs / 4), hip ? K : layc(t == 5 ? FACT : PLAIN, tint)); }
		return;
	}
	std::vector<int> o; earclip(p, o); int i0 = m.p.size(); Color K = layc(rl, rl == RGREEN ? Color(.85f + .3f * r1, 1, .9f) : Color(1, 1, 1)); for (auto &q : p) m.add(G3(q, top), Vector3(0, 1, 0), q / 4, K); for (size_t k = 0; k + 2 < o.size(); k += 3) m.tri(i0 + o[k], i0 + o[k + 2], i0 + o[k + 1]);
	// parapet cap, stair house, water tank
	if (area > 70 && t != 5) { float bw = t == 0 ? 7 : 3.2f, bd = t == 0 ? 5.5f : 3, bh = t == 0 ? 5 : 2.6f; int nb = t == 0 ? std::max(1, (int)(best / 24)) : 1; for (int k = 0; k < nb; k++) { Vector2 q = cen + ax * ((k - (nb - 1) * .5f) * 24 + (nb == 1 ? (r1 - .5f) * best * .3f : 0)) - ax * bw / 2 - ay * bd / 2; m.box(G3(q, top), Vector3(ax.x, 0, -ax.y) * bw, Vector3(0, bh, 0), Vector3(ay.x, 0, -ay.y) * bd, layc(PLAIN, tint), 55); }
		if (near_ && t != 0 && r2 > .35f) { Vector2 q = cen + ax * (best * .22f) + ay * .8f; Color tk = r1 < .5 ? Color(.75f, .6f, .1f) : Color(.12f, .3f, .55f); m.box(G3(q, top + .4f), Vector3(1.7f, 0, 0), Vector3(0, 1.5f, 0), Vector3(0, 0, 1.7f), layc(PLAIN, tk), 55); } }
}
struct TreeMB { std::vector<Vector3> p; std::vector<Vector2> a, b; std::vector<Color> c; 
	void add(Vector3 q, float h, float sp, float seed, Color k) { for (int i = 0; i < 4; i++) { p.push_back(q); a.push_back(Vector2(h, sp)); b.push_back(Vector2((i == 1 || i == 2) ? 1 : 0, i >= 2 ? 1 : 0)); c.push_back(Color(k.r, k.g, k.b, seed)); } }
	Ref<ArrayMesh> bake() const { Ref<ArrayMesh> m; if (p.empty()) return m; m.instantiate(); int N = p.size(); Array A; A.resize(Mesh::ARRAY_MAX); PackedVector3Array P; P.resize(N); memcpy((void *)P.ptrw(), p.data(), N * sizeof(Vector3)); PackedVector2Array U, V; U.resize(N); V.resize(N); memcpy((void *)U.ptrw(), a.data(), N * 8); memcpy((void *)V.ptrw(), b.data(), N * 8); PackedColorArray C; C.resize(N); memcpy((void *)C.ptrw(), c.data(), N * sizeof(Color)); PackedInt32Array I; I.resize(N / 4 * 6); int *w = I.ptrw(); for (int i = 0; i < N / 4; i++) { int o = i * 4; w[0] = o; w[1] = o + 2; w[2] = o + 1; w[3] = o; w[4] = o + 3; w[5] = o + 2; w += 6; } A[Mesh::ARRAY_VERTEX] = P; A[Mesh::ARRAY_TEX_UV] = U; A[Mesh::ARRAY_TEX_UV2] = V; A[Mesh::ARRAY_COLOR] = C; A[Mesh::ARRAY_INDEX] = I; m->add_surface_from_arrays(Mesh::PRIMITIVE_TRIANGLES, A); AABB bb = m->get_aabb(); bb = bb.grow(12); bb.size.y += 14; m->set_custom_aabb(bb); return m; }
};
// 4 m road clearance mask so that vegetation never grows on carriageways
static std::vector<uint8_t> roadmask(const Tile &t) {
	std::vector<uint8_t> m(512 * 512, 0); for (const Piece &q : t.roads) { float r = q.hw + (q.cls <= 1 ? 3.4f : 1.8f); for (size_t i = 0; i + 1 < q.p.size(); i++) { Vector3 a = q.p[i], d = q.p[i + 1] - a; int n = std::max(1, (int)(d.length() / 3)); for (int k = 0; k <= n; k++) { Vector3 c = a + d * (k / (float)n); int x0 = (int)std::floor((c.x - r) / 4), x1 = (int)std::floor((c.x + r) / 4), y0 = (int)std::floor((-c.z - r) / 4), y1 = (int)std::floor((-c.z + r) / 4); for (int y = std::max(0, y0); y <= std::min(511, y1); y++) for (int x = std::max(0, x0); x <= std::min(511, x1); x++) m[y * 512 + x] = 1; } } }
	return m;
}
// species: 0-3 broadleaf, 4-6 pine, 7 shrub
static void trees(const Tile &t, int pi, TreeMB out[3], const std::vector<uint8_t> &rm) {
	int I = pi % 4, J = pi / 4; for (int j = 0; j < 64; j++) for (int i = 0; i < 64; i++) {
		int gx = I * 64 + i, gy = J * 64 + j, c = t.lc[gy * 256 + gx]; uint32_t h = hsh2(t.ix * 256 + gx, t.iy * 256 + gy, 5); float r = rf(h), p = 0; if (c == 1) p = .97f; else if (c == 2) p = .5f; else if (c == 3) p = .07f; else if (c == 9) p = .05f; else if (c == 5) p = .07f; else if (c == 4) p = .004f; else if (c == 6) p = .02f; if (r > p) continue;
		float jx = rf(hsh(h + 1)), jy = rf(hsh(h + 2)), r3 = rf(hsh(h + 3)), r4 = rf(hsh(h + 4)); float x = (gx + .12f + .76f * jx) * 8, y = (gy + .12f + .76f * jy) * 8; if (rm[std::min(511, (int)(y / 4)) * 512 + std::min(511, (int)(x / 4))]) continue; float stand = rf(hsh2((t.ix * 256 + gx) / 14, (t.iy * 256 + gy) / 14, 9)); bool pine = c == 1 ? (r3 < (stand < .42f ? .82f : .14f)) : r3 < .25f; float sp = pine ? 4 + floorf(r4 * 2.99f) : floorf(r4 * 3.99f); float H = c == 1 ? 9 + 7 * rf(hsh(h + 5)) : (c == 9 ? 2.2f + 4 * rf(hsh(h + 5)) : 5 + 5 * rf(hsh(h + 5))); if (c == 9 || c == 2) { if (r4 < .65f) { sp = 7; H = 1.6f + 1.6f * r3; } }
		float v = .82f + .36f * rf(hsh(h + 6)), w = rf(hsh(h + 7)); Color k(v * (.92f + .16f * w), v, v * (.9f + .1f * (1 - w))); float hh = t.height(x, y) - .25f; int b = rf(hsh(h + 8)) < .28f ? 0 : (rf(hsh(h + 9)) < .4f ? 1 : 2); if (c != 1) b = std::min(b, 1); out[b].add(Vector3(x, hh, -y), H, sp, rf(hsh(h + 10)), k * .7f); if (c == 1) for (int z = 0; z < 2; z++) { float x2 = (gx + rf(hsh(h + 20 + z))) * 8, y2 = (gy + rf(hsh(h + 30 + z))) * 8; if (rm[std::min(511, (int)(y2 / 4)) * 512 + std::min(511, (int)(x2 / 4))]) continue; float q = rf(hsh(h + 40 + z)); out[2].add(Vector3(x2, t.height(x2, y2) - .3f, -y2), 2.2f + 3.6f * q, q < .45f ? 7.f : floorf(rf(hsh(h + 50 + z)) * 3.99f), rf(hsh(h + 60 + z)), k * .62f); }
	}
	// weeds and low shrubs on the verges: 4 m cells bordering a road
	for (int j = 0; j < 128; j++) for (int i = 0; i < 128; i++) {
		int cx = I * 128 + i, cy = J * 128 + j; if (rm[cy * 512 + cx]) continue; bool nr = false; for (int d = 1; d <= 3 && !nr; d++) nr = (cx >= d && rm[cy * 512 + cx - d]) || (cx + d < 512 && rm[cy * 512 + cx + d]) || (cy >= d && rm[(cy - d) * 512 + cx]) || (cy + d < 512 && rm[(cy + d) * 512 + cx]); if (!nr) continue;
		int c = t.lc[(cy / 2) * 256 + cx / 2]; if (c == 5 || c == 7 || c == 0 || c == 11) continue; uint32_t h = hsh2(t.ix * 512 + cx, t.iy * 512 + cy, 77); int n = rf(h) < .30f ? 2 : (rf(h) < .62f ? 1 : 0);
		for (int k = 0; k < n; k++) { uint32_t g = hsh(h + 11 * k + 1); float x = (cx + rf(g)) * 4, y = (cy + rf(hsh(g + 1))) * 4, q = rf(hsh(g + 2)), v = .85f + .4f * rf(hsh(g + 3)); out[2].add(Vector3(x, t.height(x, y) - .12f, -y), .55f + 1.25f * q * q, 7.f, rf(hsh(g + 4)), Color(v * 1.08f, v, v * .85f) * .62f); }
	}
}
static void greenhouse(MB &m, const Tile &t, int gx, int gy) {
	float cx = gx * 32 + 16, cy = gy * 32 + 16, th = t.ori[(gy / 8) * 8 + gx / 8] / 255.f * 3.14159265f; Vector2 u(cosf(th), sinf(th)), w(-u.y, u.x); if (t.code(cx, cy) == 9) return;
	for (int k = -1; k <= 1; k++) { Vector2 c = Vector2(cx, cy) + w * (k * 9.4f); float g = t.height(c.x, c.y) - .1f; const int S = 7; float R = 3.6f, H = 2.9f, Lh = 15.2f; int i0 = m.p.size(); Color K = lay(VINYL, .92f, .95f, .97f);
		for (int s = 0; s <= S; s++) { float a = 3.14159265f * s / S, x = -cosf(a) * R, y = powf(sinf(a), .7f) * H; Vector3 nn = Vector3(w.x * -cosf(a), sinf(a) * 1.1f, -w.y * -cosf(a)).normalized(); for (int e = -1; e <= 1; e += 2) m.add(G3(c + w * x + u * (e * Lh), g + y), nn, Vector2((e + 1) * Lh / 4, s * 1.4f / 4), K); }
		for (int s = 0; s < S; s++) { int a = i0 + s * 2; m.quad(a, a + 2, a + 3, a + 1); }
		for (int e = -1; e <= 1; e += 2) { Vector3 nn(u.x * e, 0, -u.y * e); int c0 = m.add(G3(c + u * (e * Lh), g), nn, Vector2(0, 0), K), pr = -1; for (int s = 0; s <= S; s++) { float a = 3.14159265f * s / S; int q = m.add(G3(c + w * (-cosf(a) * R) + u * (e * Lh), g + powf(sinf(a), .7f) * H), nn, Vector2(-cosf(a), sinf(a)), K); if (s) { if (e > 0) m.tri(c0, q, pr); else m.tri(c0, pr, q); } pr = q; } } }
}
static void pylon(MB &m, Vector3 o, Vector3 dir, float H) {
	Vector3 f = Vector3(dir.x, 0, dir.z).normalized(), r(-f.z, 0, f.x), up(0, 1, 0); Color K = lay(GALV, .75f, .77f, .8f); auto bar = [&](Vector3 a, Vector3 b, float w) { Vector3 d = b - a; Vector3 s = d.cross(up).length() < .1f ? r : d.cross(up).normalized(); Vector3 q = d.cross(s).normalized(); m.box(a - s * w / 2 - q * w / 2, s * w, d, q * w, K, 51); };
	float bw = 4.2f, tw = .8f; auto P = [&](int c, float t) { float w = bw + (tw - bw) * std::min(1.f, t * 1.25f); return o + up * (H * t) + r * ((c & 1) ? w : -w) + f * ((c & 2) ? w : -w); };
	for (int c = 0; c < 4; c++) { bar(P(c, 0) - up * 2, P(c, .4f), .28f); bar(P(c, .4f), P(c, .8f), .22f); bar(P(c, .8f), P(c, 1), .16f); }
	float lv[6] = { .05f, .2f, .35f, .5f, .65f, .8f }; int pr[4][2] = { { 0, 1 }, { 1, 3 }, { 3, 2 }, { 2, 0 } }; for (int l = 0; l < 5; l++) for (auto &q : pr) { bar(P(q[0], lv[l]), P(q[1], lv[l + 1]), .11f); bar(P(q[1], lv[l]), P(q[0], lv[l + 1]), .11f); }
	for (int a = 0; a < 3; a++) { float t = .66f + a * .13f, w = 7.5f - a * .8f; bar(o + up * (H * t) - r * w, o + up * (H * t + 1.1f), .16f); bar(o + up * (H * t) + r * w, o + up * (H * t + 1.1f), .16f); bar(o + up * (H * t) - r * w, o + up * (H * t) + r * w, .18f); }
}
static void wires(MB &m, const Span &s, float H) {
	Vector3 d = s.b - s.a; Vector3 f = Vector3(d.x, 0, d.z).normalized(), r(-f.z, 0, f.x); float L = Vector3(d.x, 0, d.z).length(), sag = std::min(14.f, L * L / 9000.f); m.has2 = true;
	for (int a = 0; a < 3; a++) for (int e = -1; e <= 1; e += 2) { float w = 7.5f - a * .8f; Vector3 A = s.a + Vector3(0, H * (.66f + a * .13f) - 2, 0) + r * (w * e), B = s.b + Vector3(0, H * (.66f + a * .13f) - 2, 0) + r * (w * e); int pr = -1; const int S = 10; for (int k = 0; k <= S; k++) { float t = k / (float)S; Vector3 p = A.lerp(B, t); p.y -= 4 * sag * t * (1 - t); Vector3 dr = (B - A) / L; dr.y -= 4 * sag * (1 - 2 * t) / L; int i = m.add(p, dr.normalized(), Vector2(t, 0), Color(.1f, .1f, .1f), Vector2(-1, 0)); m.add(p, dr.normalized(), Vector2(t, 1), Color(.1f, .1f, .1f), Vector2(1, 0)); if (k) m.quad(pr, pr + 1, i + 1, i); pr = i; } }
}
// terrain grid for one 512 m patch, step in 8 m cells
static void terrain(MB &m, const Tile &t, int pi, int st) {
	int I = pi % 4, J = pi / 4, N = 64 / st; float s = 8.f * st, x0 = I * 512, y0 = J * 512; const Patch &q = t.a[pi]; std::vector<uint8_t> hole; if (q.on && !q.holes.empty()) { hole.assign(N * N, 0); for (uint16_t h : q.holes) hole[(h / 64 / st) * N + (h % 64) / st] = 1; }
	auto H = [&](float x, float y) { return t.height(std::min(2047.99f, std::max(0.f, x)), std::min(2047.99f, std::max(0.f, y))); }; int b = m.p.size();
	auto hh = [&](int i, int j) { return q.on ? q.h[j * st * 65 + i * st] : t.h32[(J * 16 + j * st / 4) * 65 + I * 16 + i * st / 4]; };
	for (int j = 0; j <= N; j++) for (int i = 0; i <= N; i++) { float x = x0 + i * s, y = y0 + j * s, e = std::max(8.f, s * .75f); Vector3 nn(H(x - e, y) - H(x + e, y), 2 * e, -(H(x, y - e) - H(x, y + e))); if (x < e || x > 2048 - e) nn.x *= 2; if (y < e || y > 2048 - e) nn.z *= 2; m.add(Vector3(x, hh(i, j), -y), nn.normalized(), Vector2(x / 2048, 1 - y / 2048), Color(1, 1, 1)); }
	for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) { if (!hole.empty() && hole[j * N + i]) continue; int a = b + j * (N + 1) + i; m.tri(a, a + N + 1, a + 1); m.tri(a + 1, a + N + 1, a + N + 2); }
	float dp = 3 + s * .35f; auto sk = [&](int a0, int a1) { int c = m.p.size(); m.add(m.p[a0] - Vector3(0, dp, 0), m.n[a0], m.uv[a0], Color(1, 1, 1)); m.add(m.p[a1] - Vector3(0, dp, 0), m.n[a1], m.uv[a1], Color(1, 1, 1)); m.quad(a0, a1, c + 1, c); };
	for (int k = 0; k < N; k++) { sk(b + k, b + k + 1); sk(b + N * (N + 1) + k + 1, b + N * (N + 1) + k); sk(b + (k + 1) * (N + 1), b + k * (N + 1)); sk(b + k * (N + 1) + N, b + (k + 1) * (N + 1) + N); }
}
// 65x65 grid split in 4x4 patches with patch id in uv2
static void fargrid(MB &m, const std::vector<float> &h, float cell) {
	m.has2 = true; float S = cell * 64; for (int J = 0; J < 4; J++) for (int I = 0; I < 4; I++) { int b = m.p.size(); Vector2 id(J * 4 + I + .5f, 0); for (int j = 0; j <= 16; j++) for (int i = 0; i <= 16; i++) { int gx = I * 16 + i, gy = J * 16 + j; auto H = [&](int a, int c) { return h[std::min(64, std::max(0, c)) * 65 + std::min(64, std::max(0, a))]; }; Vector3 nn((H(gx - 1, gy) - H(gx + 1, gy)) * ((gx == 0 || gx == 64) ? 2 : 1), 2 * cell, -(H(gx, gy - 1) - H(gx, gy + 1)) * ((gy == 0 || gy == 64) ? 2 : 1)); m.add(Vector3(gx * cell, H(gx, gy), -gy * cell), nn.normalized(), Vector2(gx / 64.f, 1 - gy / 64.f), Color(1, 1, 1), id); }
		for (int j = 0; j < 16; j++) for (int i = 0; i < 16; i++) { int a = b + j * 17 + i; m.tri(a, a + 17, a + 1); m.tri(a + 1, a + 17, a + 18); }
		float dp = cell * .4f; auto sk = [&](int a0, int a1) { int c = m.p.size(); m.add(m.p[a0] - Vector3(0, dp, 0), m.n[a0], m.uv[a0], Color(1, 1, 1), id); m.add(m.p[a1] - Vector3(0, dp, 0), m.n[a1], m.uv[a1], Color(1, 1, 1), id); m.quad(a0, a1, c + 1, c); }; for (int k = 0; k < 16; k++) { sk(b + k, b + k + 1); sk(b + 16 * 17 + k + 1, b + 16 * 17 + k); sk(b + (k + 1) * 17, b + k * 17); sk(b + k * 17 + 16, b + (k + 1) * 17 + 16); } }
}
// road marking types carried in uv2.y (integer) with uv2.x = half width of travelled way
enum RT_ { R_EXP, R_TWO, R_RAMP, R_MINOR, R_BUS, R_VERGE, R_OPP, R_SHOULD };
static void glow(MB &m, Vector3 c, float size, Color k) { m.has2 = true; int i = m.add(c, Vector3(0, 1, 0), Vector2(0, 0), k, Vector2(size, 0)); m.add(c, Vector3(0, 1, 0), Vector2(1, 0), k, Vector2(size, 0)); m.add(c, Vector3(0, 1, 0), Vector2(1, 1), k, Vector2(size, 0)); m.add(c, Vector3(0, 1, 0), Vector2(0, 1), k, Vector2(size, 0)); m.quad(i, i + 1, i + 2, i + 3); }
static bool tnl(const Piece &p) { for (auto f : p.f) if (f & 2) return true; return false; }
static void roads(MB &m, MB &st, MB &gl, const Tile &t, int pi, int bit) {
	m.has2 = true; for (const Piece &p : t.roads) {
		if (p.mask & bit) continue; int n = p.p.size(); Vector3 mid = p.p[n / 2]; int I = std::min(3, std::max(0, (int)(mid.x / 512))), J = std::min(3, std::max(0, (int)(-mid.z / 512))); if (J * 4 + I != pi) continue;
		bool lk = p.flags & 2, ow = p.flags & 1; int ty = lk ? R_RAMP : (p.cls <= 1 && ow ? R_EXP : (p.cls <= 4 ? (ow ? R_EXP : R_TWO) : R_MINOR)); float tw = ty == R_MINOR ? p.hw : p.hw - (p.cls <= 1 ? 1.6f : .5f); float lift = .02f - p.cls * .006f - (lk ? .05f : 0); float s = 0, lastpier = -30; int pr = -1; bool town = false; if (p.cls >= 1 && p.cls <= 7 && !tnl(p)) { int cd = t.code(mid.x, -mid.z); town = cd == 5 || cd >= 10; } float lastlamp = -100; int side = 1; Color K((float)(hsh2(p.p[0].x, p.p[0].z) % 16) / 16.f, town ? 1.f : 0.f, 0, 0);
		for (int i = 0; i < n; i++) { Vector3 c = p.p[i], d = p.p[std::min(n - 1, i + 1)] - p.p[std::max(0, i - 1)]; d.y = 0; if (d.length_squared() < 1e-4f) d = Vector3(1, 0, 0); d = d.normalized(); Vector3 r(-d.z, 0, d.x); if (i) s += (c - p.p[i - 1]).length(); c.y += lift; float hw = p.hw; bool br = p.f[i] & 1, tn = p.f[i] & 2; Vector2 u2(tw, ty);
			int a = m.add(c - r * (hw + 1.1f) - Vector3(0, br ? .02f : .75f, 0), Vector3(0, 1, 0), Vector2(-hw - 1.1f, s), K, Vector2(tw, R_VERGE)); m.add(c - r * hw, Vector3(0, 1, 0), Vector2(-hw, s), K, Vector2(tw, R_VERGE)); m.add(c - r * hw, Vector3(0, 1, 0), Vector2(-hw, s), K, u2); m.add(c + r * hw, Vector3(0, 1, 0), Vector2(hw, s), K, u2); m.add(c + r * hw, Vector3(0, 1, 0), Vector2(hw, s), K, Vector2(tw, R_VERGE)); m.add(c + r * (hw + 1.1f) - Vector3(0, br ? .02f : .75f, 0), Vector3(0, 1, 0), Vector2(hw + 1.1f, s), K, Vector2(tw, R_VERGE));
			if (pr >= 0 && !(tn && (p.f[i - 1] & 2))) { for (int q = 0; q < 6; q += 2) m.quad(pr + q, a + q, a + q + 1, pr + q + 1);
				if (br && (p.f[i - 1] & 1)) { Vector3 o = p.p[i - 1]; Vector3 e = p.p[i] - o; float w = hw + .5f; Color cc = lay(CONC, .92f, .91f, .88f); float dp = p.cls <= 4 ? 1.6f : .9f; Vector3 od = p.p[std::min(n - 1, i)] - p.p[std::max(0, i - 2)]; od.y = 0; Vector3 ro = od.length_squared() > .01f ? Vector3(-od.normalized().z, 0, od.normalized().x) : r;
					for (int sd = -1; sd <= 1; sd += 2) { Vector3 A = o + ro * (w * sd), B = p.p[i] + r * (w * sd); Vector3 nn = r * sd; float l = e.length(); st.quadn(A - Vector3(0, dp, 0), B - Vector3(0, dp, 0), B + Vector3(0, 1, 0), A + Vector3(0, 1, 0), nn, Vector2(s - l, 0) / 4, Vector2(s, 0) / 4, Vector2(s / 4, (dp + 1) / 4), Vector2((s - l) / 4, (dp + 1) / 4), cc); Vector3 A2 = A - ro * (.25f * sd), B2 = B - r * (.25f * sd); st.quadn(A2, B2, B2 + Vector3(0, 1, 0), A2 + Vector3(0, 1, 0), -nn, Vector2(s - l, 0) / 4, Vector2(s, 0) / 4, Vector2(s / 4, .25f), Vector2((s - l) / 4, .25f), cc); st.quadn(A + Vector3(0, 1, 0), B + Vector3(0, 1, 0), B2 + Vector3(0, 1, 0), A2 + Vector3(0, 1, 0), Vector3(0, 1, 0), Vector2(0, 0), Vector2(l / 4, 0), Vector2(l / 4, .06f), Vector2(0, .06f), cc); }
					st.quadn(o - ro * w - Vector3(0, dp, 0), p.p[i] - r * w - Vector3(0, dp, 0), p.p[i] + r * w - Vector3(0, dp, 0), o + ro * w - Vector3(0, dp, 0), Vector3(0, -1, 0), Vector2(0, 0), Vector2(e.length() / 4, 0), Vector2(e.length() / 4, w / 2), Vector2(0, w / 2), cc);
					if (s - lastpier > 28) { float g = (c.x >= 0 && c.x <= 2048 && c.z <= 0 && c.z >= -2048) ? t.height(c.x, -c.z) : c.y - 8; int cd = t.code(c.x, -c.z); if (c.y - dp - g > 2.5f && cd != 9 && cd != 10) { lastpier = s; Vector3 pc = c; pc.y = g - 1; float pw = std::max(1.f, hw * .5f); st.box(pc - r * pw - d * .7f, r * (2 * pw), Vector3(0, c.y - dp - pc.y - .9f, 0), d * 1.4f, cc, 51); st.box(Vector3(c.x, c.y - dp - 1, c.z) - r * (w - .3f) - d * .9f, r * (2 * w - .6f), Vector3(0, 1, 0), d * 1.8f, cc, 59); } } } }
			if (town && s - lastlamp > (p.cls <= 4 ? 36 : 30)) { lastlamp = s; side = -side; Vector3 b = c + r * ((hw + .8f) * side), in = -r * (float)side; float H = p.cls <= 4 ? 9.f : 6.5f; Color gk = lay(GALV, .62f, .64f, .66f); st.box(b - d * .06f - Vector3(0, .8f, 0), r * .12f, Vector3(0, H + .8f, 0), d * .12f, gk, 51); st.box(b + Vector3(0, H - .06f, 0) - d * .04f, in * 1.7f, Vector3(0, .08f, 0), d * .08f, gk, 60); glow(gl, b + in * 1.7f + Vector3(0, H - .15f, 0), 1.f, p.cls <= 4 ? Color(1, .84f, .6f, 1) : Color(1, .93f, .82f, .7f)); }
			pr = a; }
	}
}
} // namespace kb
