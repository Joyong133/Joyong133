class_name TigerRig extends PawRig
## 산군, the lord of the mountain. Ice sits on brow, back and shoulders; what is broken off grows small and stays away.
var ice := {IceTop = 1.0, IceA = 1.0, IceB = 1.0, IceC = 1.0, LeftIce = 1.0, RightIce = 1.0}
var _ice := {}

func build() -> void:
	load_model("sangun")
	for b: String in ice: _ice[b] = 1.0

func _act(_sp: float, dt: float) -> void:
	for b: String in ice:
		if absf(_ice[b] - ice[b]) > 0.002: _ice[b] = lerpf(_ice[b], ice[b], 1.0 - exp(-9.0 * dt)); size(b, Vector3.ONE * _ice[b])
