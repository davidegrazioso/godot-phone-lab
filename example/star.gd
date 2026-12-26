extends BaseButton
## A falling star: touch it before it leaves the field.

var speed := 260.0


func _init() -> void:
	size = Vector2(120, 120)
	pivot_offset = size / 2.0


func _draw() -> void:
	var points := PackedVector2Array()
	for i in 10:
		var radius := 56.0 if i % 2 == 0 else 24.0
		points.append(size / 2.0 + Vector2.UP.rotated(i * PI / 5.0) * radius)
	draw_colored_polygon(points, Color("ffd34d"))
