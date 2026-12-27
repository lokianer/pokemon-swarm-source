class_name NestPage
extends MenuPage
## The nest: how far the next mark is and which eggs are near, the cards of a mark that waits, the hatching on both screens,
## and what can be done with whoever has come out.

const DEPART: StringName = &"depart"
const NEXT: StringName = &"next"
const _MOST: int = 9 # Pokémon that sit in the camp
const _CRACKS: Array[NestVisit.Part] = [NestVisit.Part.CRACK_1, NestVisit.Part.CRACK_2, NestVisit.Part.CRACK_3]

var visit: NestVisit

var _camp: Camp
var _water: EggWater


func read() -> void:
	if visit == null:
		visit = NestVisit.new(profile)
		visit.changed.connect(_on_changed)
	elif visit.result == null:
		visit.look_around()


func step(delta: float) -> void:
	visit.step(delta)


func title() -> String:
	return Say.text("NEST")


func rows() -> Array[Array]:
	if visit.is_running():
		return []
	var all: Array[Array] = []
	match visit.part:
		NestVisit.Part.EGGS:
			all = _numbered("ready", visit.ready.size()) + _numbered("egg", visit.eggs.size())
			if all.is_empty():
				all.append([NOTE])
		NestVisit.Part.BAG:
			all = _numbered("thing", visit.things.size())
		NestVisit.Part.CARDS:
			all = _numbered("card", visit.cards().size())
		NestVisit.Part.REWARD:
			if visit.leader() > 0:
				all.append([DEPART])
			if not visit.cards().is_empty():
				all.append([NEXT])
	all.append([BACK])
	return all


func heights() -> Array[float]:
	var all: Array[float] = []
	for row: Array in rows():
		all.append(52.0 if BACK in row else 96.0 if DEPART in row else 72.0)
	return all


func kind(entry: StringName) -> PokeType.Kind:
	if visit.result != null:
		return Hatching.kind(visit) if visit.result.number > 0 else EggPicture.kind(visit.result.card.number)
	if _number_of(entry) > 0 and not (visit.part == NestVisit.Part.CARDS and (visit.is_golden() or visit.cards()[_place(entry)].chance > 0.0) and visit.cards()[_place(entry)].kind == NestCard.Kind.EGG):
		return EggPicture.kind(_number_of(entry))
	return PokeType.Kind.ELECTRIC if visit.is_golden() or _number_of(entry) > 0 else PokeType.Kind.ICE


func look(entry: StringName) -> EntryLook:
	match entry:
		BACK:
			return super(entry)
		NOTE:
			var words: EntryLook = EntryLook.make(Say.text("NOCH LEER") if profile.owned().size() < 10 else Say.text("KEIN EI MEHR"), Lettering.MEDIUM)
			words.text = Say.text("Besiege Pokémon, um Eier zu bekommen.") if profile.owned().size() < 10 else Say.text("Die restlichen Pokémon gibt es nicht als Ei.")
			return words
		DEPART:
			return EntryLook.make(Say.text("NEUE RUNDE"), Lettering.MEDIUM, [Say.text("Mit %s") % SpeciesBook.record(visit.leader()).title], kind(entry),
					HeroBook.picture(visit.leader(), profile.is_shiny(visit.leader())))
		NEXT:
			return EntryLook.make(Say.text("NÄCHSTE MARKE"), Lettering.MEDIUM,
					[Say.text("Noch %s") % LocalText.many(profile.nest.open_marks, Say.text("Marke"), Say.text("Marken"))],
					PokeType.Kind.ELECTRIC if profile.nest.is_golden_next else PokeType.Kind.ICE)
	if _is_ready(entry):
		return EntryLook.make(SpeciesBook.record(_number_of(entry)).title.to_upper(), Lettering.MEDIUM, [Say.text("Ei bereit, Marke fehlt")], kind(entry), _egg_picture(_number_of(entry)), 1.0)
	if visit.part == NestVisit.Part.EGGS:
		var goal: Goal = visit.eggs[_place(entry)]
		var left: int = profile.entry(goal.number).price - profile.entry(goal.number).defeated
		return EntryLook.make(SpeciesBook.record(goal.number).title.to_upper(), Lettering.MEDIUM, [Say.text("Noch %s Gegner") % LocalText.count(left)],
				kind(entry), _egg_picture(goal.number), goal.share)
	if visit.part == NestVisit.Part.BAG:
		var thing: EvolutionThing = visit.things[_place(entry)]
		return EntryLook.make(thing.title().to_upper(), Lettering.MEDIUM, [Say.text("%s muss anführen") % SpeciesBook.record(thing.from).title],
				kind(entry), HeroBook.picture(thing.from, profile.is_shiny(thing.from)))
	var card: NestCard = visit.cards()[_place(entry)]
	match card.kind:
		NestCard.Kind.THING:
			return EntryLook.make(card.thing().title().to_upper(), Lettering.MEDIUM,
					[Say.text("%s wird zu %s") % [SpeciesBook.record(card.number).title, LeaderRow.short_for(card.into)]], kind(entry),
					HeroBook.picture(card.number, profile.is_shiny(card.number)))
		NestCard.Kind.LEGEND:
			return EntryLook.make(SpeciesBook.record(card.number).title.to_upper(), Lettering.MEDIUM,
					[Say.text("Letzter Kampf") if card.is_last_fight else Say.text("Ein Kampf weniger")], kind(entry), EggPicture.shape(card.number))
	return EntryLook.make(SpeciesBook.record(card.number).title.to_upper(), Lettering.MEDIUM,
			[Say.text("Zweites Ei") if card.is_second else Say.text("Schlüpft schillernd") if card.is_shiny else Say.text("Schlüpft sofort") if card.is_gift else Say.text("Schlüpft sofort")], kind(entry),
			_egg_picture(card.number))


