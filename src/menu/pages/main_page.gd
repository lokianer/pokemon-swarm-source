class_name MainPage
extends MenuPage
## The main menu. The large entry is the next goal and starts exactly the round for it, or goes on with the one that was put
## aside. Every other one says its most
## important fact without being opened.

## The nearest goal, null if nobody is there yet.
var goal: Goal
var offer: ArenaOffer
## The round of the day.
var daily: RoundSetup


func read() -> void:
	goal = null
	if not profile.goals().is_empty():
		goal = profile.goals()[0]
	offer = profile.offers()[0]
	daily = profile.daily_setup()


func title() -> String:
	return Say.text("HAUPTMENÜ")


func rows() -> Array[Array]:
	var all: Array[Array] = [[&"go"], [&"arenas", &"daily"], [&"pokemon", &"dex"], [&"nest", &"more"], [&"settings", &"leave"]]
	if UpdateCheck.newer:
		all.insert(4, [&"update"])
	return all


## The lot of today has not been drawn yet.
func _has_lot() -> bool:
	return profile.lottery.is_open(profile.today())


func heights() -> Array[float]:
	var is_low: bool = room.lower.y < 250.0 # all of them have to be high enough for a finger
	if UpdateCheck.newer and is_low:
		return [48.0, 45.0, 45.0, 45.0, 45.0, 50.0]
	if UpdateCheck.newer:
		return [58.0, 44.0, 44.0, 44.0, 44.0, 46.0]
	return [56.0 if is_low else 68.0, 52.0, 52.0, 52.0, 56.0]


func splits() -> Array[float]:
	if UpdateCheck.newer:
		return [1.0, 0.56, 0.48, 0.48, 1.0, 0.58]
	return [1.0, 0.56, 0.48, 0.48, 0.58]


func is_card() -> bool:
	return goal != null and goal.kind == Goal.Kind.CARD


## A mark is full, but what it could give lies in the bag already and has to be used first.
func _is_stuck() -> bool:
	return profile.nest.open_marks > 0 and profile.nest.choices().is_empty() and not profile.bag().is_empty()


func _waiting() -> String:
	return Say.text("1 Marke bereit") if profile.nest.open_marks == 1 else Say.text("%d Marken bereit") % profile.nest.open_marks


func _newest() -> int:
	return profile.owned()[-1] if not profile.owned().is_empty() else GoalPosters.partner(profile)


func _type_of(number: int) -> PokeType.Kind:
	return SpeciesBook.record(number).types[0]


func kind(entry: StringName) -> PokeType.Kind:
	match entry:
		&"go" when profile.has_run(): return SavedRound.light(profile)
		&"go": return GoalPosters.light(profile, goal)
		&"arenas": return ArenaBook.find(offer.arena).main_type
		&"daily": return ArenaBook.find(daily.stage.arena).main_type
		&"pokemon": return _type_of(GoalPosters.partner(profile))
		&"dex": return _type_of(_newest())
		&"nest": return GoalPosters.light_of_nest(profile)
		&"settings": return PokeType.Kind.STEEL
		&"update": return PokeType.Kind.ELECTRIC
		&"more": return PokeType.Kind.FAIRY if _has_lot() else PokeType.Kind.GRASS
	return PokeType.Kind.NORMAL


func look(entry: StringName) -> EntryLook:
	var light: PokeType.Kind = kind(entry)
	match entry:
		&"go":
			return SavedRound.look(profile) if profile.has_run() else GoalPosters.look(profile, goal)
		&"arenas":
			return EntryLook.make(Say.text("ARENEN"), Lettering.MEDIUM, [Say.text("%d verfügbar") % profile.arenas().size()], light)
		&"daily":
			return EntryLook.make(Say.text("TAGESRUNDE"), Lettering.SMALL,
					[Say.text("Rekord %s") % RoundResult.time_text(profile.best_today().seconds) if profile.best_today() else ArenaTable.find(daily.stage.arena).title], light)
		&"pokemon":
			return EntryLook.make(Say.text("POKÉMON"), Lettering.MEDIUM, [Say.text("%s gefangen") % LocalText.count(profile.owned().size())], light,
					GoalPosters.picture(profile, GoalPosters.partner(profile)))
		&"dex":
			return EntryLook.make(Say.text("POKÉDEX"), Lettering.MEDIUM, [Say.text("%d von %d") % [_found(), _in_generation()]], light)
		&"nest":
			var fact: String = Say.text("%d von %d") % [profile.nest.levels, GrowthRules.values().mark_levels]
			if _is_stuck():
				fact = Say.text("Erst %s entwickeln") % SpeciesBook.record(profile.bag()[0].from).title
			elif profile.nest.open_marks > 0:
				fact = _waiting()
			return EntryLook.make(Say.text("NEST"), Lettering.MEDIUM, [fact], light)
		&"more":
			var more: EntryLook = EntryLook.make(Say.text("MEHR"), Lettering.MEDIUM, [Say.text("Los bereit") if _has_lot() else Say.text("%d von %d Aufträgen") % [profile.research().done(), Research.EACH]], light)
			more.glows = _has_lot()
			return more
		&"settings":
			return EntryLook.make(Say.text("EINSTELLUNGEN"), Lettering.SMALL, [], light)
		&"leave":
			return EntryLook.make(Say.text("BEENDEN"), Lettering.SMALL, _trouble(), light)
		&"update":
			var new_version: EntryLook = EntryLook.make(_update_title(), Lettering.SMALL, [], light)
			new_version.glows = true
			return new_version
	return super(entry)


