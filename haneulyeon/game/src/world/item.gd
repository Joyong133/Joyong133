class_name Item extends Node3D
## Something the hero can walk up to and use.
static var all: Array[Item] = []
var reach := 2.3
var label := "살펴보기"
var on := true
var icon := "hand"
func _enter_tree() -> void: all.append(self)
func _exit_tree() -> void: all.erase(self)
func ready_for(_h: Hero) -> bool: return on
func use(_h: Hero) -> void: pass
