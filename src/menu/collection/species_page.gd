class_name SpeciesPage
extends MenuPage
## Everything about one species. An own one can lead, one that is missing can become the next goal, and then the way to it
## begins right here.

const _LONG: int = 110 # letters of an entry

var number: int
## Its shiny colours are there, but the usual ones are wanted for a moment.
var is_plain: bool = false

var _known: DexEntry
var _family: Array[FamilyUpper.Member] = []
var _goal: Goal # for the round on the way to it, if it is pinned
var _part: int = 0 # of its attacks
var _look: int = 0 # of those from older games
var _stood_at: Vector2 = Vector2.INF


func _init(chosen: int = 1) -> void:
	number = chosen


func read() -> void:
	_known = profile.entry(number)
	_family = FamilyUpper.of(profile, number)
	_goal = null
	if profile.pinned == number and field == null and not profile.is_owned(number):
		for goal: Goal in profile.goals():
			if goal.is_pinned and _goal == null:
				_goal = goal


func _is_owned() -> bool:
	return _known.state == DexEntry.State.OWNED


func _is_met() -> bool:
	return _known.state != DexEntry.State.UNKNOWN


func _is_shiny() -> bool:
	return _known.shiny and not is_plain


## Whom one hears when the page opens. Nobody whom the player has not met.
func voice() -> int:
	return number if profile.entry(number).state != DexEntry.State.UNKNOWN else 0


func title() -> String:
	return SpeciesUpper.capitals(_known.title()) if _is_met() else "???"


func rows() -> Array[Array]:
	var all: Array[Array] = []
	if not _is_owned():
		all.append([&"hunt"] if _goal != null else [&"pin"])
	elif field == null:
		all.append([&"lead", &"heart"])
	if _is_met():
		all.append([&"values", &"moves", &"retro"] if RetroBook.of(number).size() > 1 else [&"values", &"moves"])
		all.append([&"nature", &"ability", &"entry"] if _is_owned() and field == null else [&"ability", &"entry"])
	all.append([&"family", &"mastery", &"past"] if _is_owned() else [&"family", &"past"])
	if _goal != null:
		all.append([&"pin", BACK])
	else:
		if _is_owned() and field == null:
			all.append([&"name", &"shine", BACK] if _known.shiny else [&"name", BACK]) # one more row would leave no room for the facts
		else:
			all.append([&"shine", BACK] if _known.shiny else [BACK])
	return all


func heights() -> Array[float]:
	var all: Array[float] = []
	all.resize(rows().size())
	all.fill(58.0)
	all[0] = 70.0
	all[-1] = 72.0 # the lower edge of the screen cuts off its left end
	return all


func splits() -> Array[float]:
	return [0.7] if rows()[0].size() == 2 else []


func kind(_entry: StringName) -> PokeType.Kind:
	return SpeciesBook.record(number).types[0]


func look(entry: StringName) -> EntryLook:
	var record: SpeciesRecord = SpeciesBook.record(number)
	var light: PokeType.Kind = record.types[0]
	match entry:
		&"lead":
			return EntryLook.make(Say.text("SPIELEN"), Lettering.LARGE,
					[Say.text("Bestes Level %d") % _known.best_level if _known.best_level > 0 else Say.text("Noch nicht gespielt")], light, HeroBook.picture(number, _is_shiny()))
		&"hunt":
			var way: EntryLook = EntryLook.make(Say.text("SPIELEN"), Lettering.LARGE, [], light, HeroBook.picture(number), _goal.share)
			way.text = _goal.sentence
			way.is_secret = not _is_met()
			return way
		&"pin":
			if profile.pinned == number:
				return EntryLook.make(Say.text("ZIEL ENTFERNEN"), Lettering.LARGE if _goal == null else Lettering.MEDIUM, [Say.text("Aktuelles Ziel")], light)
			var pin: EntryLook = EntryLook.make(Say.text("ALS ZIEL"), Lettering.LARGE, [Say.text("Nächstes Ziel festlegen")], light, HeroBook.picture(number))
			pin.is_secret = not _is_met()
			return pin
		&"values":
			return EntryLook.make(Say.text("WERTE"), Lettering.MEDIUM, [ValuesUpper.best_of(record) if RetroBook.of(number).is_empty() else Say.text("Summe %d") % ValuesUpper.total_of(record)], light)
		&"moves":
			return EntryLook.make(Say.text("ATTACKEN"), Lettering.MEDIUM, [MovesUpper.count_of(_known)], light)
		&"retro":
			return EntryLook.make(Say.text("FRÜHER"), Lettering.MEDIUM, [Say.text("%d Bilder") % RetroBook.of(number).size()], light)
		&"nature":
			return EntryLook.make(Say.text("WESEN"), Lettering.MEDIUM, [NatureBook.title_of(_known.nature)], light)
		&"ability":
			return EntryLook.make(Say.text("FÄHIGKEIT"), Lettering.MEDIUM, [AbilityBook.of(number).title], light)
		&"family":
			var there: int = FamilyUpper.owned_in(_family)
			return EntryLook.make(Say.text("FAMILIE"), Lettering.MEDIUM, [Say.text("%d von %d") % [there, _family.size()] if _family.size() > 1 else Say.text("Keine Entwicklung")], light)
		&"past":
			return EntryLook.make(Say.text("BILANZ") if _is_owned() else Say.text("GESEHEN"), Lettering.MEDIUM, [PastUpper.short(_known)], light)
		&"mastery":
			var tasks: EntryLook = EntryLook.make(Say.text("AUFGABEN"), Lettering.MEDIUM, [Say.text("%d von %d") % [Mastery.finished(_known).size(), Mastery.EACH]], light)
			tasks.glows = Mastery.is_mastered(_known)
			if _can_take_star():
				tasks.title = Say.text("PRESTIGE")
				tasks.facts = [Say.text("Bereit")]
			return tasks
		&"heart":
			var heart: EntryLook = EntryLook.make(Say.text("HERZ"), Lettering.MEDIUM, [Say.text("Liebling") if _known.is_favorite else Say.text("Keins")], light)
			heart.glows = _known.is_favorite
			return heart
		&"entry":
			return EntryLook.make(Say.text("EINTRAG"), Lettering.MEDIUM, [Say.text("Ruf")], light)
		&"name":
			return EntryLook.make(Say.text("SPITZNAME"), Lettering.MEDIUM, [_known.nickname if _known.nickname else Say.text("Keiner")], light)
		&"shine":
			return EntryLook.make(Say.text("FARBEN"), Lettering.MEDIUM, [Say.text("Schillernd") if _is_shiny() else Say.text("Normal")], light)
	return super(entry)


