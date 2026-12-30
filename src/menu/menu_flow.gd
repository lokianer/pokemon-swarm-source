class_name MenuFlow
extends RefCounted
## Which pages are open and which entry is marked. Knows nothing about looks and nothing about the battlefield: what has to
## happen outside of the menus leaves as a signal that ends with "wanted".

## For sound: the mark is on another entry, an entry was taken, a page was closed.
signal moved(entry: StringName)
signal chosen(entry: StringName)
signal went_back
## Somebody shall be heard, also if it was the last one.
signal cry_wanted(number: int)
## Another page is on top, or the one below it again.
signal page_changed(page: MenuPage)
## The page on top shows something else without a step of the player: at once, or with a cut as for another entry.
signal refreshed
signal turned_over
## Only the picture above is another one, see MenuPage.upper_key().
signal picture_changed
signal round_wanted(setup: RoundSetup)
## The round in Profile.run.
signal saved_round_wanted
signal put_aside_wanted
signal go_on_wanted(stage: StageSetup)
signal go_home_wanted
signal give_up_wanted
signal leave_wanted

var profile: Profile
## The round that is played or stands still, null if there is none.
var field: Battlefield
var room: MenuRoom = MenuRoom.new()
## Whether the news of a version open once. Not in tests and tools.
var tells_news: bool = false

var _open: Array[MenuPage] = []
var _side: int = 0 # column, remembered while the mark passes a row with fewer entries


func _init(own_profile: Profile) -> void:
	profile = own_profile
	_put(TitlePage.new())
	_arrive()


func page() -> MenuPage:
	return _open[-1]


## The marked entry, or "" where there is nothing to choose.
func marked() -> StringName:
	return page().marked


## The titles of the open pages up to this one, for example POKÉDEX and PIKACHU. The main menu and a round only count while
## they are on top, because every page lies on one of them.
func trail() -> PackedStringArray:
	var titles: PackedStringArray = []
	for which: MenuPage in _open:
		if which is TitlePage or which is RoundPage or which is MainPage and which != page():
			titles.clear()
		else:
			titles.append(which.title())
	return titles


func is_in_round() -> bool:
	return _open.any(func(which: MenuPage) -> bool: return which is RoundPage)


## One step with the stick or the keys. The last row leads to the first one.
func move(direction: Vector2i) -> void:
	if direction.x != 0 and page().turn(marked(), direction.x):
		moved.emit(marked())
		return
	var rows: Array[Array] = page().all_rows()
	for i: int in rows.size():
		var row: Array = rows[i]
		var column: int = row.find(marked())
		if column < 0:
			continue
		if direction.y != 0:
			if row.size() > 1 and column != mini(_side, row.size() - 1): # a shorter row on the way does not change the column
				_side = column
			row = rows[posmod(i + direction.y, rows.size())]
			var next: StringName = page().entry_in(row, _side)
			if next != row[mini(_side, row.size() - 1)]:
				_side = row.find(next)
			_mark(next)
		elif direction.x != 0 and page().list and page().list.columns > 1 and page().list.has(marked()): # one after the other, also over the end of a row
			mark(page().list.neighbour(marked(), direction.x))
		elif direction.x != 0 and row.size() > 1:
			_side = posmod(column + direction.x, row.size())
			_mark(row[_side] as StringName)
		return


## A finger lies on an entry.
func mark(entry: StringName) -> void:
	if entry == marked() or not page().has(entry):
		return
	for row: Array in page().all_rows():
		if row.size() > 1 and entry in row:
			_side = row.find(entry)
	_mark(entry)


## A finger was lifted from an entry. In a list the first tap only shows it, the second one takes it.
func press(entry: StringName) -> void:
	if page().list and page().list.has(entry) and entry != marked():
		mark(entry)
	else:
		choose_entry(entry)


func choose_entry(entry: StringName) -> void:
	if page().has(entry):
		mark(entry)
		choose()


