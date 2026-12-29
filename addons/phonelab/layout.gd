extends RefCounted
## Finds layout defects on the screen shown now, from the position of its nodes and not from the
## picture: texts and buttons outside the screen, texts that leave their box, cut texts, overlaps,
## missing characters. The texts written inside a 3D world are checked in the same way.

const World := preload("res://addons/phonelab/world.gd")
const FAINT := 0.1  # nodes more transparent than this do not count


## Returns a list of [kind, what].
## cameras: the parts of the screen that a camera takes away, in the coordinates of the viewport.
static func check(root: Viewport, extra_texts: Array = [], cameras: Array = []) -> Array:
	var area := root.get_visible_rect()
	var items := _items(root)
	var found: Array = []
	var lost := World.object_without_camera(root)
	if lost != null:
		found.append(["3D world without a camera", _short(str(lost.name))])
	for text in extra_texts:
		items.append({
			"type": "text",
			"node": null,
			"text": str(text["text"]),
			"rect": text["rect"],
			"scrolls": false,
		})
	var texts: Array = []  # texts and buttons that nothing drawn later has covered
	var buttons: Array = []
	var boxes: Array = []
	for item in items:
		var rect: Rect2 = item["rect"]
		if item["type"] == "box" or item["type"] == "button":
			if item["solid"]:
				texts = texts.filter(func(t): return not _covers(rect, t["rect"]))
				boxes = boxes.filter(func(b): return not _covers(rect, b["rect"]))
			if item["blocks"]:
				buttons = buttons.filter(func(b): return not _covers(rect, b["rect"]))
			boxes.append(item)
		if item["type"] == "button":
			buttons.append(item)
			if not item["scrolls"] and not area.grow(1.0).encloses(rect):
				found.append(["button outside the screen", item["text"]])
		if item["type"] != "text":
			continue
		texts.append(item)
		for problem in item.get("problems", []):
			found.append([problem, _short(item["text"])])
		if item["scrolls"]:
			continue
		if not area.grow(1.0).encloses(rect):
			found.append(["text outside the screen", _short(item["text"])])
			continue
		var box = _box_of(rect, boxes)
		if box != null and not box.grow(2.0).encloses(rect):
			found.append(["text leaves its box", _short(item["text"])])
	for i in texts.size():
		for other in texts.slice(i + 1):
			if (texts[i]["text"] != other["text"]
					and _overlap(texts[i]["rect"], other["rect"], 0.12)):
				found.append(["texts overlap", _pair(texts[i], other)])
		for button in buttons:
			if (not _same_family(texts[i]["node"], button["node"])
					and _overlap(texts[i]["rect"], button["rect"], 0.1)):
				found.append(["text and button overlap", _pair(texts[i], button)])
	for i in buttons.size():
		for other in buttons.slice(i + 1):
			if (not buttons[i]["node"].is_ancestor_of(other["node"])
					and _overlap(buttons[i]["rect"], other["rect"], 0.02)):
				found.append(["buttons overlap", _pair(buttons[i], other)])
	for touch in _touch_buttons(root):
		if touch["alpha"] < FAINT:
			continue
		if not area.grow(1.0).encloses(touch["rect"]):
			found.append(["button outside the screen", touch["text"]])
		touch["scrolls"] = false
		buttons.append(touch)
	for camera in cameras:
		found.append_array(_under(camera, texts, buttons))
	for inner in _inner_viewports(root):  # each one is a small screen of its own
		var place = _place_of(inner)
		found.append_array(check(inner, [], [] if place == null else cameras.map(
				func(camera): return place.affine_inverse() * camera)))
	return found


## What a camera hides. A text loses its letters even when only a small part of it is there. Of a
## button counts how much is left to touch: one as large as the screen works all the same.
static func _under(camera: Rect2, texts: Array, buttons: Array) -> Array:
	var found: Array = []
	for text in texts:
		if not text["scrolls"] and _overlap(text["rect"], camera, 0.1):
			found.append(["text under the camera", _short(text["text"])])
	for button in buttons:
		var hidden: Rect2 = button["rect"].intersection(camera)
		if not button["scrolls"] and hidden.get_area() > 0.1 * button["rect"].get_area():
			found.append(["button under the camera", button["text"]])
	return found


## The language files that lack a text other languages have. Returns a list of [kind, what].
static func check_translations(language: String) -> Array:
	var keys := {}
	var mine := {}
	for locale in TranslationServer.get_loaded_locales():
		var translation := TranslationServer.get_translation_object(locale)
		if translation == null:
			continue
		for key in translation.get_message_list():
			keys[key] = true
			if locale.get_slice("_", 0) == language.get_slice("_", 0):
				mine[key] = true
	if mine.is_empty():  # nothing to compare with: the game does not use Godot translations for it
		return []
	var missing := keys.keys().filter(func(key): return not mine.has(key))
	return missing.map(func(key): return ["missing translation", _short(str(key))])


