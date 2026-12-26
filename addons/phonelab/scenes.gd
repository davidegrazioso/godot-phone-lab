extends RefCounted
## Base of the file where a game tells Phone Lab which screens and animations it has.
## Make your own that starts with:  extends "res://addons/phonelab/scenes.gd"
## The same file is used on the PC and, inside the test copy of the game, on the simulated phone.

## The scene tree and the running game (the main scene). Phone Lab sets them before every call.
var tree: SceneTree
var game: Node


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
