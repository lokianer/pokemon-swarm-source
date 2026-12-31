class_name StatisticsPage
extends MenuPage
## The player's numbers, only those that are nice to look at: sums that grow, the most frequent enemies, the last rounds,
## records, attacks, types, the best leaders and what was found. Taking one plays its picture again.


const _LISTS: Array[RoundMode.Kind] = [RoundMode.Kind.ENDLESS, RoundMode.Kind.BOSSES, RoundMode.Kind.DAILY, RoundMode.Kind.DEFENSE]

var _mode: RoundMode.Kind = RoundMode.Kind.ENDLESS # whose runs are shown
var _part: int = 0 # of the hall of fame
var _generation: int = 0 # whose badges are shown, 0 until the page is read
var _heroes: Dictionary[StringName, int] = {} # only those that were looked at


func read() -> void:
	_heroes.clear()
	if _generation == 0:
		_generation = profile.open_generation()


func title() -> String:
	return Say.text("STATISTIK")


func rows() -> Array[Array]:
	return [[&"sums", &"hall"], [&"foes", &"rounds"], [&"records", &"moves"], [&"types", &"own"], [&"finds", &"badges"], [&"runs", BACK]]


func heights() -> Array[float]:
	return [42.0, 42.0, 42.0, 42.0, 42.0, 54.0]


func splits() -> Array[float]:
	return [0.58, 0.5, 0.5, 0.5, 0.5, 0.5]


## The light of whoever stands above.
func kind(entry: StringName) -> PokeType.Kind:
	if entry == &"types" and not profile.numbers.defeated_by_type.is_empty():
		return TypesUpper.sorted(profile.numbers)[0]
	return SpeciesBook.record(maxi(1, _hero(entry))).types[0]


## A number from the player's past, 0 if there is nobody yet.
func _hero(entry: StringName) -> int:
	if not _heroes.has(entry):
		_heroes[entry] = _find_hero(entry)
	return _heroes[entry]


func _find_hero(entry: StringName) -> int:
	match entry:
		&"foes":
			var most: Array[DexEntry] = profile.most_defeated(1)
			return most[0].number if not most.is_empty() else 0
		&"rounds":
			return ColumnsUpper.holder(profile)
		&"records":
			return RecordsUpper.holder(profile)
		&"moves":
			return DamageUpper.performer(profile)
		&"own":
			var best: Array[int] = TeamUpper.strongest(profile, 1)
			return best[0] if not best.is_empty() else 0
		&"finds":
			return FindsUpper.treasure(profile)
		&"badges":
			return BadgesUpper.holder(profile, _generation)
		&"runs":
			return RunsUpper.holder(profile, _mode)
		&"hall" when not profile.numbers.hall.is_empty():
			return profile.numbers.hall[-1].leader
	return profile.partner()


func look(entry: StringName) -> EntryLook:
	var numbers: PlayerNumbers = profile.numbers
	match entry:
		&"sums":
			return EntryLook.make(Say.text("ÜBERBLICK"), Lettering.MEDIUM, [numbers.time_text()], kind(entry), HeroBook.picture(maxi(1, _hero(entry)), profile.is_shiny(_hero(entry))))
		&"foes":
			return EntryLook.make(Say.text("GEGNER"), Lettering.MEDIUM, [Say.text("%s besiegt") % LocalText.count(numbers.defeated)], kind(entry))
		&"rounds":
			return EntryLook.make(Say.text("RUNDEN"), Lettering.MEDIUM, [Say.text("%s gespielt") % LocalText.count(numbers.rounds)], kind(entry))
		&"records":
			return EntryLook.make(Say.text("REKORDE"), Lettering.MEDIUM,
					[Say.text("Level %d") % numbers.highest_level.value if numbers.highest_level.value > 0 else Say.text("Noch offen")], kind(entry))
		&"moves":
			var strongest: Array[MoveRecord] = numbers.strongest_moves(1)
			return EntryLook.make(Say.text("ATTACKEN"), Lettering.MEDIUM, [strongest[0].title if not strongest.is_empty() else Say.text("Noch keine")], kind(entry))
		&"types":
			return EntryLook.make(Say.text("TYPEN"), Lettering.MEDIUM, [Say.text("Meiste: %s") % PokeType.title(TypesUpper.sorted(numbers)[0]) if not numbers.defeated_by_type.is_empty() else Say.text("Noch keine")], kind(entry))
		&"own":
			return EntryLook.make(Say.text("TEAM"), Lettering.MEDIUM, [Say.text("%s gefangen") % LocalText.count(profile.owned().size())], kind(entry))
		&"finds":
			return EntryLook.make(Say.text("SAMMLUNG"), Lettering.MEDIUM, [LocalText.many(numbers.eggs, Say.text("Ei"), Say.text("Eier"))], kind(entry))
		&"badges":
			return EntryLook.make(Say.text("ORDEN"), Lettering.MEDIUM, [Say.text("%d von %d") % [profile.badges().size(), profile.open_generation() * GymBook.EACH]], kind(entry))
		&"runs":
			return EntryLook.make(Say.text("REKORDLISTE"), Lettering.SMALL, [Say.text(RoundMode.TITLES[_mode]).capitalize()], kind(entry))
		&"hall":
			return EntryLook.make(Say.text("RUHMESHALLE"), Lettering.SMALL, [], kind(entry))
	return super(entry)


func upper(entry: StringName) -> PageView:
	match entry:
		&"foes": return RaceUpper.new(profile)
		&"rounds": return ColumnsUpper.new(profile)
		&"records": return RecordsUpper.new(profile)
		&"moves": return DamageUpper.new(profile)
		&"types": return TypesUpper.new(profile)
		&"own": return TeamUpper.new(profile)
		&"finds": return FindsUpper.new(profile)
		&"badges": return BadgesUpper.new(profile, _generation)
		&"runs": return RunsUpper.new(profile, _mode)
		&"hall": return HallUpper.new(profile, _part)
	return SumsUpper.new(profile)


func choose(entry: StringName) -> void:
	if entry == &"own" and not profile.owned().is_empty():
		flow.open(PokemonPage.new())
	else:
		if entry == &"runs":
			_mode = _LISTS[(_LISTS.find(_mode) + 1) % _LISTS.size()]
		elif entry == &"hall":
			_part = (_part + 1) % HallUpper.parts(profile)
		elif entry == &"badges":
			_generation = _generation % profile.open_generation() + 1
		_heroes.clear()
		flow.refresh()
		flow.change_picture()