## Every visible button and text, for the phone tests: they use it to know where to touch.
static func controls(root: Viewport) -> Array:
	var items := _items(root).filter(func(item): return item["type"] != "box")
	items.append_array(_touch_buttons(root))
	for inner in _inner_viewports(root):
		var place = _place_of(inner)
		if place == null:
			continue
		for item in controls(inner):
			item["rect"] = place * item["rect"]
			items.append(item)
	return items


## From the coordinates of a viewport to those of the one it is in. Null if it is shown somewhere in
## the world, and not as a part of the screen.
static func _place_of(inner: SubViewport) -> Variant:
	var frame := inner.get_parent() as SubViewportContainer
	if frame == null:
		return null
	var place := frame.get_global_transform_with_canvas()
	if frame.stretch:
		place = place.scaled_local(frame.size / inner.get_visible_rect().size)
	return place


## Everything on the screen, in the order in which it is drawn: the 3D world is under the rest.
static func _items(root: Viewport) -> Array:
	var items: Array = []
	for text in World.texts(root):
		var problems := _missing_characters(_font_of(text["node"]), text["text"])
		if text["hidden"] > 0.0:
			problems.append("text partly hidden by an object")
		items.append(_text(text["node"], text["text"], text["rect"], false, problems))
	_collect(root, root.get_visible_rect(), 1.0, items)
	return items


## The buttons made for fingers (TouchScreenButton), which many games use to walk and to jump. They
## are often large, transparent and over other things, so they are only looked at for their place.
static func _touch_buttons(node: Node, alpha := 1.0, found: Array = []) -> Array:
	if ((node is CanvasItem or node is CanvasLayer or (node is Window and node.get_parent() != null))
			and not node.visible):
		return found
	if node is CanvasItem:
		alpha *= node.modulate.a
	if node is TouchScreenButton:
		var rect := Rect2()
		if node.texture_normal != null:
			rect.size = node.texture_normal.get_size()
		if node.shape != null:
			var middle := rect.size * 0.5 if node.shape_centered else Vector2.ZERO
			rect = node.shape.get_rect()
			rect.position += middle
		if rect.has_area():
			found.append({
				"type": "button",
				"node": node,
				"text": str(node.name),
				"rect": node.get_global_transform_with_canvas() * rect,
				"alpha": alpha,
			})
	for child in node.get_children():
		if not child is SubViewport:
			_touch_buttons(child, alpha, found)
	return found


## The viewports inside this one that are shown now.
static func _inner_viewports(node: Node) -> Array[SubViewport]:
	var found: Array[SubViewport] = []
	for child in node.get_children():
		if child is SubViewport:
			if child.render_target_update_mode != SubViewport.UPDATE_DISABLED:
				found.append(child)
		elif not ((child is CanvasItem or child is Node3D or child is CanvasLayer
				or child is Window) and not child.visible):
			found.append_array(_inner_viewports(child))
	return found


static func _font_of(label: Label3D) -> Font:
	if label.font != null:
		return label.font
	return ThemeDB.get_project_theme().default_font if (ThemeDB.get_project_theme() != null
			and ThemeDB.get_project_theme().default_font != null) else ThemeDB.fallback_font


static func _collect(
		node: Node, clip: Rect2, alpha: float, items: Array, scrolls := false) -> void:
	if node is CanvasLayer and not node.visible:
		return
	if node is Window and node.get_parent() != null and not node.visible:
		return
	if node is CanvasItem:
		if not node.visible:
			return
		alpha *= node.modulate.a
		if alpha < FAINT:
			return
	if node is Control:
		var rect: Rect2 = node.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, node.size)
		var seen := rect.intersection(clip) if scrolls else rect
		if seen.size.x >= 1.0 and seen.size.y >= 1.0:
			_describe(node, seen, clip, alpha, items, scrolls)
		if node.clip_contents or node is ScrollContainer:
			clip = clip.intersection(rect)
			scrolls = true
	for child in _in_draw_order(node):
		if not child is SubViewport:
			_collect(child, clip, alpha, items, scrolls)


## Layers above the others come later, as on the screen.
static func _in_draw_order(node: Node) -> Array:
	var children := node.get_children()
	var layers := children.filter(func(c): return c is CanvasLayer and c.layer > 0)
	if layers.is_empty():
		return children
	layers.sort_custom(func(a, b): return a.layer < b.layer)
	return children.filter(func(c): return not c in layers) + layers


## Adds what the node shows. seen is the part of it that is not cut away by a scroll area.
static func _describe(node: Control, seen: Rect2, clip: Rect2, alpha: float, items: Array,
		scrolls: bool) -> void:
	if node is BaseButton:
		_describe_button(node, seen, alpha, items, scrolls)
	elif node is Label:
		if node.text.strip_edges() != "":
			var place: Rect2 = node.get_global_transform_with_canvas() * _label_bounds(node)
			if scrolls:
				place = place.intersection(clip)
			items.append(_text(node, node.atr(node.text), place, scrolls, _label_problems(node)))
	elif node is RichTextLabel:
		var text: String = node.get_parsed_text()
		if text.strip_edges() != "":
			var problems := _missing_characters(node.get_theme_font("normal_font"), text)
			if (not node.scroll_active and not node.fit_content
					and node.get_content_height() > node.size.y + 1.0):
				problems.append("text is cut")
			items.append(_text(node, text, seen, scrolls, problems))
	elif node is ColorRect:
		items.append(_box(node, seen, node.color.a * alpha > 0.9))
	elif node is Panel or node is PanelContainer:
		items.append(_box(node, seen, alpha > 0.9 and _is_solid(node.get_theme_stylebox("panel"))))
	elif node is NinePatchRect:
		items.append(_box(node, seen, alpha > 0.9))