func _can_take_star() -> bool:
	return field == null and Prestige.is_ready(_known)


func upper_key(entry: StringName) -> String:
	if entry == BACK:
		return ""
	var what: String = entry if entry in [&"values", &"moves", &"nature", &"ability", &"family", &"past", &"entry", &"mastery", &"retro"] else &"portrait"
	return "species %d %s %s %d" % [number, what, "shiny" if _is_shiny() else "plain", hash(_known.nature) if entry == &"nature" else _part if entry == &"moves" else _look if entry == &"retro" else profile.pinned]


func upper(entry: StringName) -> PageView:
	var view: SpeciesUpper
	match entry:
		&"values": view = ValuesUpper.new(profile, number, _is_shiny())
		&"moves": view = MovesUpper.new(profile, number, _is_shiny(), _part)
		&"retro": view = RetroUpper.new(profile, number, _look)
		&"nature": view = NaturesUpper.new(profile, number, _is_shiny(), _known.nature)
		&"ability": view = AbilityUpper.new(profile, number, _is_shiny())
		&"family": view = FamilyUpper.new(profile, number, _is_shiny())
		&"past": view = PastUpper.new(profile, number, _is_shiny())
		&"mastery":
			var lines: Array[String] = []
			for task: Mastery.Task in Mastery.tasks_of(number):
				lines.append(Mastery.line(task, _known))
			lines.append(Prestige.sentence(_known))
			if _known.stars > 0:
				lines.append(Say.text("Sterne: %d von %d") % [_known.stars, Prestige.MOST])
			view = SpeciesUpper.new(profile, number, lines, _is_shiny())
			view.badge = Say.text("GEMEISTERT") if Mastery.is_mastered(_known) else ""
		&"entry":
			view = SpeciesUpper.new(profile, number, entry_words(number), _is_shiny())
			view.poster.kicker = SpeciesUpper.capitals(DexText.kind_of(number)) if DexText.kind_of(number) else view.poster.kicker
		_ when _is_met():
			view = DetailUpper.new(profile, number, _is_shiny())
		_:
			view = SpeciesUpper.new(profile, number, SpeciesUpper.story(profile, number), _is_shiny())
			view.poster.share = SpeciesUpper.way(profile, number)
	view.size = room.upper
	view.stood_at = _stood_at if view.is_wide() else Vector2.INF
	_stood_at = view.feet()
	return view


## How large and heavy it is, and what the Pokédex writes about it.
static func entry_words(which: int) -> Array[String]:
	var text: String = DexText.of(which)
	if DexText.weight_of(which) <= 0.0:
		return [text]
	var size: String = Say.text("%s m groß, %s kg schwer.") % [LocalText.decimal(DexText.height_of(which)), LocalText.decimal(DexText.weight_of(which))]
	if text.length() > _LONG: # a line of its own would push it into the picture
		return [size + " " + text]
	return [size, text]


func choose(entry: StringName) -> void:
	match entry:
		&"lead":
			flow.open(ArenasPage.new(null, number))
		&"hunt":
			flow.open(DeparturePage.new(_goal.arena, _goal.leader, _goal.number))
		&"pin":
			profile.pinned = number if profile.pinned != number else 0
		&"heart":
			profile.set_favorite(number, not _known.is_favorite)
			flow.refresh()
		&"entry":
			flow.hear(number)
		&"name":
			flow.open(NamePage.new(number))
		&"shine":
			is_plain = not is_plain
			flow.turn_over()
		&"nature":
			flow.open(NaturePage.new(number))
		&"moves": # the next ones
			_part = (_part + 1) % MovesUpper.parts(_known, room.upper.y)
			flow.change_picture()
		&"retro":
			_look = (_look + 1) % RetroBook.of(number).size()
			flow.change_picture()
		&"mastery":
			if _can_take_star():
				flow.open(PrestigePage.new(number))
		&"family":
			_go_on_in_the_family()


## Taking the family again and again leads through all of them.
func _go_on_in_the_family() -> void:
	if _family.size() < 2:
		return
	var place: int = _family.find_custom(func(one: FamilyUpper.Member) -> bool: return one.number == number)
	var next: SpeciesPage = SpeciesPage.new(_family[(place + 1) % _family.size()].number)
	next.marked = &"family"
	flow.replace(next)
