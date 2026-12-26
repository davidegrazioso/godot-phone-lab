extends RefCounted
## Finds layout defects on the screen shown now, from the position of its nodes and not from the picture:
## texts and buttons outside the screen, texts that leave their box, cut texts, overlaps, missing characters.

const FAINT := 0.1       # nodes more transparent than this do not count


## Returns a list of [kind, what].
static func check(root: Node, area: Rect2, extra_texts: Array = []) -> Array:
	var items: Array = []
	_collect(root, area, area, 1.0, items)
	for text in extra_texts:
		items.append({"type": "text", "node": null, "text": str(text["text"]), "rect": text["rect"], "clip": area, "scrolls": false})
	var found: Array = []
	var texts: Array = []      # texts and buttons that nothing drawn later has covered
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
		for j in range(i + 1, texts.size()):
			if texts[i]["text"] != texts[j]["text"] and _overlap(texts[i]["rect"], texts[j]["rect"], 0.12):
				found.append(["texts overlap", "%s <> %s" % [_short(texts[i]["text"]), _short(texts[j]["text"])]])
		for button in buttons:
			var node = texts[i]["node"]
			if node != null and (node == button["node"] or button["node"].is_ancestor_of(node) or node.is_ancestor_of(button["node"])):
				continue
			if _overlap(texts[i]["rect"], button["rect"], 0.1):
				found.append(["text and button overlap", "%s <> %s" % [_short(texts[i]["text"]), button["text"]]])
	for i in buttons.size():
		for j in range(i + 1, buttons.size()):
			if buttons[i]["node"].is_ancestor_of(buttons[j]["node"]):
				continue
			if _overlap(buttons[i]["rect"], buttons[j]["rect"], 0.02):
				found.append(["buttons overlap", "%s <> %s" % [buttons[i]["text"], buttons[j]["text"]]])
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
			if locale == language or locale.get_slice("_", 0) == language.get_slice("_", 0):
				mine[key] = true
	if mine.is_empty():      # nothing to compare with: the game does not use Godot translations for it
		return []
	return keys.keys().filter(func(key): return not mine.has(key)).map(func(key): return ["missing translation", _short(str(key))])


## Every visible button and text, for the phone tests: they use it to know where to touch.
static func controls(root: Node, area: Rect2) -> Array:
	var items: Array = []
	_collect(root, area, area, 1.0, items)
	return items.filter(func(item): return item["type"] != "box" and item["node"] != null)


static func _collect(node: Node, area: Rect2, clip: Rect2, alpha: float, items: Array, scrolls := false) -> void:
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
		_describe(node, rect, clip, alpha, items, scrolls)
		if node.clip_contents or node is ScrollContainer:
			clip = clip.intersection(rect)
			scrolls = true
	for child in _in_draw_order(node):
		_collect(child, area, clip, alpha, items, scrolls)


## Layers above the others come later, as on the screen.
static func _in_draw_order(node: Node) -> Array:
	var children := node.get_children()
	var layers := children.filter(func(c): return c is CanvasLayer and c.layer > 0)
	if layers.is_empty():
		return children
	layers.sort_custom(func(a, b): return a.layer < b.layer)
	return children.filter(func(c): return not c in layers) + layers


static func _describe(node: Control, rect: Rect2, clip: Rect2, alpha: float, items: Array, scrolls: bool) -> void:
	var seen := rect.intersection(clip) if scrolls else rect
	if seen.size.x < 1.0 or seen.size.y < 1.0:
		return
	var stops := node.mouse_filter == Control.MOUSE_FILTER_STOP
	if node is BaseButton:
		var label: String = node.text if node is Button and node.text != "" else str(node.name)
		var solid := false
		if node is Button:
			solid = _is_solid(node.get_theme_stylebox("normal")) and not node.flat
		items.append({"type": "button", "node": node, "text": _short(node.atr(label)), "rect": seen, "clip": clip, "solid": solid and alpha > 0.9,
			"blocks": stops, "scrolls": scrolls})
		if node is Button and node.text != "":
			var text: String = node.atr(node.text)
			var font := node.get_theme_font("font")
			var font_size := node.get_theme_font_size("font_size")
			var problems := _missing_characters(font, text)
			var width := font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
			if (node.clip_text or node.text_overrun_behavior != TextServer.OVERRUN_NO_TRIMMING) and node.autowrap_mode == TextServer.AUTOWRAP_OFF:
				if width > node.size.x - node.get_theme_stylebox("normal").get_minimum_size().x + 1.0:
					problems.append("text is cut")
			# the text of a button cannot leave it: the button grows, or the text is cut
			items.append({"type": "text", "node": node, "text": text, "rect": seen.grow(-minf(seen.size.x, seen.size.y) * 0.2), "clip": clip,
				"scrolls": scrolls, "problems": problems})
	elif node is Label and node.text.strip_edges() != "":
		var text: String = node.atr(node.text)
		var settings: LabelSettings = node.label_settings
		var font: Font = settings.font if settings != null and settings.font != null else node.get_theme_font("font")
		var problems := _missing_characters(font, text)
		var bounds := _label_bounds(node)
		if node.get_visible_line_count() < node.get_line_count():
			problems.append("text is cut")
		elif node.autowrap_mode == TextServer.AUTOWRAP_OFF and (node.clip_text or node.text_overrun_behavior != TextServer.OVERRUN_NO_TRIMMING):
			var font_size: int = settings.font_size if settings != null else node.get_theme_font_size("font_size")
			if font.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x > node.size.x + 1.0:
				problems.append("text is cut")
		var place: Rect2 = node.get_global_transform_with_canvas() * bounds
		items.append({"type": "text", "node": node, "text": text, "rect": place.intersection(clip) if scrolls else place, "clip": clip, "scrolls": scrolls, "problems": problems})
	elif node is RichTextLabel and node.get_parsed_text().strip_edges() != "":
		var text: String = node.get_parsed_text()
		var problems := _missing_characters(node.get_theme_font("normal_font"), text)
		if not node.scroll_active and not node.fit_content and node.get_content_height() > node.size.y + 1.0:
			problems.append("text is cut")
		items.append({"type": "text", "node": node, "text": text, "rect": seen, "clip": clip, "scrolls": scrolls, "problems": problems})
	elif node is ColorRect:
		items.append({"type": "box", "node": node, "rect": seen, "solid": node.color.a * alpha > 0.9, "blocks": stops})
	elif node is Panel or node is PanelContainer:
		items.append({"type": "box", "node": node, "rect": seen, "solid": alpha > 0.9 and _is_solid(node.get_theme_stylebox("panel")), "blocks": stops})
	elif node is NinePatchRect:
		items.append({"type": "box", "node": node, "rect": seen, "solid": alpha > 0.9, "blocks": stops})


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
	return (style is StyleBoxFlat and style.draw_center and style.bg_color.a > 0.9) or style is StyleBoxTexture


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
	return both.size.x > 3.0 and both.size.y > 3.0 and both.get_area() > part * minf(a.get_area(), b.get_area())


static func _short(text: String) -> String:
	return text.replace("\n", " / ").replace("|", "!").left(46)
