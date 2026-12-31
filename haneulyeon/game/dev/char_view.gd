extends Node3D
# dev only: godot --path game res://dev/char_view.tscn -- <dir> <name[,name2..]> out.png "px,py,pz,tx,ty,tz,fov[;anim@t]" ...
func tex(p: String) -> ImageTexture:
	var i := Image.load_from_file(p)
	i.generate_mipmaps()
	return ImageTexture.create_from_image(i)

func _ready():
	var a := OS.get_cmdline_user_args()
	var dir := a[0]
	var env := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.66,0.76,0.84); env.environment = e; add_child(env)
	var x := 0.0
	for nm in a[1].split(","):
		var d := GLTFDocument.new(); var s := GLTFState.new()
		if d.append_from_file(dir + "/" + nm + ".glb", s) != OK: print("ERR load"); get_tree().quit(1); return
		var n: Node3D = d.generate_scene(s); add_child(n); n.position.x = x; x += 1.0
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			var key := String(mi.name).to_lower()
			var t := tex("%s/%s_%s.png" % [dir, nm, key])
			var m := ShaderMaterial.new()
			m.shader = load("res://shaders/char_face.gdshader" if key == "face" else "res://shaders/char_toon.gdshader")
			m.set_shader_parameter("albedo_tex", t)
			var o := ShaderMaterial.new(); o.shader = load("res://shaders/char_outline.gdshader"); o.set_shader_parameter("albedo_tex", t)
			m.next_pass = o
			mi.material_override = m
	var cam := Camera3D.new(); add_child(cam); cam.current = true; cam.near = 0.02
	var imgs := []
	for i in range(3, a.size()):
		var p := a[i].split_floats(",")
		cam.position = Vector3(p[0],p[1],p[2]); cam.look_at(Vector3(p[3],p[4],p[5])); cam.fov = p[6]
		await get_tree().process_frame
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		imgs.append(get_viewport().get_texture().get_image())
	var w: int = imgs[0].get_width(); var h: int = imgs[0].get_height()
	var o2 := Image.create(w*imgs.size(), h, false, Image.FORMAT_RGB8)
	for i in imgs.size():
		imgs[i].convert(Image.FORMAT_RGB8); o2.blit_rect(imgs[i], Rect2i(0,0,w,h), Vector2i(w*i,0))
	o2.save_png(a[2]); get_tree().quit()
