@tool
extends EditorPlugin
## Adds the Phone Lab panel to the editor.

const Panel_ := preload("res://addons/phonelab/panel.gd")

var _dock: EditorDock


func _enter_tree() -> void:
	_dock = EditorDock.new()
	_dock.title = "Phone Lab"
	_dock.layout_key = "phone_lab"
	_dock.default_slot = EditorDock.DOCK_SLOT_BOTTOM
	_dock.available_layouts = EditorDock.DOCK_LAYOUT_HORIZONTAL | EditorDock.DOCK_LAYOUT_FLOATING
	_dock.add_child(Panel_.new())
	add_dock(_dock)


func _exit_tree() -> void:
	remove_dock(_dock)
	_dock.queue_free()
