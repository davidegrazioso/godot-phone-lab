extends RefCounted
## Base of the file where a game tells Phone Lab which screens and animations it has.
## Make your own that starts with:  extends "res://addons/phonelab/scenes.gd"
## The same file is used on the PC and, inside the test copy of the game, on the simulated phone.

## The scene tree and the running game (the main scene). Phone Lab sets them before every call.
var tree: SceneTree
var game: Node
## The step of the physics at which the game opened: play_then_stop() counts from here.
var since := 0
var _added := {}  # at which step of the physics each node appeared, by its id


## The scene to test. By default, the main scene of the project.
func main_scene() -> String:
	return ProjectSettings.get_setting("application/run/main_scene")


## Names of the screens to check. Use only letters, digits, "_" and "-": they become file names.
func screens() -> Array:
	return []


## Puts the game on that screen. The game has just been started, so nothing is left from the screen
## before. Everything random must use a fixed seed, or the picture changes at every run.
## It can use await.
func prepare(_screen: String) -> void:
	pass


## For prepare(): opens another scene in place of the main one. Games that change scene with
## change_scene_to_file() need it, because on the PC the game runs inside a viewport.
func open_scene(path: String) -> void:
	var place := game.get_parent()
	var current := tree.current_scene == game
	place.remove_child(game)
	game.queue_free()
	game = load(path).instantiate()
	place.add_child(game)
	if current:
		tree.current_scene = game
	await tree.process_frame


## For prepare(): shows a page that the game keeps hidden, and hides those in its way.
## They are paths of nodes, from the root of the scene.
func open_page(page: String, in_its_way: Array = []) -> void:
	for other in in_its_way:
		game.get_node(other).hide()
	game.get_node(page).show()


## For prepare(): waits until the game adds a node with that name, such as a level that opens when
## a button is pressed, and returns it.
func wait_for_node(name: String) -> Node:
	var node := tree.root.find_child(name, true, false)
	while node == null or not node.name.match(name):
		node = await tree.node_added
	if not node.is_node_ready():
		await node.ready
	since = _added.get(node.get_instance_id(), Engine.get_physics_frames())
	return node


## Phone Lab calls these two: the first before the game opens, the second for each new node.
func forget_nodes() -> void:
	_added.clear()


func remember_node(node: Node) -> void:
	_added[node.get_instance_id()] = Engine.get_physics_frames()


## For prepare(): lets the game go on for that many seconds, counted from when it opened or from the
## node of wait_for_node(), and stops it there. In a game that moves by itself, such as one with
## physics, this makes the picture the same at every run also on the phone, because what is counted
## are the steps of the physics and not the time of the clock.
func play_then_stop(seconds: float) -> void:
	var last := since + roundi(seconds * Engine.physics_ticks_per_second)
	while Engine.get_physics_frames() < last:
		await tree.physics_frame
	tree.paused = true


## Frames to wait after prepare() before looking at the screen (60 are one second).
func settle_frames(_screen: String) -> int:
	return 10


## Names of the animations whose smoothness is measured.
func animations() -> Array:
	return []


## Starts an animation. The game has just been started. It can use await.
func play(_animation: String) -> void:
	pass


## How long to measure an animation, in frames (60 are one second).
func animation_frames(_animation: String) -> int:
	return 120


## Changes the language of the game.
func set_language(language: String) -> void:
	TranslationServer.set_locale(language)


## Texts the game draws by itself in _draw(), which Phone Lab cannot see on its own.
## A list of {"text": String, "rect": Rect2}, with the rectangle in viewport coordinates.
func extra_texts() -> Array:
	return []


## Return true for a defect that is there on purpose.
## kind and what are the two parts shown in the summary.
func ignore(_screen: String, _kind: String, _what: String) -> bool:
	return false


## Anything the phone tests want to know about the game: score, page, lives...
## Only values that fit in JSON.
func state() -> Dictionary:
	return {}
