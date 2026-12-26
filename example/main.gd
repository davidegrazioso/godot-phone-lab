extends Control
## Star Catch: touch the falling stars before the time runs out. It is small on purpose: it is here to
## show how a game is tested with Godot Phone Lab (see tests/phonelab).

const Star := preload("res://example/star.gd")
const ROUND_SECONDS := 20.0
const LANGUAGES := ["en", "it"]

var score := 0
var time_left := 0.0
var next_star := 0.0
var random := RandomNumberGenerator.new()

@onready var pages: Dictionary = {"menu": %Menu, "game": %Game, "results": %Results}


func _ready() -> void:
	%PlayButton.pressed.connect(start)
	%LanguageButton.pressed.connect(change_language)
	%AgainButton.pressed.connect(start)
	%MenuButton.pressed.connect(show_page.bind("menu"))
	show_page("menu")


func show_page(page: String) -> void:
	for name in pages:
		pages[name].visible = name == page
	set_process(page == "game")
	refresh()


func current_page() -> String:
	for name in pages:
		if pages[name].visible:
			return name
	return ""


func change_language() -> void:
	var now := LANGUAGES.find(TranslationServer.get_locale().left(2))
	TranslationServer.set_locale(LANGUAGES[(now + 1) % LANGUAGES.size()])
	refresh()


## A seed other than 0 always gives the same stars: the tests use it.
func start(seed_value := 0) -> void:
	if seed_value != 0:
		random.seed = seed_value
	else:
		random.randomize()
	for star in %Field.get_children():
		star.free()
	score = 0
	time_left = ROUND_SECONDS
	next_star = 0.0
	show_page("game")


func add_star() -> void:
	var star := Star.new()
	star.name = "Star"
	star.position = Vector2(random.randf_range(0.0, %Field.size.x - star.size.x), 0.0)
	star.speed = random.randf_range(220.0, 380.0)
	star.pressed.connect(catch_star.bind(star))
	%Field.add_child(star, true)


func catch_star(star: Control) -> void:
	score += 1
	star.queue_free()
	refresh()


func finish() -> void:
	%NewBest.visible = Progress.record(score)
	show_page("results")


func refresh() -> void:
	%Best.text = tr("BEST") % Progress.best
	%Score.text = tr("SCORE") % score
	%FinalScore.text = tr("SCORE") % score
	refresh_time()


func refresh_time() -> void:
	var text := tr("TIME") % ceili(time_left)
	if %Time.text != text:
		%Time.text = text


func _process(delta: float) -> void:
	time_left -= delta
	next_star -= delta
	if next_star <= 0.0:
		next_star = 0.6
		add_star()
	for star in %Field.get_children():
		star.position.y += star.speed * delta
		star.rotation += delta
		if star.position.y > %Field.size.y:
			star.queue_free()
	refresh_time()
	if time_left <= 0.0:
		finish()
