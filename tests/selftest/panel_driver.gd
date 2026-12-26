@tool
extends EditorPlugin
## Used by selftest.py: presses the buttons of the panel in a real editor and says what happened.
## With PHONELAB_SHOT set, it also saves a picture of the panel and one of the whole editor.

var panel: Node


func _enter_tree() -> void:
	_run()


func _run() -> void:
	while EditorInterface.get_resource_filesystem().is_scanning() or panel == null:
		await get_tree().create_timer(0.5).timeout
		for node in get_tree().root.find_children("*", "VBoxContainer", true, false):
			var script: Script = node.get_script()
			if script != null and script.resource_path.ends_with("phonelab/panel.gd"):
				panel = node
	await get_tree().create_timer(2.0).timeout
	panel.get_parent().make_visible()
	_say("the panel is there", panel.is_visible_in_tree())
	_say("a game with tests is not offered the files", not panel.welcome.visible)

	_press("Check this computer")
	var all_off: bool = panel.start_buttons.all(func(button): return button.disabled)
	_say("buttons off while it works", all_off and not panel.stop_button.disabled)
	await _finished()
	_say("it checks the computer", panel.text.text.contains("PC tests: ready"))

	_press("Test screens")
	await _finished()
	_say("it shows the summary", panel.text.text.contains("CHANGED FROM THE REFERENCE"))
	var two_shown: bool = panel.pictures.size() == 2 and panel.preview.texture != null
	_say("it shows the pictures that changed", two_shown)
	var shot := OS.get_environment("PHONELAB_SHOT")
	if shot != "":
		EditorInterface.set_main_screen_editor("2D")
		await get_tree().create_timer(1.5).timeout
		var image := get_tree().root.get_texture().get_image()
		image.save_png(shot.path_join("editor.png"))
		image.get_region(Rect2i(panel.get_global_rect())).save_png(shot.path_join("panel.png"))

	_press("This picture")
	await _finished()
	_say("it accepts one picture", panel.pictures.size() == 1)
	_press("All pictures")
	await _finished()
	var none_left: bool = panel.pictures.is_empty() and panel.accept_pictures.disabled
	_say("it accepts all the pictures", none_left)
	_press("Test screens")
	await _finished()
	_say("nothing is left to look at", panel.text.text.contains("ALL OK"))

	_press("Test screens")
	await get_tree().create_timer(2.0).timeout
	_press("Stop")
	_say("it stops the tests", not panel.is_running() and not panel.start_buttons[0].disabled)

	var settings := FileAccess.open("res://phonelab.toml", FileAccess.WRITE)
	settings.store_string("wrong = 1")
	settings.close()
	_press("Test screens")
	await _finished()
	_say("it says why it could not run", panel.text.text.contains("unknown setting"))

	DirAccess.remove_absolute("res://phonelab.toml")
	panel._refresh()
	_say("a game without tests is offered the files", panel.welcome.visible)
	_press("Create the files")
	await _finished()
	var made := FileAccess.file_exists("res://phonelab.toml")
	_say("it creates the files", made and not panel.welcome.visible)

	EditorInterface.get_editor_settings().set_setting("phone_lab/python", "no-such-python")
	_press("Test screens")
	if panel.is_running():
		await _finished()
	_say("it explains that Python is missing", panel.text.text.contains("needs Python 3.11"))
	print("PANEL END")
	get_tree().quit()


func _press(label: String) -> void:
	for button in panel.find_children("*", "Button", true, false):
		if button.text == label:
			if button.disabled:
				_say("button can be pressed: " + label, false)
			button.pressed.emit()
			return
	_say("there is a button " + label, false)


func _finished() -> void:
	while panel.is_running():
		await get_tree().create_timer(0.2).timeout


func _say(what: String, ok: bool) -> void:
	print("PANEL %s %s" % ["ok" if ok else "FAILED", what])
