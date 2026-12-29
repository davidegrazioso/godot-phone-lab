extends Node
## Runs inside the TEST COPY of the game on the simulated phone, where phonelab.py adds it. It is
## never added to your project. It reads orders from a file and answers in another one; touches are
## real, and come from Android.

const Layout := preload("res://addons/phonelab/layout.gd")
const World := preload("res://addons/phonelab/world.gd")
const ORDER := "user://phonelab_order.json"
const ANSWER := "user://phonelab_answer.json"

var scenes: RefCounted
var frames := 0
var busy := false


func _ready() -> void:
	if not OS.is_debug_build():
		queue_free()
		return
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.remove_absolute(ORDER)
	DirAccess.remove_absolute(ANSWER)
	scenes = load(ProjectSettings.get_setting("phonelab/scenes")).new()
	scenes.tree = get_tree()


func _process(_delta: float) -> void:
	frames += 1
	if busy or frames % 3 != 0 or not FileAccess.file_exists(ORDER):
		return
	var order = JSON.parse_string(FileAccess.get_file_as_string(ORDER))
	DirAccess.remove_absolute(ORDER)
	if order is Dictionary:
		busy = true
		await _obey(order)
		busy = false


func _obey(order: Dictionary) -> void:
	scenes.game = get_tree().current_scene
	var answer := {}
	match order["do"]:
		"state":
			answer = _state()
		"find":
			answer["found"] = _find_in_world(order["name"])
		"show", "play":
			scenes.set_language(order["language"])
			seed(1)
			scenes.forget_nodes()
			get_tree().node_added.connect(scenes.remember_node)
			await _restart()
			if order["do"] == "show":
				await scenes.prepare(order["name"])
				for i in maxi(2, scenes.settle_frames(order["name"])):
					await get_tree().process_frame
				var window := get_tree().root
				# the camera of the phone, when it has one: Android says where it is, in real pixels
				var cameras: Array[Rect2] = DisplayServer.get_display_cutouts()
				var to_game := window.get_final_transform().affine_inverse()
				var found := Layout.check(window, scenes.extra_texts(),
						cameras.map(func(camera): return to_game * camera))
				answer["cameras"] = cameras.map(
						func(c): return [c.position.x, c.position.y, c.end.x, c.end.y])
				answer["defects"] = found.filter(
						func(d): return not scenes.ignore(order["name"], d[0], d[1]))
			else:
				await scenes.play(order["name"])
				answer["frames"] = scenes.animation_frames(order["name"])
			get_tree().node_added.disconnect(scenes.remember_node)
		"list":
			answer = {"screens": scenes.screens(), "animations": scenes.animations()}
	answer["id"] = order["id"]
	var file := FileAccess.open(ANSWER + ".tmp", FileAccess.WRITE)
	file.store_string(JSON.stringify(answer))
	file.close()
	DirAccess.rename_absolute(ANSWER + ".tmp", ANSWER)


func _restart() -> void:
	get_tree().paused = false  # the screen before may have been a pause
	# what the game has put next to its scene, such as a level, would stay there
	for node in get_tree().root.get_children():
		if (node != get_tree().current_scene
				and not ProjectSettings.has_setting("autoload/" + str(node.name))):
			node.queue_free()
	get_tree().change_scene_to_file(scenes.main_scene())
	await get_tree().scene_changed
	scenes.since = Engine.get_physics_frames()
	await get_tree().process_frame
	scenes.game = get_tree().current_scene


## What is on the screen, with positions in real pixels of the phone.
func _state() -> Dictionary:
	var window := get_tree().root
	var controls := Layout.controls(window).map(
			func(item): return _described(item["type"], item["node"], item["text"], item["rect"]))
	return {
		"width": window.size.x,
		"height": window.size.y,
		"controls": controls,
		"game": scenes.state(),
	}


## An object of the 3D world, searched only when no button or text has that name.
func _find_in_world(wanted: String) -> Variant:
	var found := World.find(get_tree().root, wanted)
	if found.is_empty():
		return null
	return _described("object", found["node"], "", found["rect"])


func _described(type: String, node: Node, text: String, place: Rect2) -> Dictionary:
	var rect := get_tree().root.get_final_transform() * place
	var middle := rect.get_center()
	return {
		"type": type,
		"name": str(node.name),
		"path": str(node.get_path()),
		"text": text,
		"x": middle.x,
		"y": middle.y,
		"width": rect.size.x,
		"height": rect.size.y,
		"disabled": node is BaseButton and node.disabled,
	}
