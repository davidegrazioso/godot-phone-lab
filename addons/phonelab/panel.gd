@tool
extends VBoxContainer
## The panel in the editor. It starts phonelab.py, which does the work, and shows what it found.

const PROGRAM := "res://addons/phonelab/phonelab.py"
const OUTCOME := "res://.godot/phonelab_panel.json"  # written by phonelab.py when it ends
const OUTPUT := "res://.godot/phonelab_panel.txt"  # written while it works
const SCENES := "res://tests/phonelab/scenes.gd"  # where the first list of screens is written
const PYTHON_SETTING := "phone_lab/python"
const GUIDE := "https://github.com/davidegrazioso/godot-phone-lab/blob/main/"
const LANGUAGES := ["it", "de", "fr", "es", "pt", "hi", "zh", "ja"]  # besides English

var process_id := -1
var command := ""
var pictures: Array = []

var start_buttons: Array[Button] = []
var stop_button: Button
var only_edit: LineEdit
var against_edit: LineEdit
var status: Label
var welcome: HBoxContainer
var text: TextEdit
var list: ItemList
var preview: TextureRect
var accept_picture: Button
var accept_pictures: Button
var accept_work: Button
var accept_defects: Button
var timer: Timer


func _ready() -> void:
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_vertical = Control.SIZE_EXPAND_FILL
	auto_translate_mode = Node.AUTO_TRANSLATE_MODE_DISABLED  # half in English is worse than all
	custom_minimum_size.y = 280 * EditorInterface.get_editor_scale()
	_register_setting()
	_build()
	_refresh()


func _exit_tree() -> void:
	stop()


## Starts a command of phonelab.py. Returns false if it cannot.
func start(new_command: String, options: PackedStringArray = []) -> bool:
	if is_running():
		return false
	_use_android_sdk_of_the_editor()
	for file in [OUTCOME, OUTPUT]:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(file))
	var arguments := PackedStringArray([
		ProjectSettings.globalize_path(PROGRAM),
		"--project", ProjectSettings.globalize_path("res://"),
		"--godot", OS.get_executable_path(),
		"--panel", ProjectSettings.globalize_path(OUTCOME),
		new_command,
	])
	arguments.append_array(options)
	process_id = OS.create_process(_python(), arguments)
	if process_id <= 0:
		process_id = -1
		_python_is_missing()
		return false
	if new_command != "accept":
		command = new_command
		text.text = ""
		pictures = []
	status.text = "Working: %s..." % new_command
	timer.start()
	_refresh()
	return true


## Stops the tests, with the copies of the game and the simulated phone they started.
func stop() -> void:
	if not is_running():
		return
	if OS.get_name() == "Windows":
		OS.execute("taskkill", ["/T", "/F", "/PID", str(process_id)])
	else:
		OS.execute("pkill", ["-TERM", "-P", str(process_id)])
		OS.kill(process_id)
	if command == "phone":  # what the simulated phone was writing takes 1 or 2 GB
		OS.create_process(_python(), [ProjectSettings.globalize_path(PROGRAM),
				"--project", ProjectSettings.globalize_path("res://"), "tidy"])
	process_id = -1
	timer.stop()
	status.text = "Stopped."
	_refresh()


func is_running() -> bool:
	return process_id > 0


func _on_timer() -> void:
	if FileAccess.file_exists(OUTPUT) and command != "":
		var output := FileAccess.get_file_as_string(OUTPUT)
		if output != text.text and output != "":
			text.text = output
			text.scroll_vertical = text.get_line_count()
	if OS.is_process_running(process_id):
		return
	process_id = -1
	timer.stop()
	_show_outcome()


