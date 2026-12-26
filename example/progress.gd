extends Node
## The best score, kept between one run of the game and the next.

const PATH := "user://progress.json"
var best := 0


func _ready() -> void:
	if FileAccess.file_exists(PATH):
		var saved = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		if saved is Dictionary:
			best = int(saved.get("best", 0))


func record(score: int) -> bool:
	if score <= best:
		return false
	best = score
	var file := FileAccess.open(PATH, FileAccess.WRITE)
	file.store_string(JSON.stringify({"best": best}))
	return true
