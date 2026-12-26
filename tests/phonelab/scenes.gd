extends "res://addons/phonelab/scenes.gd"
## The screens and animations of Star Catch, the example game.


func screens() -> Array:
	return ["menu", "game", "results", "results_new_best"]


func prepare(screen: String) -> void:
	match screen:
		"menu":
			game.show_page("menu")
		"game":
			game.start(7)      # always the same stars
			game.set_process(false)
			await tree.process_frame      # the field has its size only after a frame
			for i in 5:
				game.add_star()
				game.get_node("%Field").get_child(i).position.y = 150.0 * i
			game.score = 12
			game.refresh()
		"results", "results_new_best":
			game.score = 123
			game.show_page("results")
			game.get_node("%NewBest").visible = screen == "results_new_best"


func animations() -> Array:
	return ["falling_stars"]


func play(_animation: String) -> void:
	game.start(7)


func animation_frames(_animation: String) -> int:
	return 240


## Read by the tests on the phone.
func state() -> Dictionary:
	return {
		"page": game.current_page(),
		"score": game.score,
		"time_left": game.time_left,
		"best": tree.root.get_node("Progress").best,
	}