func _show_outcome() -> void:
	var outcome = null
	if FileAccess.file_exists(OUTCOME):
		outcome = JSON.parse_string(FileAccess.get_file_as_string(OUTCOME))
	if not outcome is Dictionary:
		_python_is_missing()
		_refresh()
		return
	if outcome["summary"] != "":
		text.text = outcome["summary"]
		text.scroll_vertical = 0
	pictures = outcome["pictures"]
	accept_pictures.set_meta("count", pictures.size() + int(outcome["objects"]))
	accept_work.set_meta("count", int(outcome["work"]))
	accept_defects.set_meta("count", int(outcome["defects"]))
	match int(outcome["code"]):
		0:
			status.text = "Done." if pictures.is_empty() else "Done: look at the pictures."
		1:
			status.text = "Done: there is something to look at."
		_:
			status.text = "It could not run: the reason is below."
	if command == "init":
		EditorInterface.get_resource_filesystem().scan()
		if FileAccess.file_exists(SCENES):  # the list to check is the next thing to do
			EditorInterface.edit_script(load(SCENES))
	_refresh()


func _refresh() -> void:
	var busy := is_running()
	for button in start_buttons:
		button.disabled = busy
	stop_button.disabled = not busy
	welcome.visible = not FileAccess.file_exists("res://phonelab.toml")
	list.clear()
	for picture in pictures:
		list.add_item(picture["name"] + ("  (new)" if picture["new"] else ""))
	if list.item_count > 0:
		list.select(0)
		_show_picture(0)
	else:
		preview.texture = null
	accept_picture.disabled = busy or pictures.is_empty()
	accept_pictures.disabled = busy or accept_pictures.get_meta("count", 0) == 0
	accept_work.disabled = busy or accept_work.get_meta("count", 0) == 0
	accept_defects.disabled = busy or accept_defects.get_meta("count", 0) == 0


func _show_picture(index: int) -> void:
	var image := Image.load_from_file(pictures[index]["show"])
	if image != null:
		image.generate_mipmaps()  # or the red frame, which is thin, gets lost when it is small
	preview.texture = ImageTexture.create_from_image(image) if image != null else null


func _open_picture(index: int) -> void:
	OS.shell_open(pictures[index]["show"])


func _accept(what: String, only := "") -> void:
	var options := PackedStringArray([what, "--from", command])
	if only != "":
		options.append_array(["--only", only])
	start("accept", options)


func _accept_selected() -> void:
	var selected := list.get_selected_items()
	if not selected.is_empty():
		_accept("pictures", pictures[selected[0]]["name"])


func _start_screens() -> void:
	start("screens", _only() + PackedStringArray(["--skip-import"]))


func _start_frames() -> void:
	start("frames", _only() + _against() + PackedStringArray(["--skip-import"]))


func _start_phone() -> void:
	start("phone", _only() + _against())


func _only() -> PackedStringArray:
	var wanted := only_edit.text.replace(" ", "")
	return PackedStringArray() if wanted == "" else PackedStringArray(["--only", wanted])


func _against() -> PackedStringArray:
	var version := against_edit.text.strip_edges()
	return PackedStringArray() if version == "" else PackedStringArray(["--against", version])


## The guide in the language of the editor, or in English.
func _open_guide() -> void:
	var language := EditorInterface.get_editor_language().left(2)
	OS.shell_open(GUIDE + ("docs/%s/README.md" % language if language in LANGUAGES else "README.md"))


func _python() -> String:
	return EditorInterface.get_editor_settings().get_setting(PYTHON_SETTING)


func _python_is_missing() -> void:
	status.text = "Phone Lab did not start."
	text.text = (
		"Phone Lab needs Python 3.11 or newer, with Pillow:\n\n"
		+ "    python -m pip install Pillow\n\n"
		+ "If Python is installed, write its full path in Editor Settings > Phone Lab > Python.\n"
		+ "Now it is: %s\n" % _python()
	)


func _register_setting() -> void:
	var settings := EditorInterface.get_editor_settings()
	var usual := "python" if OS.get_name() == "Windows" else "python3"
	if not settings.has_setting(PYTHON_SETTING):
		settings.set_setting(PYTHON_SETTING, usual)
	settings.set_initial_value(PYTHON_SETTING, usual, false)
	settings.add_property_info({
		"name": PYTHON_SETTING,
		"type": TYPE_STRING,
		"hint": PROPERTY_HINT_GLOBAL_FILE,
	})


