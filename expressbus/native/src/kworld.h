#pragma once
#include "routegen.h"
#include <atomic>
#include <condition_variable>
#include <deque>
#include <map>
#include <mutex>
#include <set>
#include <thread>
#include <godot_cpp/classes/image.hpp>
#include <godot_cpp/classes/image_texture.hpp>
#include <godot_cpp/classes/mesh_instance3d.hpp>
#include <godot_cpp/classes/multi_mesh.hpp>
#include <godot_cpp/classes/multi_mesh_instance3d.hpp>
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/shader_material.hpp>
#include <godot_cpp/variant/packed_float64_array.hpp>
namespace kb {
struct Out { std::string key; int kind = 0, a = 0, b = 0; double ox = 0, oy = 0; std::shared_ptr<Tile> t; std::vector<std::pair<int, Ref<ArrayMesh>>> m; Ref<ImageTexture> col, wt; std::vector<Car> cars; };
struct Node_ { Node3D *n = nullptr; double ox = 0, oy = 0; int kind = 0, a = 0, b = 0; std::vector<std::pair<int, MeshInstance3D *>> m; Ref<ShaderMaterial> mat; Vector3 cen[16]; uint32_t hide = 0xffffffff; };
class KWorld : public Node3D {
	GDCLASS(KWorld, Node3D)
	Route R; int bit = 0; String dir = "res://data/"; std::vector<int> tolls; double ax = 0, ay = 0; bool anchored = false; bool shut = false; float detail = 1.f; bool night = false;
	std::map<std::string, Node_> live; std::set<std::string> pending; std::set<std::string> missing; std::mutex mu; std::condition_variable cv; std::deque<std::pair<float, std::function<void()>>> jobs; std::vector<std::thread> th; std::deque<Out> done; std::map<std::pair<int, int>, std::shared_ptr<Tile>> cache; std::map<int, Ref<Material>> mats; Array carmesh; double tlod = 0; int built = 0; std::atomic<int> busy{ 0 };
	void worker(); void push(float pr, std::function<void()> f); void consume(Out &o); void drop(const std::string &k); void job_b(int ix, int iy); void job_far(int lv, int ix, int iy); void job_chunk(int k);
	std::shared_ptr<Tile> tile_at(double E, double N); void lod(double E, double N);
protected:
	static void _bind_methods();
public:
	KWorld(); ~KWorld();
	bool load_route(const String &id, int mask_bit, const PackedInt32Array &toll);
	void unload(); void set_mat(int slot, const Ref<Material> &m) { mats[slot] = m; } void set_car_meshes(const Array &a) { carmesh = a; } void set_detail(float d) { detail = d; }
	PackedFloat64Array pose(double s, double lat) const; PackedFloat32Array attr(double s) const; double route_length() const { return (R.n - 1) * (double)R.ds; } double drive_time(double s) const; double s_at(double t) const; double speed(double s) const;
	int tick(double E, double N, double s, int budget); void place(double E, double N, double H, double hd, double pitch, double roll); Vector3 to_local_en(double E, double N, double H) const { return Vector3(E - ax, H, -(N - ay)); } PackedFloat64Array anchor() const { PackedFloat64Array a; a.push_back(ax); a.push_back(ay); return a; }
	float ground(double E, double N); Dictionary stats() const; int a2c(bool on); int code_at(double E, double N);
};
} // namespace kb
