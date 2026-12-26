extends SceneTree
## Runs on the PC, started by phonelab.py: opens the screens of the game one by one, or plays its
## animations, and writes what it finds in a JSON file.
## The job to do is in the file named by PHONELAB_JOB.

const Layout := preload("res://addons/phonelab/layout.gd")
const World := preload("res://addons/phonelab/world.gd")
const WORK_FRAMES := 12      # frames over which the work of a screen is measured

var job: Dictionary
var scenes: RefCounted
## The engine gives these settings of the project only to the window of the game, not to the other
## viewports. Without them there are no shadows of lamps, and pixel art is blurred.
const LIKE_THE_WINDOW: Array[StringName] = [
	&"msaa_2d", &"msaa_3d", &"screen_space_aa", &"use_taa", &"use_debanding", &"use_hdr_2d",
	&"use_occlusion_culling", &"mesh_lod_threshold", &"scaling_3d_mode", &"scaling_3d_scale",
	&"fsr_sharpness", &"texture_mipmap_bias", &"anisotropic_filtering_level",
	&"canvas_item_default_texture_filter", &"canvas_item_default_texture_repeat",
	&"snap_2d_transforms_to_pixel", &"snap_2d_vertices_to_pixel", &"gui_snap_controls_to_pixels",
	&"sdf_oversize", &"sdf_scale", &"positional_shadow_atlas_size",
	&"positional_shadow_atlas_16_bits", &"positional_shadow_atlas_quad_0",
	&"positional_shadow_atlas_quad_1", &"positional_shadow_atlas_quad_2",
	&"positional_shadow_atlas_quad_3",
]

var view: SubViewport        # the game runs in here, at the size of the phone, whatever the monitor
var result := {
	"defects": [],
	"pictures": [],
	"objects": {},
	"work": {},
	"frames": {},
	"done": false,
}
var redraws := 0


func _initialize() -> void:
	job = JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("PHONELAB_JOB")))
	# the saved games of whoever runs the tests must never be touched
	if not OS.get_user_data_dir().replace("\\", "/").contains("phonelab-userdata"):
		printerr("PHONELAB: the save folder is not the test one: ", OS.get_user_data_dir())
		quit(3)
		return
	_run()


func _run() -> void:
	await process_frame
	var script = load(job["scenes"])
	if script == null:
		printerr("PHONELAB: cannot load ", job["scenes"])
		quit(3)
		return
	scenes = script.new()
	scenes.tree = self
	node_added.connect(scenes.remember_node)
	view = SubViewport.new()
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	view.gui_embed_subwindows = true
	view.size_2d_override_stretch = true
	for property in LIKE_THE_WINDOW:
		view.set(property, root.get(property))
	var sizes := phone_sizes(Vector2(job["width"], job["height"]))
	view.size = Vector2i(sizes[0].round())
	view.size_2d_override = Vector2i(sizes[1].round())
	root.add_child(view)
	if DisplayServer.get_name() == "headless":
		process_frame.connect(_say_it_is_drawn)
	if job["what"] == "frames":
		await _animations()
	else:
		await _screens()
	result["done"] = true
	var file := FileAccess.open(job["result"], FileAccess.WRITE)
	file.store_string(JSON.stringify(result))
	file.close()
	quit(0)


## Without a window the engine never says that a frame has been drawn, and a game that waits for it
## before going on, for example to show "Loading...", would wait forever.
func _say_it_is_drawn() -> void:
	RenderingServer.frame_pre_draw.emit()
	RenderingServer.frame_post_draw.emit()


## The real size of the picture and the size the game sees, with the project's stretch settings.
## The same sums the engine does for its window.
static func phone_sizes(screen: Vector2) -> Array:
	var factor: float = _window_setting("stretch/scale", 1.0)
	var mode: String = _window_setting("stretch/mode", "disabled")
	if mode == "disabled":
		return [screen, screen / factor]
	var base := Vector2(
			_window_setting("size/viewport_width", 1152),
			_window_setting("size/viewport_height", 648))
	var aspect: String = _window_setting("stretch/aspect", "keep")
	var seen := base
	var used := screen
	if aspect != "ignore":
		if base.aspect() < screen.aspect():
			if aspect in ["keep_height", "expand"]:
				seen.x = base.y * screen.aspect()
			else:
				used.x = screen.y * base.aspect()
		else:
			if aspect in ["keep_width", "expand"]:
				seen.y = base.x / screen.aspect()
			else:
				used.y = screen.x / base.aspect()
	return [seen if mode == "viewport" else used, seen / factor]