static func _describe_button(node: BaseButton, seen: Rect2, alpha: float, items: Array,
		scrolls: bool) -> void:
	var item := _box(node, seen, false)
	item["type"] = "button"
	item["text"] = _short(str(node.name))
	item["scrolls"] = scrolls
	items.append(item)
	if not node is Button:
		return
	var style: StyleBox = node.get_theme_stylebox("normal")
	item["solid"] = alpha > 0.9 and not node.flat and _is_solid(style)
	if node.text == "":
		return
	var text: String = node.atr(node.text)
	item["text"] = _short(text)
	var font: Font = node.get_theme_font("font")
	var problems := _missing_characters(font, text)
	var room: float = node.size.x - style.get_minimum_size().x
	if _shortens(node) and _width(font, text, node.get_theme_font_size("font_size")) > room + 1.0:
		problems.append("text is cut")
	# the text of a button cannot leave it: the button grows, or the text is cut
	var middle := seen.grow(-minf(seen.size.x, seen.size.y) * 0.2)
	items.append(_text(node, text, middle, scrolls, problems))


static func _label_problems(label: Label) -> Array:
	var text := label.atr(label.text)
	var font := label.get_theme_font("font")
	var font_size := label.get_theme_font_size("font_size")
	var settings := label.label_settings
	if settings != null:
		font_size = settings.font_size
		if settings.font != null:
			font = settings.font
	var problems := _missing_characters(font, text)
	if (label.get_visible_line_count() < label.get_line_count()
			or (_shortens(label) and _width(font, text, font_size) > label.size.x + 1.0)):
		problems.append("text is cut")
	return problems


static func _text(node: Node, text: String, rect: Rect2, scrolls: bool,
		problems: Array) -> Dictionary:
	return {
		"type": "text",
		"node": node,
		"text": text,
		"rect": rect,
		"scrolls": scrolls,
		"problems": problems,
	}


static func _box(node: Control, rect: Rect2, solid: bool) -> Dictionary:
	return {
		"type": "box",
		"node": node,
		"rect": rect,
		"solid": solid,
		"blocks": node.mouse_filter == Control.MOUSE_FILTER_STOP,
	}


## For a Label or a Button: does it shorten a text that does not fit on one line?
static func _shortens(node: Control) -> bool:
	if node.autowrap_mode != TextServer.AUTOWRAP_OFF:
		return false
	return node.clip_text or node.text_overrun_behavior != TextServer.OVERRUN_NO_TRIMMING


static func _width(font: Font, text: String, font_size: int) -> float:
	return font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x


static func _label_bounds(label: Label) -> Rect2:
	var bounds := Rect2()
	for i in label.get_total_character_count():
		var one := label.get_character_bounds(i)
		if one.size.x > 0.0 and one.size.y > 0.0:
			bounds = one if bounds.size == Vector2.ZERO else bounds.merge(one)
	return bounds if bounds.size != Vector2.ZERO else Rect2(Vector2.ZERO, label.size)


static func _missing_characters(font: Font, text: String) -> Array:
	var missing := ""
	for i in text.length():
		var code := text.unicode_at(i)
		if code > 32 and not font.has_char(code) and not missing.contains(text[i]):
			missing += text[i]
	return [] if missing == "" else ["characters missing from the font (%s)" % missing]


static func _is_solid(style: StyleBox) -> bool:
	if style is StyleBoxFlat:
		return style.draw_center and style.bg_color.a > 0.9
	return style is StyleBoxTexture


## The smallest box, among those already drawn, with the middle of the text inside.
static func _box_of(rect: Rect2, boxes: Array) -> Variant:
	var best = null
	for box in boxes:
		var r: Rect2 = box["rect"]
		if r.has_point(rect.get_center()) and (best == null or r.get_area() < best.get_area()):
			best = r
	return best


static func _covers(cover: Rect2, rect: Rect2) -> bool:
	return cover.intersection(rect).get_area() > 0.9 * rect.get_area()


static func _overlap(a: Rect2, b: Rect2, part: float) -> bool:
	var both := a.intersection(b)
	if both.size.x <= 3.0 or both.size.y <= 3.0:
		return false
	return both.get_area() > part * minf(a.get_area(), b.get_area())


static func _same_family(text: Node, button: Node) -> bool:
	return text != null and (text == button or button.is_ancestor_of(text)
			or text.is_ancestor_of(button))


static func _pair(a: Dictionary, b: Dictionary) -> String:
	return "%s <> %s" % [_short(a["text"]), _short(b["text"])]


static func _short(text: String) -> String:
	return text.replace("\n", " / ").replace("|", "!").left(46)
