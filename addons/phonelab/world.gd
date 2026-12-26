extends RefCounted
## What a screen shows of the 3D world: where its objects and texts are on the screen, seen from the
## camera in use. Everything comes from the nodes, so it also works without a window.

const MOST_OBJECTS := 400  # of a screen with more of them, only the largest are kept
const SAMPLES: Array[Vector2] = [  # points of a text that are looked at, from its middle
	Vector2.ZERO, Vector2(-0.9, -0.6), Vector2(-0.9, 0.6), Vector2(-0.45, 0.0),
	Vector2(0.45, 0.0), Vector2(0.9, -0.6), Vector2(0.9, 0.6),
]


## The texts written inside the world: a list of {node, text, rect, hidden}. hidden is the part of
## the text, from 0 to 1, that is behind something else.
static func texts(viewport: Viewport) -> Array:
	var camera := viewport.get_camera_3d()
	var found: Array = []
	if camera == null:
		return found
	var area := viewport.get_visible_rect()
	var obstacles: Array = []
	for label: Label3D in _shown(viewport, camera, "Label3D"):
		var text: String = label.atr(label.text)
		if text.strip_edges() == "" or label.modulate.a < 0.1 or _is_seen_from_behind(label, camera):
			continue
		var place := _turned_to_camera(label, camera)
		var rect := _on_screen(camera, area, place, _box(label))
		if rect.size.y < 2.0 or not rect.intersects(area):
			continue
		if obstacles.is_empty() and not label.no_depth_test:
			obstacles = _obstacles(viewport, camera)
		var hidden := 0.0 if label.no_depth_test else _hidden_part(label, camera, place, obstacles)
		if hidden < 1.0:
			found.append({"node": label, "text": text, "rect": rect, "hidden": hidden})
	return found


## The objects on the screen: {path: [x, y, width, height]}, in hundredths of the screen.
## Particles are left out, because they are never twice in the same place.
static func objects(viewport: Viewport, game: Node) -> Dictionary:
	var camera := viewport.get_camera_3d()
	if camera == null:
		return {}
	var area := viewport.get_visible_rect()
	var found: Array = []
	for node: GeometryInstance3D in _shown(viewport, camera, "GeometryInstance3D"):
		if node is GPUParticles3D or node is CPUParticles3D:
			continue
		var rect := _on_screen(camera, area, _turned_to_camera(node, camera), _box(node))
		rect = rect.intersection(area)
		if rect.size.x >= 1.0 and rect.size.y >= 1.0:
			found.append([rect.get_area(), _stable_path(node, game), rect])
	if found.size() > MOST_OBJECTS:
		found.sort_custom(func(a, b): return a[0] > b[0])
		found.resize(MOST_OBJECTS)
	var out := {}
	for item in found:
		var rect: Rect2 = item[2]
		var middle := (rect.get_center() - area.position) / area.size * 100.0
		var size := rect.size / area.size * 100.0
		out[item[1]] = [
			snappedf(middle.x, 0.1), snappedf(middle.y, 0.1),
			snappedf(size.x, 0.1), snappedf(size.y, 0.1),
		]
	return out


## The nearest 3D node on the screen with that name or path, * included, for the phone tests.
## Returns {} or {node, rect}, where rect goes around everything that the node contains.
static func find(viewport: Viewport, wanted: String) -> Dictionary:
	var camera := viewport.get_camera_3d()
	if camera == null:
		return {}
	var area := viewport.get_visible_rect()
	var eye := camera.get_camera_transform().origin
	var best := {}
	var nearest := INF
	for node: Node3D in _shown(viewport, camera, "Node3D"):
		if not (str(node.name).match(wanted) or str(node.get_path()).match(wanted)):
			continue
		var rect := Rect2()
		for shape: GeometryInstance3D in _with_children(node):
			var one := _on_screen(camera, area, _turned_to_camera(shape, camera), _box(shape))
			if one.has_area():
				rect = rect.merge(one) if rect.has_area() else one
		var distance := eye.distance_squared_to(node.global_position)
		if rect.has_area() and area.has_point(rect.get_center()) and distance < nearest:
			nearest = distance
			best = {"node": node, "rect": rect}
	return best


## The first object of a world that nobody can see, because there is no camera. Null if all is well.
static func object_without_camera(viewport: Viewport) -> Node:
	if viewport.get_camera_3d() != null:
		return null
	var all := _shown(viewport, null, "GeometryInstance3D")
	return null if all.is_empty() else all[0]


## The visible nodes of that class, without going into the other viewports.
static func _shown(node: Node, camera: Camera3D, wanted: String, found: Array[Node] = []
		) -> Array[Node]:
	for child in node.get_children():
		if child is Viewport or (child is Node3D and not child.visible):
			continue
		if child.is_class(wanted) and _is_drawn(child, camera):
			found.append(child)
		_shown(child, camera, wanted, found)
	return found


static func _is_drawn(node: Node, camera: Camera3D) -> bool:
	if not node is GeometryInstance3D:
		return true
	if node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
		return false
	return node.transparency < 0.9 and (camera == null or node.layers & camera.cull_mask != 0)


static func _with_children(node: Node3D) -> Array[Node]:
	var all := _shown(node, null, "GeometryInstance3D")
	if node is GeometryInstance3D:
		all.append(node)
	return all