static func _window_setting(setting: String, default: Variant) -> Variant:
	return ProjectSettings.get_setting("display/window/" + setting, default)


func _start_game() -> void:
	for child in view.get_children():
		child.queue_free()
	await process_frame
	paused = false  # the screen before may have been a pause
	scenes.forget_nodes()
	seed(1)
	var game: Node = load(scenes.main_scene()).instantiate()
	view.add_child(game)
	scenes.game = game
	scenes.since = Engine.get_physics_frames()
	await process_frame


func _screens() -> void:
	for language in job["languages"]:
		if job["pictures"] == false:
			scenes.set_language(language)
			for defect in Layout.check_translations(language):
				_defect("-", language, defect)
		for screen in scenes.screens():
			if not _chosen(screen):
				continue
			print("Opening: ", screen)
			scenes.set_language(language)
			await _start_game()
			await scenes.prepare(screen)
			for i in maxi(2, scenes.settle_frames(screen)):
				await process_frame
			if job["pictures"]:
				await _picture(screen, language)
			else:
				for defect in Layout.check(view, scenes.extra_texts()):
					if not scenes.ignore(screen, defect[0], defect[1]):
						_defect(screen, language, defect)
				if job["objects"]:
					var key := "%s|%s|%s" % [job["format"], language, screen]
					result["objects"][key] = World.objects(view, scenes.game)
				result["pictures"].append("%s|%s" % [screen, language])


func _defect(screen: String, language: String, defect: Array) -> void:
	result["defects"].append({
		"screen": screen,
		"language": language,
		"kind": defect[0],
		"what": defect[1],
	})


func _picture(screen: String, language: String) -> void:
	await RenderingServer.frame_post_draw
	var image := view.get_texture().get_image()
	if view.use_hdr_2d:
		image.convert(Image.FORMAT_RGBA8)
		image.linear_to_srgb()
	image.convert(Image.FORMAT_RGB8)
	var scale: float = job["picture_scale"]
	if scale != 1.0:
		var size := Vector2i((Vector2(image.get_size()) * scale).round())
		image.resize(size.x, size.y, Image.INTERPOLATE_BILINEAR)
	var name := "%s_%s_%s.png" % [job["format"], language, screen]
	image.save_png(str(job["out"]).path_join(name))
	result["pictures"].append(name)
	# the work the screen asks for while it is shown
	_watch(view)
	redraws = 0
	var draws := 0
	var shapes := 0
	for i in WORK_FRAMES:
		await RenderingServer.frame_post_draw
		draws = maxi(draws, _sent(RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME))
		shapes = maxi(shapes, _sent(RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME))
	var key := "%s|%s|%s" % [job["format"], language, screen]
	result["work"][key] = [draws, shapes, roundi(float(redraws) / WORK_FRAMES)]


## What was sent to the graphics card in the last frame, in 2D and in 3D.
func _sent(what: RenderingServer.ViewportRenderInfo) -> int:
	var id := view.get_viewport_rid()
	var sum := 0
	for type: RenderingServer.ViewportRenderInfoType in [
			RenderingServer.VIEWPORT_RENDER_INFO_TYPE_CANVAS,
			RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,
			RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW]:
		sum += RenderingServer.viewport_get_render_info(id, type, what)
	return sum


## Counts every node that draws itself again, even when the picture stays the same.
func _watch(node: Node) -> void:
	if node is CanvasItem:
		node.draw.connect(func(): redraws += 1)
	for child in node.get_children():
		_watch(child)


## How long the processor takes for each frame: there is no window and no waiting for the screen
## (--headless --fixed-fps), so the time between two frames is only work.
## Or, in a job with "graphics", how long the graphics card takes: there it has to draw for real.
func _animations() -> void:
	scenes.set_language(job["languages"][0])
	var id := view.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(id, job["graphics"])
	for animation in scenes.animations():
		if not _chosen(animation):
			continue
		print("Opening: ", animation)
		await _start_game()
		await scenes.play(animation)
		var times := []
		var before := Time.get_ticks_usec()
		for i in scenes.animation_frames(animation):
			await process_frame
			var now := Time.get_ticks_usec()
			if job["graphics"]:
				times.append(RenderingServer.viewport_get_measured_render_time_gpu(id) * 1000.0)
			else:
				times.append(now - before)
			before = now
		result["frames"][animation] = times


func _chosen(name: String) -> bool:
	for pattern in job["only"]:
		if name.match(pattern):
			return true
	return job["only"].is_empty()
