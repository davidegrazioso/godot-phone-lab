extends Node3D
## A small world in 3D, used by selftest.py: boxes on a floor, a lamp that makes shadows, a sign,
## a coin to touch, a text on the screen, and a map in a viewport of its own with a button in it.

const BOXES := 5

var boxes: Array[MeshInstance3D] = []
var coins := 0
var maps := 0
var score := Label.new()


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
	_mesh("Floor", self, PlaneMesh.new(), Color(0.3, 0.5, 0.35)).scale = Vector3(8, 1, 8)
	for i in BOXES:
		var box := _mesh("Box%d" % i, self, BoxMesh.new(), Color.from_hsv(i / 5.0, 0.7, 0.9))
		box.position = Vector3(i % 5 - 2.0, 0.6, floorf(i / 5.0) * 0.1)
		box.scale = Vector3.ONE * 0.7
		boxes.append(box)
	var sign_post := Label3D.new()
	sign_post.name = "Sign"
	sign_post.text = "EXIT"
	sign_post.font_size = 96
	sign_post.position = Vector3(0, 1.0, -3)
	add_child(sign_post)
	_coin(Vector3(0, 0.6, 3))
	_map(Rect2(440, 120, 240, 240))
	score.name = "Score"
	score.position = Vector2(40, 40)
	score.add_theme_font_size_override("font_size", 48)
	add_child(score)
	_show_score()


func turn(angle: float) -> void:
	for box in boxes:
		box.rotation.y = angle


func _coin(place: Vector3) -> void:
	var coin := Area3D.new()
	coin.name = "Coin"
	coin.position = place
	add_child(coin)
	var shape := CollisionShape3D.new()
	shape.shape = SphereShape3D.new()
	coin.add_child(shape)
	_mesh("Gold", coin, SphereMesh.new(), Color.GOLD)
	coin.input_event.connect(func(_camera, event, _position, _normal, _shape):
		if event is InputEventMouseButton and event.pressed:
			coins += 1
			_show_score())


func _map(place: Rect2) -> void:
	var frame := SubViewportContainer.new()
	frame.stretch = true
	frame.position = place.position
	frame.size = place.size
	add_child(frame)
	var inside := SubViewport.new()
	frame.add_child(inside)
	var button := Button.new()
	button.name = "OpenMap"
	button.text = "Map"
	button.position = Vector2(120, 150)
	button.size = Vector2(100, 60)
	button.pressed.connect(func(): maps += 1)
	inside.add_child(button)


func _show_score() -> void:
	score.text = "Coins: %d" % coins


func _mesh(node_name: String, parent: Node, mesh: Mesh, color: Color) -> MeshInstance3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	var node := MeshInstance3D.new()
	node.name = node_name
	node.mesh = mesh
	node.material_override = material
	parent.add_child(node)
	return node