## The upper picture stays while the mark is on the way back, and while the egg cracks.
func upper_key(entry: StringName) -> String:
	if visit.result != null:
		return "nest %d %d" % [visit.result.get_instance_id(), NestVisit.Part.EGG if visit.part in _CRACKS else visit.part]
	return "" if entry == BACK and all_rows().size() > 1 else "nest %s %d" % [entry, _number_of(entry)]


func upper(entry: StringName) -> PageView:
	if visit.part == NestVisit.Part.EGG or visit.part in _CRACKS:
		_the_camp().watch(_friends(), profile)
		return HatchUpper.new(visit, _camp, room)
	if visit.part == NestVisit.Part.SHAPE:
		return RewardUpper.new(_secret(), room)
	if visit.part == NestVisit.Part.REWARD and visit.result.number > 0:
		return RewardUpper.new(_who(), room, visit.result.shiny, visit.result.is_exciting())
	var number: int = _number_of(entry)
	if visit.part == NestVisit.Part.EGGS:
		var share: float = 1.0 if _is_ready(entry) else visit.eggs[_place(entry)].share if number > 0 else 0.0
		return NestUpper.new(_next_mark(), _the_camp(), _friends(), profile, number, share, _is_ready(entry))
	if visit.part == NestVisit.Part.CARDS and visit.cards()[_place(entry)].kind == NestCard.Kind.EGG:
		return NestUpper.new(_waiting(visit.cards()[_place(entry)]), _the_camp(), _friends(), profile, number, 1.0, true, visit.is_golden() or visit.cards()[_place(entry)].chance > 0.0)
	return PosterUpper.new(poster(entry))


func lower(entry: StringName) -> PageView:
	if not visit.is_running():
		return super(entry)
	if _water == null:
		_water = keep(EggWater.new(visit, _the_camp())) as EggWater
	_water.hold()
	return HatchLower.new(visit, _water, _way())


func poster(entry: StringName) -> Poster:
	match visit.part:
		NestVisit.Part.GIFT, NestVisit.Part.REWARD:
			return _thing() if visit.result.thing != null else _legend()
		NestVisit.Part.BAG:
			if entry != BACK:
				return _first_this(visit.things[_place(entry)])
		NestVisit.Part.CARDS:
			if entry != BACK:
				return _offer(visit.cards()[_place(entry)])
	return super(entry)


## The shell bursts over the entries, and whoever was in it jumps away.
func draw_more(on: CanvasItem, view: EntriesLower) -> void:
	if visit.part == NestVisit.Part.REWARD and visit.result.number > 0 and not visit.result.is_exciting():
		var light: PackedColorArray = Ramp.of(kind(&""))
		Hatching.draw_leaving(on, HeroBook.picture(visit.result.number), EggWater.egg_in(room.lower), _way(), light, view.age)
		Hatching.draw_pieces(on, EggWater.egg_in(room.lower), light, view.age)


func choose(entry: StringName) -> void:
	if not visit.is_calm():
		return
	match visit.part:
		NestVisit.Part.CARDS:
			visit.open(_place(entry))
		NestVisit.Part.EGGS:
			if _is_ready(entry): # only levels are missing, and they are to be had everywhere
				flow.open(DeparturePage.new(profile.offers()[0].arena))
			else:
				var goal: Goal = visit.eggs[_place(entry)]
				flow.open(DeparturePage.new(goal.arena, goal.leader, goal.number))
		NestVisit.Part.BAG:
			var thing: EvolutionThing = visit.things[_place(entry)]
			flow.open(DeparturePage.new(_arena_for(thing), thing.from, thing.into))
		_:
			if entry == DEPART:
				flow.play(profile.setup_for(visit.leader(), &""))
			else:
				visit.look_around()
				_on_changed()


