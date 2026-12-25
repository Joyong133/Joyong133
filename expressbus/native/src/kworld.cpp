#include "kworld.h"
#include <godot_cpp/classes/engine.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/utility_functions.hpp>
#include <dlfcn.h>
namespace kb {
enum Slot { S_TERR, S_FAR, S_ROAD, S_STAT, S_TREE, S_WIRE, S_GLASS, S_TUN, S_LAMP, S_CAR, S_GLOW };
enum Kind { K_B, K_C, K_D, K_CH };
static std::string key(int k, int a, int b) { char s[48]; snprintf(s, 48, "%d_%d_%d", k, a, b); return s; }
KWorld::KWorld() { if (Engine::get_singleton()->is_editor_hint()) return; for (int i = 0; i < 2; i++) th.emplace_back([this] { worker(); }); }
KWorld::~KWorld() { { std::lock_guard<std::mutex> l(mu); shut = true; jobs.clear(); } cv.notify_all(); for (auto &t : th) t.join(); }
void KWorld::worker() { for (;;) { std::function<void()> f; { std::unique_lock<std::mutex> l(mu); cv.wait(l, [this] { return shut || !jobs.empty(); }); if (shut) return; auto b = jobs.begin(); for (auto i = jobs.begin(); i != jobs.end(); ++i) if (i->first < b->first) b = i; f = std::move(b->second); jobs.erase(b); busy++; } f(); busy--; } }
void KWorld::push(float pr, std::function<void()> f) { { std::lock_guard<std::mutex> l(mu); jobs.emplace_back(pr, std::move(f)); } cv.notify_one(); }
bool KWorld::load_route(const String &id, int mb, const PackedInt32Array &t) { unload(); bit = 1 << mb; tolls.clear(); for (int i = 0; i < t.size(); i++) tolls.push_back(t[i]); return R.load(dir + id + ".rte"); }
void KWorld::unload() { for (;;) { { std::lock_guard<std::mutex> l(mu); jobs.clear(); } if (busy == 0) break; std::this_thread::sleep_for(std::chrono::milliseconds(2)); } std::vector<std::string> k; for (auto &q : live) k.push_back(q.first); for (auto &q : k) drop(q); std::lock_guard<std::mutex> l(mu); done.clear(); pending.clear(); cache.clear(); anchored = false; }
void KWorld::drop(const std::string &k) { auto i = live.find(k); if (i == live.end()) return; if (i->second.n) i->second.n->queue_free(); if (i->second.kind == K_B) { std::lock_guard<std::mutex> l(mu); cache.erase({ i->second.a, i->second.b }); } live.erase(i); }
std::shared_ptr<Tile> KWorld::tile_at(double E, double N) { std::lock_guard<std::mutex> l(mu); auto i = cache.find({ (int)std::floor(E / 2048), (int)std::floor(N / 2048) }); return i == cache.end() ? nullptr : i->second; }
float KWorld::ground(double E, double N) { auto t = tile_at(E, N); return t ? t->height(E - t->ix * 2048., N - t->iy * 2048.) : -1000; }
int KWorld::code_at(double E, double N) { auto t = tile_at(E, N); return t ? t->code(E - t->ix * 2048., N - t->iy * 2048.) : -1; }
void KWorld::job_b(int ix, int iy) {
	Out o; o.key = key(K_B, ix, iy); o.kind = K_B; o.a = ix; o.b = iy; o.ox = ix * 2048.; o.oy = iy * 2048.; auto t = load_b(dir + "b/" + String::num_int64(ix) + "_" + String::num_int64(iy) + ".bin"); if (!t) { std::lock_guard<std::mutex> l(mu); missing.insert(o.key); pending.erase(o.key); return; }
	{ std::lock_guard<std::mutex> l(mu); cache[{ ix, iy }] = t; } o.t = t; o.cars = t->cars;
	{ Ref<Image> im; im.instantiate(); im->load_webp_from_buffer(t->webp); t->webp = PackedByteArray(); im->generate_mipmaps(); o.col = ImageTexture::create_from_image(im); }
	{ PackedByteArray w; w.resize(65536 * 4); uint8_t *q = w.ptrw(); std::vector<float> k(65536 * 4, 0.f); for (int i = 0; i < 65536; i++) { int c = t->lc[i]; float *f = &k[i * 4]; if (c == 1) f[0] = 1; else if (c == 2) f[0] = .6f; else if (c == 4) f[1] = 1; else if (c == 5) f[2] = .55f; else if (c == 10) f[2] = 1; else if (c == 6) f[2] = .3f; else if (c == 7 || c == 0) f[3] = 1; }
		for (int y = 0; y < 256; y++) for (int x = 0; x < 256; x++) { float a[4] = { 0, 0, 0, 0 }, tw = 0; for (int dy = -1; dy <= 1; dy++) for (int dx = -1; dx <= 1; dx++) { int X = std::min(255, std::max(0, x + dx)), Y = std::min(255, std::max(0, y + dy)); float g = (dx ? 1 : 2) * (dy ? 1 : 2); tw += g; for (int c = 0; c < 4; c++) a[c] += g * k[(Y * 256 + X) * 4 + c]; } uint8_t *d = q + ((255 - y) * 256 + x) * 4; for (int c = 0; c < 4; c++) d[c] = (uint8_t)(a[c] / tw * 255); }
		Ref<Image> im = Image::create_from_data(256, 256, false, Image::FORMAT_RGBA8, w); im->generate_mipmaps(); o.wt = ImageTexture::create_from_image(im); }
	auto rmk = roadmask(*t); MB flatm, wire, pyl; for (auto &s : t->spans) { pylon(pyl, s.a, s.b - s.a, 44); wires(wire, s, 44); }
	MB small[16], tall[16], gh[16]; for (auto &b : t->bld) { Vector2 c = b.p[0]; int I = std::min(3, std::max(0, (int)(c.x / 512))), J = std::min(3, std::max(0, (int)(c.y / 512))); int p = J * 4 + I; Vector2 q = b.p[b.p.size() / 2]; float g = std::min(t->height(c.x, c.y), t->height(q.x, q.y)); building(b.h > 20 ? tall[p] : small[p], b, g, t->a[p].on); }
	for (size_t i = 0; i + 1 < t->gh.size(); i += 2) greenhouse(gh[std::min(3, t->gh[i + 1] / 16) * 4 + std::min(3, t->gh[i] / 16)], *t, t->gh[i], t->gh[i + 1]);
	auto put = [&](int slot, int sub, const MB &m) { Ref<ArrayMesh> a = m.bake(); if (a.is_valid()) o.m.push_back({ slot | sub << 8, a }); }; put(S_STAT, 0x50, pyl); 
	if (!wire.empty()) put(S_WIRE, 0x50, wire);
	for (int p = 0; p < 16; p++) { if (t->a[p].on) { MB a, b; terrain(a, *t, p, 1); terrain(b, *t, p, 2); put(S_TERR, p | 0x10, a); put(S_TERR, p | 0x20, b); } else terrain(flatm, *t, p, 4);
		MB rd, st, gl; roads(rd, st, gl, *t, p, bit); put(S_GLOW, p | 0x30, gl); put(S_ROAD, p | 0x30, rd); put(S_STAT, p | 0x30, st); put(S_STAT, p | 0x40, small[p]); put(S_STAT, p | 0x60, tall[p]); put(S_STAT, p | 0x40, gh[p]);
		TreeMB tr[3]; trees(*t, p, tr, rmk); for (int k = 0; k < 3; k++) { Ref<ArrayMesh> a = tr[k].bake(); if (a.is_valid()) o.m.push_back({ S_TREE | (p | (0x70 + k * 0x10)) << 8, a }); } }
	put(S_TERR, 0x00, flatm); std::lock_guard<std::mutex> l(mu); done.push_back(std::move(o));
}
void KWorld::job_far(int lv, int ix, int iy) {
	Out o; o.key = key(lv, ix, iy); o.kind = lv; o.a = ix; o.b = iy; double S = lv == K_C ? 8192 : 32768; o.ox = ix * S; o.oy = iy * S; PackedByteArray raw, wp; if (!read_blob(dir + String(lv == K_C ? "c/" : "d/") + String::num_int64(ix) + "_" + String::num_int64(iy) + ".bin", raw, wp)) { std::lock_guard<std::mutex> l(mu); missing.insert(o.key); pending.erase(o.key); return; }
	int32_t tmp[4225]; undelta(raw.ptr() + 12, 65, tmp); std::vector<float> h(4225); for (int i = 0; i < 4225; i++) h[i] = tmp[i] * .1f; MB m; fargrid(m, h, S / 64); o.m.push_back({ S_FAR, m.bake() }); Ref<Image> im; im.instantiate(); im->load_webp_from_buffer(wp); im->generate_mipmaps(); o.col = ImageTexture::create_from_image(im); std::lock_guard<std::mutex> l(mu); done.push_back(std::move(o));
}
void KWorld::job_chunk(int k) {
	Out o; o.key = key(K_CH, k, 0); o.kind = K_CH; o.a = k; ChunkOut c; int i0 = k * 64, i1 = std::min(R.n - 2, i0 + 64); routechunk(R, i0, i1, c, [this](double E, double N, bool &bl) { auto t = tile_at(E, N); if (!t) return -1000.f; int cd = t->code(E - t->ix * 2048., N - t->iy * 2048.); bl = cd == 9 && false; return t->height(E - t->ix * 2048., N - t->iy * 2048.); }, tolls); o.ox = c.ox; o.oy = c.oy;
	auto put = [&](int s, const MB &m) { Ref<ArrayMesh> a = m.bake(); if (a.is_valid()) o.m.push_back({ s, a }); }; put(S_ROAD, c.road); put(S_STAT, c.stat); put(S_TUN, c.tunnel); put(S_GLASS, c.glass); put(S_LAMP, c.lamp); put(S_GLOW, c.glows); std::lock_guard<std::mutex> l(mu); done.push_back(std::move(o));
}
void KWorld::consume(Out &o) {
	Node_ nd; nd.kind = o.kind; nd.a = o.a; nd.b = o.b; nd.ox = o.ox; nd.oy = o.oy; nd.n = memnew(Node3D); nd.n->set_position(Vector3(o.ox - ax, 0, -(o.oy - ay))); 
	if (o.kind != K_CH) { Ref<ShaderMaterial> src = mats[o.kind == K_B ? S_TERR : S_FAR]; if (src.is_valid()) { nd.mat = src->duplicate(); nd.mat->set_shader_parameter("tex_color", o.col); if (o.kind == K_B) { nd.mat->set_shader_parameter("tex_weight", o.wt); nd.mat->set_shader_parameter("field_dir", o.t->ori[36] / 255.f * 3.14159f); } else nd.mat->set_shader_parameter("cell", o.kind == K_C ? 128.f : 512.f); } }
	for (auto &q : o.m) { if (q.second.is_null()) continue; MeshInstance3D *mi = memnew(MeshInstance3D); mi->set_mesh(q.second); int s = q.first & 255; Ref<Material> mt = (s == S_TERR || s == S_FAR) && nd.mat.is_valid() ? Ref<Material>(nd.mat) : mats[s]; mi->set_material_override(mt); mi->set_cast_shadows_setting(GeometryInstance3D::SHADOW_CASTING_SETTING_OFF); int sub = q.first >> 8; if (o.kind == K_B && sub >= 0x10) mi->set_visible(false); nd.n->add_child(mi); nd.m.push_back({ q.first, mi }); }
	if (!o.cars.empty() && carmesh.size()) { int T = carmesh.size(); std::vector<std::vector<Car>> by(T); for (auto &c : o.cars) by[hsh(c.seed * 77 + (int)c.p.x) % T].push_back(c); for (int k = 0; k < T; k++) { if (by[k].empty()) continue; Ref<MultiMesh> mm; mm.instantiate(); mm->set_transform_format(MultiMesh::TRANSFORM_3D); mm->set_use_colors(true); mm->set_mesh(carmesh[k]); mm->set_instance_count(by[k].size()); static const Color CP[8] = { Color(.86f, .87f, .88f), Color(.86f, .87f, .88f), Color(.03f, .03f, .035f), Color(.03f, .03f, .035f), Color(.28f, .29f, .31f), Color(.45f, .47f, .49f), Color(.05f, .09f, .2f), Color(.35f, .04f, .04f) }; for (size_t z = 0; z < by[k].size(); z++) { const Car &c = by[k][z]; Basis b(Vector3(0, 1, 0), c.ang - 1.5707963f); mm->set_instance_transform(z, Transform3D(b, c.p + Vector3(0, .05f, 0))); mm->set_instance_color(z, CP[hsh(c.seed * 13 + z) % 8]); } MultiMeshInstance3D *mi = memnew(MultiMeshInstance3D); mi->set_multimesh(mm); mi->set_cast_shadows_setting(GeometryInstance3D::SHADOW_CASTING_SETTING_OFF); if (mats.count(S_CAR)) mi->set_material_override(mats[S_CAR]); mi->set_visibility_range_end(900); nd.n->add_child(mi); } }
	add_child(nd.n); live[o.key] = nd; built++;
}
void KWorld::lod(double E, double N) {
	for (auto &q : live) { Node_ &d = q.second; if (d.kind == K_B) { for (auto &m : d.m) { int sub = m.first >> 8; if (sub < 0x10) continue; int g = sub >> 4, p = sub & 15; if (g == 5) { m.second->set_visible(true); continue; } double cx = d.ox + (p % 4) * 512 + 256, cy = d.oy + (p / 4) * 512 + 256; float dx = std::max(0., std::abs(E - cx) - 256), dy = std::max(0., std::abs(N - cy) - 256), r = std::sqrt(dx * dx + dy * dy) / detail; bool v = true; switch (g) { case 1: v = r < 620; break; case 2: v = r >= 620; break; case 3: v = r < 2000; break; case 4: v = r < 1500; break; case 6: v = true; break; case 7: v = r < 3200; break; case 8: v = r < 1500; break; case 9: v = r < 650; break; } m.second->set_visible(v); } }
		else if (d.kind != K_CH) { uint32_t h = 0; int f = d.kind == K_C ? K_B : K_C; for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) if (live.count(key(f, d.a * 4 + i, d.b * 4 + j))) h |= 1u << (j * 4 + i); if (h != d.hide) { d.hide = h; if (d.mat.is_valid()) d.mat->set_shader_parameter("hide", (int)h); } } }
}
int KWorld::tick(double E, double N, double s, int budget) {
	if (R.n == 0) return 0; if (!anchored || std::abs(E - ax) > 3000 || std::abs(N - ay) > 3000) { ax = std::floor(E / 1024) * 1024; ay = std::floor(N / 1024) * 1024; anchored = true; for (auto &q : live) q.second.n->set_position(Vector3(q.second.ox - ax, 0, -(q.second.oy - ay))); }
	std::set<std::string> want; auto req = [&](int k, int a, int b, float pr, std::function<void()> f) { std::string q = key(k, a, b); want.insert(q); if (live.count(q)) return; { std::lock_guard<std::mutex> l(mu); if (pending.count(q) || missing.count(q)) return; pending.insert(q); } push(pr, std::move(f)); };
	auto ring = [&](double S, double rad, int kind, float base) { int a0 = std::floor((E - rad) / S), a1 = std::floor((E + rad) / S), b0 = std::floor((N - rad) / S), b1 = std::floor((N + rad) / S); for (int b = b0; b <= b1; b++) for (int a = a0; a <= a1; a++) { double dx = std::max(0., std::max(a * S - E, E - (a + 1) * S)), dy = std::max(0., std::max(b * S - N, N - (b + 1) * S)); double d = std::sqrt(dx * dx + dy * dy); if (d > rad) continue; req(kind, a, b, base + d, [=, this] { if (kind == K_B) job_b(a, b); else job_far(kind, a, b); }); } };
	ring(2048, 2700 * detail, K_B, 0); ring(8192, 13000, K_C, 1500); ring(32768, 48000, K_D, 2500);
	int c0 = std::max(0, (int)((s - 700) / R.ds / 64)), c1 = std::min((R.n - 3) / 64, (int)((s + 2300) / R.ds / 64)); for (int k = c0; k <= c1; k++) { int m = std::min(R.n - 1, k * 64 + 32); bool ok = tile_at(R.x[m], R.y[m]) != nullptr; if (!ok) { std::lock_guard<std::mutex> l(mu); ok = missing.count(key(K_B, (int)std::floor(R.x[m] / 2048), (int)std::floor(R.y[m] / 2048))); } if (ok || live.count(key(K_CH, k, 0))) req(K_CH, k, 0, std::abs(k * 256. - s) * .5, [=, this] { job_chunk(k); }); }
	int n = 0; bool ch = false; while (n < budget) { Out o; { std::lock_guard<std::mutex> l(mu); if (done.empty()) break; o = std::move(done.front()); done.pop_front(); pending.erase(o.key); } consume(o); n++; ch = true; }
	std::vector<std::string> rm; for (auto &q : live) if (!want.count(q.first)) { const Node_ &d = q.second; double S = d.kind == K_B ? 2048 : (d.kind == K_C ? 8192 : 32768), hy = d.kind == K_B ? 3300 * detail : (d.kind == K_C ? 15000 : 52000); if (d.kind != K_CH) { double dx = std::max(0., std::max(d.a * S - E, E - (d.a + 1) * S)), dy = std::max(0., std::max(d.b * S - N, N - (d.b + 1) * S)); if (std::sqrt(dx * dx + dy * dy) < hy) continue; } rm.push_back(q.first); } for (auto &q : rm) { drop(q); ch = true; }
	if (ch || ++tlod > 12) { tlod = 0; lod(E, N); } std::lock_guard<std::mutex> l(mu); return pending.size();
}
void KWorld::place(double E, double N, double H, double hd, double pitch, double roll) { Basis b = Basis(Vector3(0, 1, 0), -hd) * Basis(Vector3(1, 0, 0), pitch) * Basis(Vector3(0, 0, 1), -roll); Transform3D t(b, Vector3(E - ax, H, -(N - ay))); set_transform(t.affine_inverse()); }
PackedFloat64Array KWorld::pose(double s, double lat) const { PackedFloat64Array a; a.resize(6); if (R.n) R.pose(s, lat, a.ptrw()); return a; }
PackedFloat32Array KWorld::attr(double s) const { PackedFloat32Array a; if (!R.n) return a; int i = std::max(0, std::min(R.n - 1, (int)(s / R.ds))); for (float v : { (float)R.nl[i], (float)R.lw[i] * .1f, R.own[i], R.opp[i], R.oh[i], (float)R.typ[i], (float)R.fl[i], (float)R.cls[i], R.cur[i], R.v[i], (float)R.nbR[i], (float)R.nbL[i] }) a.push_back(v); return a; }
double KWorld::drive_time(double s) const { double u = std::max(0., std::min(R.n - 1.001, s / R.ds)); int i = (int)u; double f = (u - i) * R.ds, v0 = R.v[i], v1 = R.v[i + 1], a = (v1 * v1 - v0 * v0) / (2 * R.ds), v = std::sqrt(std::max(0., v0 * v0 + 2 * a * f)); return R.T[i] + 2 * f / std::max(.05, v0 + v); }
double KWorld::s_at(double t) const { int lo = 0, hi = R.n - 1; while (hi - lo > 1) { int m = (lo + hi) / 2; if (R.T[m] <= t) lo = m; else hi = m; } double dt = std::max(0., std::min(R.T[hi] - R.T[lo], t - R.T[lo])), v0 = R.v[lo], v1 = R.v[hi], a = (v1 * v1 - v0 * v0) / (2 * R.ds); return lo * (double)R.ds + std::min((double)R.ds, v0 * dt + .5 * a * dt * dt); }
double KWorld::speed(double s) const { double u = std::max(0., std::min(R.n - 1.001, s / R.ds)); int i = (int)u; double f = u - i; return std::sqrt(std::max(0., R.v[i] * R.v[i] * (1 - f) + R.v[i + 1] * R.v[i + 1] * f)); }
int KWorld::a2c(bool on) { // foliage edges: alpha-to-coverage is not exposed by the GLES3 renderer, so set the GL state directly (render thread == main thread)
#ifdef ANDROID_ENABLED
	static void *l = dlopen("libGLESv3.so", RTLD_NOW);
#else
	static void *l = dlopen("libGL.so.1", RTLD_NOW);
#endif
	if (!l) return -1; static auto en = (void (*)(unsigned))dlsym(l, "glEnable"), di = (void (*)(unsigned))dlsym(l, "glDisable"); static auto is = (unsigned char (*)(unsigned))dlsym(l, "glIsEnabled"); if (!en || !di || !is) return -2; int was = is(0x809E); (on ? en : di)(0x809E); return was;
}
Dictionary KWorld::stats() const { Dictionary d; d["live"] = (int)live.size(); d["pending"] = (int)pending.size(); d["built"] = built; int b = 0, c = 0; for (auto &q : live) { b += q.second.kind == K_B; c += q.second.kind == K_CH; } d["b"] = b; d["chunks"] = c; return d; }
void KWorld::_bind_methods() {
#define B(n, ...) ClassDB::bind_method(D_METHOD(#n, ##__VA_ARGS__), &KWorld::n)
	B(load_route, "id", "bit", "tolls"); B(unload); B(set_mat, "slot", "material"); B(set_car_meshes, "meshes"); B(set_detail, "detail"); B(pose, "s", "lat"); B(attr, "s"); B(route_length); B(drive_time, "s"); B(s_at, "t"); B(speed, "s"); B(tick, "e", "n", "s", "budget"); B(place, "e", "n", "h", "heading", "pitch", "roll"); B(to_local_en, "e", "n", "h"); B(anchor); B(ground, "e", "n"); B(code_at, "e", "n"); B(stats); B(a2c, "on");
#undef B
}
} // namespace kb
