extends Node3D
# dev only: godot --path game res://dev/prop_view.tscn -- glb tex out.png "name[,name..]" spacing "px,py,pz,tx,ty,tz,fov" ...
func _ready():
	var a := OS.get_cmdline_user_args()
	var env := WorldEnvironment.new(); var e := Environment.new()
	e.background_mode = Environment.BG_COLOR; e.background_color = Color(0.66,0.76,0.84); env.environment = e; add_child(env)
	var d := GLTFDocument.new(); var s := GLTFState.new()
	if d.append_from_file(a[0], s) != OK: print("ERR load"); get_tree().quit(1); return
	var n: Node3D = d.generate_scene(s)
	var i := Image.load_from_file(a[1]); i.generate_mipmaps()
	var t := ImageTexture.create_from_image(i)
	var names := Array(a[3].split(","))
	var x := 0.0
	for nm in names:
		var src: MeshInstance3D = null
		for mi in n.find_children("*", "MeshInstance3D", true, false):
			if String(mi.name) == nm: src = mi
		if src == null: print("missing ", nm); continue
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/char_toon.gdshader"); m.set_shader_parameter("albedo_tex", t)
		var o := ShaderMaterial.new(); o.shader = load("res://shaders/char_outline.gdshader"); o.set_shader_parameter("albedo_tex", t); m.next_pass = o
		var c := MeshInstance3D.new(); c.mesh = src.mesh; c.material_override = m; c.position.x = x; x += float(a[4]); add_child(c)
	var cam := Camera3D.new(); add_child(cam); cam.current = true; cam.near = 0.02
	var imgs := []
	for k in range(5, a.size()):
		var p := a[k].split_floats(",")
		cam.position = Vector3(p[0],p[1],p[2]); cam.look_at(Vector3(p[3],p[4],p[5])); cam.fov = p[6]
		await get_tree().process_frame
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		imgs.append(get_viewport().get_texture().get_image())
	var w: int = imgs[0].get_width(); var h: int = imgs[0].get_height()
	var o2 := Image.create(w*imgs.size(), h, false, Image.FORMAT_RGB8)
	for k in imgs.size():
		imgs[k].convert(Image.FORMAT_RGB8); o2.blit_rect(imgs[k], Rect2i(0,0,w,h), Vector2i(w*k,0))
	o2.save_png(a[2]); get_tree().quit()