## The rectangle around a box of the world, on the screen. Empty if it is all behind the camera.
static func _on_screen(camera: Camera3D, area: Rect2, place: Transform3D, box: AABB) -> Rect2:
	var to_camera := camera.get_camera_transform().affine_inverse() * place
	var lens := camera.get_camera_projection()
	var corners: Array[Vector3] = []
	for i in 8:
		corners.append(to_camera * box.get_endpoint(i))
	var front: Array[Vector3] = []
	for i in 8:
		if -corners[i].z >= camera.near:
			front.append(corners[i])
		for step: int in [1, 2, 4]:  # where the sides of the box go behind the camera
			var other: int = i ^ step
			if other > i and (-corners[i].z >= camera.near) != (-corners[other].z >= camera.near):
				var part := (-camera.near - corners[i].z) / (corners[other].z - corners[i].z)
				front.append(corners[i].lerp(corners[other], part))
	var rect := Rect2()
	for i in front.size():
		var seen := lens * Vector4(front[i].x, front[i].y, front[i].z, 1.0)
		var point := Vector2(seen.x / seen.w + 1.0, 1.0 - seen.y / seen.w) * 0.5
		point = area.position + point * area.size
		rect = Rect2(point, Vector2.ZERO) if i == 0 else rect.expand(point)
	return rect


## The size of an object. The texts and pictures that always face the camera say that they take all
## the room they may need when they turn, which is much more: for them it comes from their mesh.
static func _box(node: GeometryInstance3D) -> AABB:
	if ((node is Label3D or node is SpriteBase3D)
			and node.billboard != BaseMaterial3D.BILLBOARD_DISABLED):
		var mesh: TriangleMesh = node.generate_triangle_mesh()
		var corners := mesh.get_faces() if mesh != null else PackedVector3Array()
		if not corners.is_empty():
			var box := AABB(corners[0], Vector3.ZERO)
			for corner in corners:
				box = box.expand(corner)
			return box
	return node.get_aabb()


## Texts and pictures that always face the camera, or always have the same size, as they are drawn.
static func _turned_to_camera(node: Node3D, camera: Camera3D) -> Transform3D:
	var place := node.global_transform
	if not (node is Label3D or node is SpriteBase3D):
		return place
	var view := camera.get_camera_transform()
	var size := place.basis.get_scale()
	if node.billboard == BaseMaterial3D.BILLBOARD_ENABLED:
		place.basis = view.basis.orthonormalized() * Basis.from_scale(size)
	elif node.billboard == BaseMaterial3D.BILLBOARD_FIXED_Y:
		var right := Vector3.UP.cross(view.basis.z)
		if right.length() > 0.001:
			right = right.normalized()
			place.basis = (Basis(right, Vector3.UP, right.cross(Vector3.UP))
					* Basis.from_scale(size))
	if node.fixed_size:
		var lens := camera.get_camera_projection()
		var far := -(view.affine_inverse() * place.origin).z
		if camera.projection == Camera3D.PROJECTION_ORTHOGONAL:
			far = 1.0 / lens.y.y
		place.basis *= Basis.from_scale(Vector3.ONE * maxf(far, 0.001))
	return place


static func _is_seen_from_behind(label: Label3D, camera: Camera3D) -> bool:
	if label.double_sided or label.billboard != BaseMaterial3D.BILLBOARD_DISABLED:
		return false
	var to_eye := camera.get_camera_transform().origin - label.global_position
	return label.global_basis.z.dot(to_eye) < 0.0


## The meshes that can hide a text: not the transparent ones, nor those that a skeleton moves.
static func _obstacles(viewport: Viewport, camera: Camera3D) -> Array:
	return _shown(viewport, camera, "MeshInstance3D").filter(func(node):
		if node.mesh == null or node.skin != null or node.transparency > 0.0:
			return false
		for i in node.mesh.get_surface_count():
			var material: Material = node.get_active_material(i)
			if (material is BaseMaterial3D
					and material.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED):
				return false
		return true)


static func _hidden_part(
		label: Label3D, camera: Camera3D, place: Transform3D, obstacles: Array) -> float:
	var box := _box(label)
	var hidden := 0
	for sample in SAMPLES:
		var half := Vector3(sample.x * box.size.x, sample.y * box.size.y, 0.0) * 0.5
		var point := place * (box.get_center() + half)
		var eye := camera.project_ray_origin(camera.unproject_position(point))
		# a little before the text, because it is often written on something
		if _something_between(eye, eye.lerp(point, 0.99), obstacles):
			hidden += 1
	return hidden / float(SAMPLES.size())


static func _something_between(from: Vector3, to: Vector3, obstacles: Array) -> bool:
	for node: MeshInstance3D in obstacles:
		var inside := node.global_transform.affine_inverse()
		var a := inside * from
		var b := inside * to
		if node.get_aabb().grow(0.001).intersects_segment(a, b) == null:
			continue
		var triangles := node.mesh.generate_triangle_mesh()
		if triangles != null and not triangles.intersect_segment(a, b).is_empty():
			return true
	return false


## The path from the main scene, or from the screen for what is next to it. The engine numbers the nodes without a name in a way that changes:
## here they get the number they have among those of the same kind.
static func _stable_path(node: Node, game: Node) -> String:
	var parts: PackedStringArray = []
	while node != null and node != game and not node is Viewport:
		var name := str(node.name)
		if name.begins_with("@"):
			var kind := name.get_slice("@", 1)
			var number := 1
			for other in node.get_parent().get_children():
				if other == node:
					break
				if str(other.name).begins_with("@" + kind + "@"):
					number += 1
			name = "%s %d" % [kind, number]
		parts.append(name)
		node = node.get_parent()
	parts.reverse()
	return "/".join(parts)