func back() -> bool:
	return visit.skip()


func tap() -> void:
	visit.tap()


func _on_changed() -> void:
	flow.turn_over()


static func _numbered(what: String, count: int) -> Array[Array]:
	var all: Array[Array] = []
	for i: int in count:
		all.append([StringName("%s_%d" % [what, i])])
	return all


static func _place(entry: StringName) -> int:
	return int(String(entry).get_slice("_", 1))


## An egg that is paid and waits for a mark.
static func _is_ready(entry: StringName) -> bool:
	return String(entry).begins_with("ready_")


## National number of the Pokémon an entry is about, 0 for the others.
func _number_of(entry: StringName) -> int:
	if _is_ready(entry) and _place(entry) < visit.ready.size():
		return visit.ready[_place(entry)]
	if String(entry).begins_with("egg_") and _place(entry) < visit.eggs.size():
		return visit.eggs[_place(entry)].number
	if String(entry).begins_with("thing_") and _place(entry) < visit.things.size():
		return visit.things[_place(entry)].from
	if String(entry).begins_with("card_") and _place(entry) < visit.cards().size():
		return visit.cards()[_place(entry)].number
	return 0


func _egg_picture(number: int) -> Texture2D:
	return EggPicture.of(number, profile.entry(number).state != DexEntry.State.UNKNOWN)


func _the_camp() -> Camp:
	if _camp == null:
		_camp = keep(Camp.make()) as Camp
		_camp.fill_moon(float(profile.owned_in(profile.open_generation())) / SpeciesBook.of_generation(profile.open_generation()).size())
	return _camp


## The player's own Pokémon in the camp, the partner first and then the newest.
func _friends() -> Array[int]:
	var found: Array[int] = []
	if profile.partner() > 0:
		found.append(profile.partner())
	var owned: Array[int] = profile.owned()
	owned.reverse()
	for number: int in owned:
		if found.size() < _MOST and not number in found and number != visit.leader():
			found.append(number)
	return found


## How far it is to the next mark and to the next golden one.
func _next_mark() -> Poster:
	var nest: Nest = profile.nest
	var rules: GrowthRules = GrowthRules.values()
	var before: int = 0 # marks that are filled earlier than the golden one
	while not nest.is_golden(nest.open_marks + before):
		before += 1
	var left: int = rules.mark_levels - nest.levels
	var show: Poster = Poster.make(kind(marked), Say.text("LEVEL IM NEST"), "%d/%d" % [nest.levels, rules.mark_levels])
	show.values.append(Poster.Value.new(Say.text("Goldene Marke") if before == 0 else Say.text("Nächste Marke"), Say.text("noch %d") % left, float(nest.levels) / rules.mark_levels))
	if before == 0:
		show.values.append(Poster.Value.new(Say.text("Shiny-Chance"), LocalText.percent(nest.shiny_chance), nest.shiny_chance))
	else:
		left += before * rules.mark_levels
		show.values.append(Poster.Value.new(Say.text("Goldene Marke"), Say.text("noch %d") % left, 1.0 - float(left) / (rules.golden_every * rules.mark_levels)))
	return show


## A mark waits for a choice.
func _waiting(card: NestCard) -> Poster:
	var show: Poster = Poster.make(kind(marked), _calling(), SpeciesBook.record(card.number).title.to_upper(), _lines(card.text()))
	var chance: float = profile.nest.chance_of(card)
	if chance > 0.0 and not card.is_shiny and (visit.is_golden() or not card.is_second): # the words of a second one say it already
		show.values.append(Poster.Value.new(Say.text("Shiny-Chance"), LocalText.percent(chance), chance))
	return show


## A thing or a trail among the cards. Behind the Pokémon stands the shadow of whom it can become.
func _offer(card: NestCard) -> Poster:
	var is_thing: bool = card.kind == NestCard.Kind.THING
	var words: Array[String] = _lines(card.text())
	if visit.is_golden():
		words.append_array(_lines(Say.text("Shiny-Chance: %s.") % LocalText.percent(profile.nest.shiny_chance)))
	var show: Poster = Poster.make(EggPicture.kind(card.number), _calling(),
			(card.thing().title() if is_thing else SpeciesBook.record(card.number).title).to_upper(), words, HeroBook.picture(card.number, profile.is_shiny(card.number)))
	show.shadow_of = HeroBook.picture(card.into) if is_thing else null
	show.is_secret = not is_thing
	show.flock = Flock.of(show.kind, profile)
	return show


