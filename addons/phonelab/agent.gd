extends Node
## Runs inside the TEST COPY of the game on the simulated phone, where phonelab.py adds it. It is
## never added to your project. It reads orders from a file and answers in another one; touches are
## real, and come from Android.

const Layout := preload("res://addons/phonelab/layout.gd")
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
		"show", "play":
			scenes.set_language(order["language"])
			seed(1)
			await _restart()
			if order["do"] == "show":
				await scenes.prepare(order["name"])
				for i in maxi(2, scenes.settle_frames(order["name"])):
					await get_tree().process_frame
				var window := get_tree().root
				var found := Layout.check(window, window.get_visible_rect(), scenes.extra_texts())
				answer["defects"] = found.filter(
						func(d): return not scenes.ignore(order["name"], d[0], d[1]))
			else:
				await scenes.play(order["name"])
				answer["frames"] = scenes.animation_frames(order["name"])
		"list":
			answer = {"screens": scenes.screens(), "animations": scenes.animations()}
	answer["id"] = order["id"]
	var file := FileAccess.open(ANSWER + ".tmp", FileAccess.WRITE)
	file.store_string(JSON.stringify(answer))
	file.close()
	DirAccess.rename_absolute(ANSWER + ".tmp", ANSWER)


func _restart() -> void:
	get_tree().change_scene_to_file(scenes.main_scene())
	await get_tree().scene_changed
	await get_tree().process_frame
	scenes.game = get_tree().current_scene


## What is on the screen, with positions in real pixels of the phone.
func _state() -> Dictionary:
	var window := get_tree().root
	var to_pixels := window.get_final_transform()
	var controls := []
	for item in Layout.controls(window, window.get_visible_rect()):
		var rect: Rect2 = to_pixels * item["rect"]
		var middle := rect.get_center()
		var node: Control = item["node"]
		controls.append({
			"type": item["type"],
			"name": str(node.name),
			"path": str(node.get_path()),
			"text": item["text"],
			"x": middle.x,
			"y": middle.y,
			"width": rect.size.x,
			"height": rect.size.y,
			"disabled": node is BaseButton and node.disabled,
		})
	return {
		"width": window.size.x,
		"height": window.size.y,
		"controls": controls,
		"game": scenes.state(),
	}
