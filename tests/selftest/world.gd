extends Node3D
## A small world in 3D, used by selftest.py: boxes on a floor, a lamp that makes shadows, a text.

const BOXES := 5

var boxes: Array[MeshInstance3D] = []


func _ready() -> void:
	var camera := Camera3D.new()
	add_child(camera)
	camera.look_at_from_position(Vector3(0, 7, 9), Vector3.ZERO)
	var lamp := OmniLight3D.new()
	lamp.position = Vector3(2, 5, 1)
	lamp.omni_range = 16.0
	lamp.light_energy = 4.0
	lamp.shadow_enabled = true
	add_child(lamp)
	_mesh(PlaneMesh.new(), Color(0.3, 0.5, 0.35)).scale = Vector3(8, 1, 8)
	for i in BOXES:
		var box := _mesh(BoxMesh.new(), Color.from_hsv(i / float(BOXES), 0.7, 0.9))
		box.position = Vector3(i % 5 - 2.0, 0.6, floorf(i / 5.0) * 0.1)
		box.scale = Vector3.ONE * 0.7
		boxes.append(box)
	var label := Label.new()
	label.text = "Level 1"
	label.position = Vector2(40, 40)
	label.add_theme_font_size_override("font_size", 48)
	add_child(label)


func turn(angle: float) -> void:
	for box in boxes:
		box.rotation.y = angle


func _mesh(mesh: Mesh, color: Color) -> MeshInstance3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = material
	add_child(node)
	return node
