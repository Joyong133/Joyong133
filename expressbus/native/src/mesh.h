#pragma once
#include "data.h"
#include <godot_cpp/classes/array_mesh.hpp>
#include <godot_cpp/variant/packed_vector3_array.hpp>
#include <godot_cpp/variant/packed_vector2_array.hpp>
#include <godot_cpp/variant/packed_color_array.hpp>
#include <godot_cpp/variant/packed_int32_array.hpp>
namespace kb {
struct MB { // mesh builder: position, normal, uv, uv2, rgba8 colour
	std::vector<Vector3> p, n; std::vector<Vector2> uv, uv2; std::vector<Color> c; std::vector<int32_t> ix; bool has2 = false;
	int add(const Vector3 &a, const Vector3 &nn, const Vector2 &u, const Color &cc, const Vector2 &u2 = Vector2()) { p.push_back(a); n.push_back(nn); uv.push_back(u); uv2.push_back(u2); c.push_back(cc); return (int)p.size() - 1; }
	void tri(int a, int b, int d) { ix.push_back(a); ix.push_back(b); ix.push_back(d); }
	void quad(int a, int b, int d, int e) { tri(a, b, d); tri(a, d, e); } // a,b,d,e clockwise seen from front (Godot front face = clockwise)
	// oriented by desired normal
	void quadn(Vector3 a, Vector3 b, Vector3 d, Vector3 e, Vector3 nn, Vector2 ua, Vector2 ub, Vector2 ud, Vector2 ue, Color cc) {
		int i = add(a, nn, ua, cc); add(b, nn, ub, cc); add(d, nn, ud, cc); add(e, nn, ue, cc); if ((b - a).cross(d - a).dot(nn) < 0) quad(i, i + 1, i + 2, i + 3); else quad(i, i + 3, i + 2, i + 1);
	}
	void box(const Vector3 &o, const Vector3 &X, const Vector3 &Y, const Vector3 &Z, const Color &cc, int faces = 63) { // o=corner, edges X,Y,Z
		Vector3 nx = X.normalized(), ny = Y.normalized(), nz = Z.normalized(); float lx = X.length(), ly = Y.length(), lz = Z.length();
		auto q = [&](Vector3 a, Vector3 u, Vector3 v, Vector3 nn, float lu, float lv) { quadn(a, a + u, a + u + v, a + v, nn, Vector2(0, 0), Vector2(lu, 0), Vector2(lu, lv), Vector2(0, lv), cc); };
		if (faces & 1) q(o + X, Z, Y, nx, lz, ly); if (faces & 2) q(o, Z, Y, -nx, lz, ly); if (faces & 4) q(o + Y, X, Z, ny, lx, lz); if (faces & 8) q(o, X, Z, -ny, lx, lz); if (faces & 16) q(o + Z, X, Y, nz, lx, ly); if (faces & 32) q(o, X, Y, -nz, lx, ly);
	}
	bool empty() const { return ix.empty(); }
	Ref<ArrayMesh> bake() const {
		Ref<ArrayMesh> m; if (ix.empty()) return m; m.instantiate(); Array a; a.resize(Mesh::ARRAY_MAX); int N = p.size();
		PackedVector3Array P, Q; P.resize(N); Q.resize(N); memcpy((void *)P.ptrw(), p.data(), N * sizeof(Vector3)); memcpy((void *)Q.ptrw(), n.data(), N * sizeof(Vector3)); PackedVector2Array U; U.resize(N); memcpy((void *)U.ptrw(), uv.data(), N * sizeof(Vector2)); PackedColorArray C; C.resize(N); memcpy((void *)C.ptrw(), c.data(), N * sizeof(Color)); PackedInt32Array I; I.resize(ix.size()); memcpy(I.ptrw(), ix.data(), ix.size() * 4);
		a[Mesh::ARRAY_VERTEX] = P; a[Mesh::ARRAY_NORMAL] = Q; a[Mesh::ARRAY_TEX_UV] = U; a[Mesh::ARRAY_COLOR] = C; a[Mesh::ARRAY_INDEX] = I;
		if (has2) { PackedVector2Array V; V.resize(N); memcpy((void *)V.ptrw(), uv2.data(), N * sizeof(Vector2)); a[Mesh::ARRAY_TEX_UV2] = V; }
		m->add_surface_from_arrays(Mesh::PRIMITIVE_TRIANGLES, a); return m;
	}
};
static inline Color lay(int layer, float r = 1, float g = 1, float b = 1) { return Color(r, g, b, (layer + .5f) / 32.f); } // alpha = texture-array layer
static inline Color layc(int layer, Color k) { return Color(k.r, k.g, k.b, (layer + .5f) / 32.f); }
} // namespace kb