func _trouble() -> Array[String]:
	if profile.save_error == OK:
		return []
	return [Say.text("Speichern fehlgeschlagen")]


func _update_title() -> String:
	match UpdateLoader.current.state if UpdateLoader.current else UpdateLoader.State.WAITING:
		UpdateLoader.State.LOADING: return Say.text("LÄDT %s") % LocalText.percent(UpdateLoader.current.share)
		UpdateLoader.State.READY: return Say.text("NEU STARTEN")
		UpdateLoader.State.FAILED: return Say.text("FEHLGESCHLAGEN")
	return Say.text("UPDATE %s") % UpdateCheck.newer


## What a press does.
func _update_hint() -> String:
	match UpdateLoader.current.state if UpdateLoader.current else UpdateLoader.State.FAILED:
		UpdateLoader.State.WAITING: return Say.text("Herunterladen und installieren")
		UpdateLoader.State.LOADING: return Say.text("Weiterspielen ist möglich")
		UpdateLoader.State.READY: return Say.text("Neue Version starten")
	return Say.text("Öffnet die Download-Seite")


func _found() -> int:
	return profile.owned_in(profile.open_generation())


func _in_generation() -> int:
	return SpeciesBook.of_generation(profile.open_generation()).size()


## With the trainer of the player in the corner.
func upper(entry: StringName) -> PageView:
	var show: Poster = poster(entry)
	show.trainer = TrainerPicture.wanted(profile)
	show.trainer_title = profile.title() if show.trainer else ""
	return PosterUpper.new(show)


func poster(entry: StringName) -> Poster:
	var light: PokeType.Kind = kind(entry)
	var show: Poster = Poster.make(light, "", "")
	show.flock = Flock.of(light, profile)
	match entry:
		&"go": return SavedRound.poster(profile) if profile.has_run() else GoalPosters.poster(profile, goal)
		&"arenas": _show_arena(show)
		&"daily": _show_daily(show)
		&"pokemon": _show_partner(show)
		&"dex": _show_dex(show)
		&"nest": _show_nest(show)
		&"more": _show_more(show)
		&"settings":
			show.hero = HeroBook.picture(82)
			show.kicker = Say.text("EINSTELLUNGEN")
			show.headline = Say.text("MUSIK %s") % LocalText.percent(profile.settings.music)
			show.lines = [Say.text("Geräusche %s") % LocalText.percent(profile.settings.effects), Say.text("Vibration %s") % (Say.text("an") if profile.settings.vibration else Say.text("aus"))]
			show.formation = Herd.Formation.GRID
		&"update":
			show.hero = HeroBook.picture(137)
			show.kicker = Say.text("NEUE VERSION")
			show.headline = UpdateCheck.newer
			show.lines = [Say.text("Installiert ist %s") % SettingsPage.version(), _update_hint()]
			show.formation = Herd.Formation.GRID
		&"leave":
			show.hero = HeroBook.picture(143)
			show.formation = Herd.Formation.SLEEP
			show.asleep = true
			show.kicker = Say.text("SPIEL")
			show.headline = Say.text("BEENDEN")
			show.lines = [Say.text("Gespeichert.")]
			if profile.save_error != OK:
				show.lines = [Say.text("Speichern fehlgeschlagen."), Say.text("Ist der Speicher voll?")]
	return show


func _show_arena(show: Poster) -> void:
	show.kicker = Say.text("EMPFOHLENE ARENA")
	show.headline = offer.title.to_upper()
	show.lines = Lettering.wrap(Lettering.TEXT, offer.sentence, 190.0)
	show.hero = HeroBook.picture(offer.stage.boss)
	show.is_secret = GoalPosters.is_unknown(profile, offer.stage.boss)
	show.flock = Flock.living_in(offer.stage, offer.types)
	for one: ArenaOffer in profile.offers().slice(1):
		show.tell(Say.text("Auch gut"), one.title)


func _show_daily(show: Poster) -> void:
	show.kicker = Say.text("TAGESRUNDE")
	show.headline = ArenaTable.find(daily.stage.arena).title.to_upper()
	show.lines = [Say.text("Täglich neue Arena"), Say.text("Rekord heute: %s") % RoundResult.time_text(profile.best_today().seconds) if profile.best_today() else Say.text("Heute noch nicht gespielt")]
	show.hero = GoalPosters.picture(profile, daily.leader)
	show.flock = Flock.living_in(daily.stage, ArenaTable.find(daily.stage.arena).types)


