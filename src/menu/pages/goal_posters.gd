class_name GoalPosters
extends RefCounted
## How a goal looks: as an entry that starts the round for it, and on the upper screen. The goal may be null.


static func is_nest(goal: Goal) -> bool:
	return goal != null and (goal.kind == Goal.Kind.CARD or goal.kind == Goal.Kind.NEST)


## The species it is about, else the one that leads.
static func face(profile: Profile, goal: Goal) -> int:
	if goal != null and goal.number > 0:
		return goal.number
	return goal.leader if goal != null and goal.leader > 0 else partner(profile)


static func partner(profile: Profile) -> int:
	return profile.partner() if profile.partner() > 0 else profile.first_choices()[0]


static func light_of_nest(profile: Profile) -> PokeType.Kind:
	return PokeType.Kind.ELECTRIC if profile.nest.is_golden_next or profile.nest.open_marks > 0 else PokeType.Kind.ICE


static func light(profile: Profile, goal: Goal) -> PokeType.Kind:
	return light_of_nest(profile) if is_nest(goal) else SpeciesBook.record(face(profile, goal)).types[0]


static func sentence(goal: Goal) -> String:
	return goal.sentence if goal != null else Say.text("Arena auswählen")


static func egg(profile: Profile) -> Texture2D:
	return load("res://assets/menu/eggs/%s.png" % ("electric" if light_of_nest(profile) == PokeType.Kind.ELECTRIC else "ice")) as Texture2D


static func picture(profile: Profile, number: int) -> Texture2D:
	return HeroBook.picture(number, profile.is_shiny(number))


static func is_unknown(profile: Profile, number: int) -> bool:
	return profile.entry(number).state == DexEntry.State.UNKNOWN


static func look(profile: Profile, goal: Goal) -> EntryLook:
	var is_card: bool = goal != null and goal.kind == Goal.Kind.CARD
	var next: EntryLook = EntryLook.make(Say.text("ZUM NEST") if is_card else Say.text("START"), Lettering.LARGE, [], light(profile, goal),
			egg(profile) if is_card else picture(profile, face(profile, goal)), goal.share if goal != null else -1.0)
	next.text = sentence(goal)
	next.glows = is_card
	next.is_secret = not is_card and is_unknown(profile, face(profile, goal))
	return next


static func poster(profile: Profile, goal: Goal) -> Poster:
	var number: int = face(profile, goal)
	var show: Poster = Poster.make(light(profile, goal), Say.text("NÄCHSTES ZIEL"), Say.text("NEST"), Lettering.wrap(Lettering.TEXT, sentence(goal), 190.0), egg(profile))
	show.flock = Flock.of(show.kind, profile)
	show.share = goal.share if goal != null else -1.0
	show.formation = Herd.Formation.RING
	if not is_nest(goal):
		show.hero = picture(profile, number)
		show.is_secret = is_unknown(profile, number)
		show.headline = SpeciesBook.record(number).title.to_upper() if not show.is_secret else Say.text("UNBEKANNT")
		show.formation = Herd.Formation.STAMPEDE
	if goal != null and goal.kind != Goal.Kind.CARD:
		show.tell(Say.text("Arena"), ArenaTable.find(goal.arena).title)
		show.tell(Say.text("Pokémon"), SpeciesBook.record(goal.leader).title)
	return show