## The path written in Editor Settings > Export > Android is enough: no need to set it twice.
func _use_android_sdk_of_the_editor() -> void:
	var settings := EditorInterface.get_editor_settings()
	const SETTING := "export/android/android_sdk_path"
	if OS.get_environment("ANDROID_HOME") == "" and settings.has_setting(SETTING):
		var path := str(settings.get_setting(SETTING))
		if path != "":
			OS.set_environment("ANDROID_HOME", path)


# The interface.
func _build() -> void:
	timer = Timer.new()
	timer.wait_time = 0.5
	timer.timeout.connect(_on_timer)
	add_child(timer)

	var bar := HFlowContainer.new()
	add_child(bar)
	start_buttons.append(_button(bar, "Test screens", _start_screens,
			"Layout, pictures and graphics work of every screen, on the PC."))
	start_buttons.append(_button(bar, "Test on phone", _start_phone,
			"Builds a test copy and tries it on the simulated phone. It takes some minutes."))
	start_buttons.append(_button(bar, "Compare speed", _start_frames,
			"Is this version slower than the one written in \"Against\"?"))
	stop_button = _button(bar, "Stop", stop, "Stops the tests.")
	bar.add_child(VSeparator.new())
	only_edit = _edit(bar, "Only", "menu,shop_*",
			"Only these screens, animations or phone tests. Empty: all of them.")
	against_edit = _edit(bar, "Against", "v1.2",
			"An older version to compare speed with: a git tag, branch or commit, or a folder.")
	bar.add_child(VSeparator.new())
	start_buttons.append(_button(bar, "Check this computer", start.bind("doctor"),
			"Says what is missing."))
	_button(bar, "Guide", _open_guide, "Opens the documentation in the browser.")

	welcome = HBoxContainer.new()
	add_child(welcome)
	var hello := Label.new()
	hello.text = "This game has no tests yet."
	welcome.add_child(hello)
	start_buttons.append(_button(welcome, "Create the files", start.bind("init"),
			"Creates phonelab.toml and tests/phonelab, with a first list of your screens."))

	status = Label.new()
	status.text = "The tests use the saved files: save before you start."
	add_child(status)

	var split := HSplitContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	add_child(split)
	text = TextEdit.new()
	text.editable = false
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	text.size_flags_stretch_ratio = 1.4
	text.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	split.add_child(text)

	var side := VBoxContainer.new()
	side.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	split.add_child(side)
	var row := HBoxContainer.new()
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	side.add_child(row)
	list = ItemList.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.tooltip_text = "Pictures that changed, or that have no reference. Double click: full size."
	list.item_selected.connect(_show_picture)
	list.item_activated.connect(_open_picture)
	row.add_child(list)
	preview = TextureRect.new()
	preview.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	preview.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	preview.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	preview.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(preview)

	var accept_bar := HFlowContainer.new()
	side.add_child(accept_bar)
	var title := Label.new()
	title.text = "Accept:"
	accept_bar.add_child(title)
	accept_picture = _button(accept_bar, "This picture", _accept_selected,
			"This picture becomes the reference.")
	accept_pictures = _button(accept_bar, "All pictures", _accept.bind("pictures"),
			"All the pictures in the list become the reference, with their 3D objects.")
	accept_work = _button(accept_bar, "Graphics work", _accept.bind("work"),
			"The graphics work of the last run becomes the reference.")
	accept_defects = _button(accept_bar, "Known defects", _accept.bind("defects"),
			"The defects of the last run are not reported again, until they are fixed.")


func _button(parent: Node, label: String, action: Callable, tip: String) -> Button:
	var button := Button.new()
	button.text = label
	button.tooltip_text = tip
	button.pressed.connect(action)
	parent.add_child(button)
	return button


func _edit(parent: Node, label: String, example: String, tip: String) -> LineEdit:
	var title := Label.new()
	title.text = label
	parent.add_child(title)
	var edit := LineEdit.new()
	edit.placeholder_text = example
	edit.tooltip_text = tip
	edit.custom_minimum_size.x = 130 * EditorInterface.get_editor_scale()
	parent.add_child(edit)
	return edit
