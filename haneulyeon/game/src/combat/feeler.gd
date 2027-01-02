class_name Feeler extends RefCounted
## How a foe gets round whatever is in the way: it walks along the wall in thought, to both sides at once, and then goes the way that is free sooner, one hand at the wall.
const TURNS := [1.3, 0.85, 0.4, 0.0, -0.4, -0.85, -1.3, -1.8, -2.4, PI]
const STEP := 0.75
const FAR := 22                   # steps it thinks ahead
static var _turn := -1
var foe: Foe
var on := false                   # following a wall
var _hand := 1.0                  # 1 = the wall is on the left
var _go := Vector3.ZERO
var _hit := 0.0                   # how far it still was where the wall began
var _try := 0.0
var _pace := 0.0
var _think := 0.0
var _win := 0.0
var _want := 0.0                  # how far the feet should have carried it in this while
var _from := Vector3.ZERO
var _mind := {}                   # the walk in thought: places, directions, nearest so far, steps
func _init(f: Foe) -> void: foe = f

func stop() -> void: on = false; _mind = {}; _win = 0.0; _want = 0.0; _from = foe.global_position
func _free(p: Vector3, d: Vector3, far: float) -> bool:
	## can the whole body go there, over low things and up what is not too steep?
	if foe._wet(p + d * minf(far, 1.1)): return false
	var m := d
	if p == foe.global_position and foe.is_on_floor(): m = d.slide(foe.get_floor_normal()).normalized()
	return not foe.test_move(Transform3D(Basis(), p + Vector3(0, 0.30, 0)), m * far)
func _turned(p: Vector3, d: Vector3, hand: float, far: float) -> Vector3:
	for a: float in TURNS: var g := d.rotated(Vector3.UP, a * hand); if _free(p, g, far): return g
	return Vector3.ZERO

func way(v: Vector3, goal: Vector3, dt: float) -> Vector3:
	## v = where it wants to go; the answer is where it can
	var sp := v.length(); var f := goal - foe.global_position; f.y = 0.0; var L := f.length(); f = f.normalized()
	if not on and _mind.is_empty():
		_win += dt; _want += sp * dt
		if _win < 0.4: return v
		var got := Vector2(foe.global_position.x - _from.x, foe.global_position.z - _from.z).length(); var stuck := _want > 0.4 and got < _want * 0.35; stop()
		if stuck and L > 1.5: _mind = {at = [foe.global_position, foe.global_position], go = [f.rotated(Vector3.UP, -1.5), f.rotated(Vector3.UP, 1.5)], near = [L, L], k = 0}; _hit = L
		return v
	if _mind.size():
		if Engine.get_process_frames() != _turn: _turn = Engine.get_process_frames(); _ponder(goal)          # one foe at a time: a crowd must not cost a frame
		if _mind.size(): return v
		on = true; _go = f.rotated(Vector3.UP, -1.5 * _hand); _pace = 9.0; _try = _pace; _think = 0.0
	_try -= dt; _think -= dt
	if _think <= 0.0:
		_think = 0.06
		if L < _hit - 0.3 and _free(foe.global_position, f, 1.5): stop(); return v
		if _try <= 0.0: _hand = -_hand; _pace = minf(_pace * 2.5, 40.0); _try = _pace; _go = -_go          # back along the wall, and further
		var g := _turned(foe.global_position, _go, _hand, 0.5)
		if g != Vector3.ZERO: _go = g
	foe._turn(_go, 9.0, dt); return _go * sp

func _ponder(goal: Vector3) -> void:
	## one more step to the left and one to the right
	var m := _mind; m.k += 1
	for j in 2:
		var hand := 1.0 if j == 0 else -1.0; var g := _turned(m.at[j], m.go[j], hand, STEP)
		if g != Vector3.ZERO:
			var p: Vector3 = m.at[j] + g * STEP; var q := foe._q; q.from = p + Vector3(0, 1.0, 0); q.to = p - Vector3(0, 2.5, 0); var h := foe.get_world_3d().direct_space_state.intersect_ray(q)
			if h.size(): p.y = h.position.y
			m.at[j] = p; m.go[j] = g
		var d: Vector3 = goal - m.at[j]; d.y = 0.0; var l := d.length(); m.near[j] = minf(m.near[j], l)
		if l < _hit - 0.3 and _free(m.at[j], d / l, 1.5): _hand = hand; _mind = {}; return
	if m.k >= FAR: _hand = 1.0 if m.near[0] < m.near[1] else -1.0; _mind = {}
