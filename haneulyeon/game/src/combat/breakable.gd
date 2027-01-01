class_name Breakable extends Node3D
## Things that react when a blow or an element touches them: stone lanterns, jars, thorn walls.
static var all: Array[Breakable] = []
var r := 0.6
func _enter_tree() -> void: all.append(self)
func _exit_tree() -> void: all.erase(self)
func struck(_el: int) -> void: pass
static func sweep(p: Vector3, rad: float, el: int) -> void:
	if el == G.WATER and Lava.on: Lava.on.cool(p, rad)
	for b in all:
		var d := b.global_position - p
		if absf(d.y) < rad + 1.8 and Vector2(d.x, d.z).length() < rad + b.r: b.struck(el)