func _show_partner(show: Poster) -> void:
	var record: SpeciesRecord = SpeciesBook.record(GoalPosters.partner(profile))
	show.kicker = Say.text("ZULETZT GESPIELT")
	show.headline = record.title.to_upper()
	show.lines = [LocalText.types(record.types, Say.text("und")), Say.text("Bestes Level %d") % profile.entry(GoalPosters.partner(profile)).best_level,
			Say.text("%s gefangen") % LocalText.many(profile.owned().size(), Say.text("Pokémon"), Say.text("Pokémon"))]
	show.hero = GoalPosters.picture(profile, GoalPosters.partner(profile))
	show.formation = Herd.Formation.STAMPEDE
	show.tell(Say.text("Höchstes Level"), str(profile.numbers.highest_level.value))
	show.tell(Say.text("Schillernde"), str(profile.numbers.shinies))


## Everybody of the generation walks past, those that are missing as shapes.
func _show_dex(show: Poster) -> void:
	show.kicker = Say.text("POKÉDEX")
	show.headline = "%d/%d" % [_found(), _in_generation()]
	show.lines = [Say.text("Generation %d") % profile.open_generation(), Say.text("Zuletzt: %s") % SpeciesBook.record(_newest()).title]
	show.share = float(_found()) / _in_generation()
	show.hero = GoalPosters.picture(profile, _newest())
	show.formation = Herd.Formation.PARADE
	show.flock = Flock.everybody(profile)
	for number: int in show.flock:
		if not profile.is_owned(number):
			show.unknown.append(number)
	show.tell(Say.text("Fehlen noch"), str(_in_generation() - _found()))
	show.tell(Say.text("Insgesamt"), str(profile.owned().size()))
	if profile.owned().size() == SpeciesBook.count():
		show.facts.clear()
		show.headline = LocalText.count(profile.owned().size())
		show.lines = [Say.text("Vollständig."), Say.text("%d davon schillernd") % profile.numbers.shinies]


func _show_nest(show: Poster) -> void:
	var nest: Nest = profile.nest
	show.kicker = Say.text("NEST")
	show.headline = "%d/%d" % [nest.levels, GrowthRules.values().mark_levels]
	show.lines = [Say.text("Level bis zur goldenen Marke") if nest.is_golden_next else Say.text("Level bis zur nächsten Marke")]
	show.share = float(nest.levels) / GrowthRules.values().mark_levels
	show.hero = GoalPosters.egg(profile)
	show.formation = Herd.Formation.RING
	show.tell(Say.text("Eier ausgebrütet"), str(profile.numbers.eggs))
	show.tell(Say.text("Im Beutel"), str(BagPage.size(profile)))
	if _is_stuck():
		var thing: EvolutionThing = profile.bag()[0]
		show.headline = Say.text("MARKE GESPERRT")
		show.lines = Lettering.wrap(Lettering.TEXT, Say.text("Spiele erst eine Runde mit %s, um „%s“ zu benutzen. Danach kannst du die Marke einlösen.") % [SpeciesBook.record(thing.from).title, thing.title()], 210.0)
	elif nest.open_marks > 0:
		show.headline = Say.text("MARKE BEREIT")
		show.lines = [Say.text("%s.") % _waiting()]


## What waits on the second page.
func _show_more(show: Poster) -> void:
	show.hero = HeroBook.picture(113 if _has_lot() else 133)
	show.kicker = Say.text("MEHR")
	show.headline = Say.text("LOS VON HEUTE") if _has_lot() else Say.text("PROFESSOR")
	show.lines = [Say.text("%d von %d Aufträgen erledigt") % [profile.research().done(), Research.EACH], Say.text("Trainer: %s") % TrainerPage.coins_text(profile)]
	if profile.year_to_show() > 0:
		show.lines.append(Say.text("Dein Jahr %d") % profile.year_to_show())
	show.formation = Herd.Formation.GRID


func choose(entry: StringName) -> void:
	match entry:
		&"go":
			if profile.has_run():
				flow.go_on_with_saved()
			elif is_card():
				flow.open(NestPage.new())
			elif goal:
				flow.play(profile.setup_for(goal.leader, goal.arena, goal.number))
			else:
				flow.open(ArenasPage.new())
		&"arenas": flow.open(ArenasPage.new())
		&"daily": flow.open(DailyPage.new())
		&"pokemon": flow.open(PokemonPage.new())
		&"dex": flow.open(DexPage.new())
		&"nest": flow.open(NestPage.new())
		&"more": flow.open(MorePage.new())
		&"settings": flow.open(SettingsPage.new())
		&"update":
			if UpdateLoader.current:
				if UpdateLoader.current.state == UpdateLoader.State.READY:
					profile.save()
				UpdateLoader.current.press()
			else:
				WebPage.open(UpdateCheck.PAGE)
		&"leave": flow.leave()