func _calling() -> String:
	return Say.text("GOLDENE MARKE") if visit.is_golden() else LocalText.many(profile.nest.open_marks, Say.text("Marke bereit"), Say.text("Marken bereit")).to_upper()


func _lines(text: String) -> Array[String]:
	return Lettering.wrap(Lettering.TEXT, text, 190.0)


## From where it lands down to the egg.
func _way() -> Vector2:
	return RewardUpper.new(_secret(), room).way


## Who has hatched.
func _who() -> Poster:
	var record: SpeciesRecord = SpeciesBook.record(visit.result.number)
	var words: Array[String] = [LocalText.types(record.types, Say.text("und")), Say.text("Pokémon Nr. %d in der Sammlung") % profile.owned().size()]
	if visit.result.shiny:
		words.append(Say.text("Schillernd"))
	elif visit.result.card.chance > 0.0:
		words.append(Say.text("Nicht schillernd."))
		words.append(Say.text("Nächstes Ei: %s") % LocalText.percent(profile.entry(record.number).second_chance))
	elif visit.result.golden:
		words.append(Say.text("Nicht schillernd."))
		words.append(Say.text("Nächste Chance: %s") % LocalText.percent(profile.nest.shiny_chance))
	if visit.result.opened_generation > 0:
		words.append(Say.text("Generation %d freigeschaltet") % visit.result.opened_generation)
	var show: Poster = Poster.make(EggPicture.kind(record.number), Say.text("SCHILLERND") if visit.result.shiny else Say.text("GESCHLÜPFT"),
			record.title.to_upper(), words, HeroBook.picture(record.number, visit.result.shiny))
	show.flock = Flock.of(show.kind, profile)
	show.formation = Herd.Formation.RING
	return show


## Somebody made of light: nobody knows yet whether it is shiny.
func _secret() -> Poster:
	var show: Poster = Poster.make(PokeType.Kind.ELECTRIC, Say.text("GOLDENE MARKE") if visit.result.golden else Say.text("ZWEITES EI") if visit.result.card.is_second else Say.text("EI"), Say.text("SCHILLERND?"), [], HeroBook.picture(visit.result.number))
	show.is_secret = true
	return show


func _thing() -> Poster:
	var card: NestCard = visit.result.card
	var show: Poster = Poster.make(kind(&""), Say.text("IM BEUTEL"), visit.result.thing.title().to_upper(), _lines(card.text()), HeroBook.picture(card.number, profile.is_shiny(card.number)))
	show.shadow_of = HeroBook.picture(card.into)
	show.flock = Flock.of(show.kind, profile)
	show.formation = Herd.Formation.STAMPEDE
	return show


## A mark waits, but it cannot bring anything before this thing has been used.
func _first_this(thing: EvolutionThing) -> Poster:
	var who: String = SpeciesBook.record(thing.from).title
	var words: String = Say.text("Spiele eine Runde mit %s, damit es zu %s wird. Danach kannst du die Marke einlösen.") % [who, SpeciesBook.record(thing.into).title]
	var show: Poster = Poster.make(EggPicture.kind(thing.from), _calling(), thing.title().to_upper(), _lines(words), HeroBook.picture(thing.from, profile.is_shiny(thing.from)))
	show.shadow_of = HeroBook.picture(thing.into)
	show.flock = Flock.of(show.kind, profile)
	show.formation = Herd.Formation.STAMPEDE
	return show


## Where it can evolve, if there is such a goal. Otherwise the arena that is worth most today.
func _arena_for(thing: EvolutionThing) -> StringName:
	for goal: Goal in profile.goals():
		if goal.kind == Goal.Kind.EVOLVE and goal.leader == thing.from:
			return goal.arena
	return profile.offers()[0].arena


func _legend() -> Poster:
	var trail: LegendStep = visit.result.legend
	var show: Poster = Poster.make(kind(&""), Say.text("NEU") if trail.has_joined() else Say.text("SPUR"),
			SpeciesBook.record(trail.number).title.to_upper(), _lines(visit.result.card.text()), HeroBook.picture(trail.number))
	show.is_secret = not trail.has_joined()
	if show.is_secret:
		show.values.append(Poster.Value.new(Say.text("Verbleibende KP"), LocalText.percent(trail.after), trail.after))
	show.flock = Flock.of(show.kind, profile)
	return show