func choose() -> void:
	var entry: StringName = marked()
	if entry == &"":
		page().tap()
	elif entry == MenuPage.BACK:
		back()
	else:
		chosen.emit(entry)
		page().choose(entry)


func back() -> void:
	if page().back():
		return
	if _open.size() > 1:
		_drop()
		went_back.emit()
		_arrive()


## The START button: opens and closes the start menu in a round, and everything that lies on it. Elsewhere it takes the marked entry.
func start() -> void:
	if page() is RoundPage:
		open(StartPage.new())
	elif _open.any(func(which: MenuPage) -> bool: return which is StartPage):
		went_back.emit()
		back_to_round()
	else:
		choose()


## Lets somebody be heard.
func hear(number: int) -> void:
	cry_wanted.emit(number)


func open(next: MenuPage) -> void:
	_put(next)
	_arrive()


## Closes the page on top and opens another one in its place.
func replace(next: MenuPage) -> void:
	_drop()
	open(next)


## The main menu, with one page on it if there is one.
func open_main(on_top: MenuPage = null) -> void:
	_close_down_to(1)
	field = null
	_put(MainPage.new())
	if on_top:
		_put(on_top)
	_arrive()


## As after the start of the app.
func open_title() -> void:
	_close_down_to(1)
	field = null
	_arrive()


## Leaves the menus for a round. If another one waits to go on, the player is asked first.
func play(setup: RoundSetup) -> void:
	if profile.has_run():
		open(NewRoundPage.new(setup))
		return
	show_round()
	round_wanted.emit(setup)


## Leaves the menus for the round that was put aside.
func go_on_with_saved() -> void:
	show_round()
	saved_round_wanted.emit()


## Keeps the running round for later and goes to the main menu.
func put_aside() -> void:
	put_aside_wanted.emit()


## At a rest: the running round goes on in another arena, or ends with everything it has brought.
func go_on(stage: StageSetup) -> void:
	go_on_wanted.emit(stage)


func go_home() -> void:
	go_home_wanted.emit()


## Ends the round before the boss of the stage.
func give_up() -> void:
	give_up_wanted.emit()


## Closes the app.
func leave() -> void:
	leave_wanted.emit()


func show_round() -> void:
	_close_down_to(1)
	_put(MainPage.new())
	_put(RoundPage.new())
	_arrive()


func back_to_round() -> void:
	while is_in_round() and not page() is RoundPage:
		_drop()
	_arrive()


## Something has changed that the page shows.
func refresh() -> void:
	page().room = room
	page().read()
	_find_mark()
	refreshed.emit()


func change_picture() -> void:
	picture_changed.emit()


## The same for something large: the light changes with a cut.
func turn_over() -> void:
	page().read()
	_find_mark()
	turned_over.emit()


## The app is closed.
func close_all() -> void:
	_close_down_to(0)


## The state as a text, for comparing.
func key() -> String:
	return "%s %s %d" % ["/".join(_open.map(func(which: MenuPage) -> String: return (which.get_script() as Script).get_global_name())), marked(), _side]


func _mark(entry: StringName) -> void:
	if entry != marked():
		page().marked = entry
		if page().list:
			page().list.follow(entry)
		moved.emit(entry)


## Another page is there. It is entered on the side of its marked entry.
func _arrive() -> void:
	if page() is MainPage and not profile.starters().is_empty():
		_put(StarterPage.new())
	page().room = room
	page().field = field
	page().read()
	_find_mark()
	if page().list:
		page().list.follow(marked(), true)
	page_changed.emit(page())


func _find_mark() -> void:
	if not page().has(marked()):
		page().marked = page().first()
	_side = 0
	for row: Array in page().all_rows():
		if marked() in row:
			_side = row.find(marked())


func _put(next: MenuPage) -> void:
	next.flow = self
	next.profile = profile
	next.field = field
	next.room = room
	_open.append(next)


func _drop() -> void:
	(_open.pop_back() as MenuPage).closed()


func _close_down_to(count: int) -> void:
	while _open.size() > count:
		_drop()
